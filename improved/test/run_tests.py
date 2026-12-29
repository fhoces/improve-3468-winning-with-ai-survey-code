"""All tests: python3 test/run_tests.py <made-up respondents.csv> <out checks.txt>

1. The tiny file, every expected value computed by hand (test/tiny-expected.tsv), one switch at a time.
2. A second implementation (test/check_independent.py) against code/impact.py on the made-up file,
   under every combination of the switches.
3. A missing file and a missing column stop with a clear message.
4. Planted errors (copies of the code with one wrong step each) must fail the tiny tests.
5. A run from a clean copy in a new temporary folder gives the same output files.
"""
import copy
import re
import csv
import filecmp
import itertools
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import check_independent  # noqa: E402

SETTINGS = json.load(open(os.path.join(ROOT, "code", "settings.json")))
lines, failures = [], 0


def note(ok, text):
    global failures
    text = re.sub(r"(/[^\s:']+)+/", "", text)  # no local paths in the record
    failures += 0 if ok else 1
    lines.append(f"{'PASS' if ok else 'FAIL'}\t{text}")


def with_override(base, override):
    s = copy.deepcopy(base)
    if override != "none":
        k, v = override.split("=")
        s[k]["value"] = v
    return s


def run_code(code_dir, inputs, settings, input_file):
    s = copy.deepcopy(settings)
    s["input_file"] = input_file
    tmp = tempfile.mkdtemp()
    sp = os.path.join(tmp, "settings.json")
    json.dump(s, open(sp, "w"))
    p = subprocess.run([sys.executable, "-I", os.path.join(code_dir, "run_all.py"), inputs, os.path.join(tmp, "out"), sp],
                       capture_output=True, text=True)
    if p.returncode != 0:
        shutil.rmtree(tmp)
        return None, p.stderr.strip()
    res = dict(r.split("\t") for r in open(os.path.join(tmp, "out", "share.tsv")).read().splitlines()[1:])
    shutil.rmtree(tmp)
    return res, ""


def tiny_suite(code_dir):
    bad = []
    for e in csv.DictReader(open(os.path.join(HERE, "tiny-expected.tsv")), delimiter="\t"):
        res, err = run_code(code_dir, HERE, with_override(SETTINGS, e["override"]), "tiny.csv")
        got = None if res is None else (res["n_answered"], res["n_minimal_or_none"], res["share_percent"], res["out_of_10"])
        want = (e["n_answered"], e["n_minimal_or_none"], e["share_percent"], e["out_of_10"])
        bad.append((e["scenario"], got, want, err)) if got != want else None
        if code_dir == os.path.join(ROOT, "code"):
            note(got == want, f"tiny {e['scenario']}: ours {got} vs by hand {want} {err}")
    return bad


def main(argv):
    fake, out = argv[1], argv[2]
    code_dir = os.path.join(ROOT, "code")
    # 1
    tiny_suite(code_dir)
    # 2
    sys.path.insert(0, code_dir)
    import impact
    rows = impact.read_rows(fake, SETTINGS)
    opts = {"items": ["past", "past_and_future"], "combine": ["either", "cost_only", "revenue_only"],
            "response_base": ["answered", "all_in_sample"], "survey": ["global_only", "include_china"],
            "sample_filter": ["all", "complete_only"], "unit": ["respondent", "one_per_org"], "weights": ["none", "weighted"]}
    worst, n = 0.0, 0
    for combo in itertools.product(*opts.values()):
        s = copy.deepcopy(SETTINGS)
        for k, v in zip(opts, combo):
            s[k]["value"] = v
        a = impact.compute(rows, s)["share_percent"]
        b = check_independent.share(fake, s)
        worst, n = max(worst, abs(a - b)), n + 1
    note(worst < 1e-9, f"second implementation on the made-up file, {n} switch combinations, largest gap {worst:.2e} percentage points")
    # 3
    res, err = run_code(code_dir, HERE, SETTINGS, "no-such-file.csv")
    note(res is None and "input file not found" in err, f"missing file stops: {err}")
    tmp = tempfile.mkdtemp()
    with open(os.path.join(HERE, "tiny.csv")) as f, open(os.path.join(tmp, "nocol.csv"), "w") as g:
        for line in f:
            g.write(",".join(line.rstrip("\n").split(",")[:6]) + "\n")
    res, err = run_code(code_dir, tmp, SETTINGS, "nocol.csv")
    note(res is None and "missing columns" in err, f"missing column stops: {err}")
    shutil.rmtree(tmp)
    # 4
    import plant_errors
    for name, bad_dir in plant_errors.planted(code_dir):
        bad = tiny_suite(bad_dir)
        fake_dir, fake_name = os.path.split(os.path.abspath(fake))
        good, _ = run_code(code_dir, fake_dir, SETTINGS, fake_name)
        wrong, _ = run_code(bad_dir, fake_dir, SETTINGS, fake_name)
        diag = "stops" if wrong is None else f"{float(wrong['share_percent']):.2f} against {float(good['share_percent']):.2f}"
        note(len(bad) > 0, f"planted error '{name}' caught by {len(bad)} tiny scenario(s): {', '.join(b[0] for b in bad)}; "
                           f"made-up file under the defaults (diagnostic): {diag}")
        shutil.rmtree(os.path.dirname(bad_dir))
    # 5
    tmp = tempfile.mkdtemp()
    shutil.copytree(code_dir, os.path.join(tmp, "code"))
    shutil.copy(fake, os.path.join(tmp, "respondents.csv"))
    p = subprocess.run([sys.executable, "-I", os.path.join(tmp, "code", "run_all.py"), tmp, os.path.join(tmp, "out")],
                       capture_output=True, text=True)
    ref = os.path.join(ROOT, "out", "made-up-run")
    same = p.returncode == 0 and all(filecmp.cmp(os.path.join(tmp, "out", f), os.path.join(ref, f), shallow=False) for f in ("share.tsv", "run.txt"))
    note(same, "clean copy in a new temporary folder gives the same share.tsv and run.txt as out/made-up-run")
    shutil.rmtree(tmp)
    with open(out, "w") as f:
        f.write("\n".join(lines) + f"\n{len(lines) - failures} passed, {failures} failed\n")
    print(open(out).read(), end="")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main(sys.argv)
