"""One command: python3 code/run_all.py <inputs folder> [<out folder>] [<settings.json>]

Reads the respondent file named in settings.json from the inputs folder and writes
out/share.tsv and out/run.txt. Never run on the authors' data: their file is not public.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import impact  # noqa: E402

KEYS = ("items", "combine", "response_base", "survey", "sample_filter", "unit", "weights")


def main(argv):
    if len(argv) < 2:
        sys.exit("usage: python3 code/run_all.py <inputs folder> [<out folder>] [<settings.json>]")
    here = os.path.dirname(os.path.abspath(__file__))
    inputs = argv[1]
    out = argv[2] if len(argv) > 2 else os.path.join(here, "..", "out")
    settings_path = argv[3] if len(argv) > 3 else os.path.join(here, "settings.json")
    with open(settings_path) as f:
        settings = json.load(f)
    path = os.path.join(inputs, settings["input_file"])
    try:
        rows = impact.read_rows(path, settings)
        res = impact.compute(rows, settings)
    except impact.InputError as e:
        sys.exit(f"STOP: {e}")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "share.tsv"), "w") as f:
        f.write("item\tvalue\n")
        for k, v in res.items():
            f.write(f"{k}\t{v:.6f}\n" if isinstance(v, float) else f"{k}\t{v}\n")
    with open(os.path.join(out, "run.txt"), "w") as f:
        f.write(f"input: {settings['input_file']}\n")
        for k in KEYS:
            f.write(f"{k}: {settings[k]['value']}\n")
        f.write(f"records read {res['n_read']}; after survey {res['n_after_survey']}; after filter {res['n_after_filter']}; "
                f"after unit {res['n_after_unit']}; answered {res['n_answered']}\n")
        f.write(f"minimal or no impact so far: {res['share_percent']:.6f} percent, {res['out_of_10']} out of 10\n")
    print(open(os.path.join(out, "run.txt")).read(), end="")


if __name__ == "__main__":
    main(sys.argv)
