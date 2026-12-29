"""Copies of code/ with one planted error each, of the kinds the report invites. Each must fail the tiny tests."""
import os
import shutil
import tempfile

PLANTS = [
    ("China survey kept under global_only (wrong filter)",
     'return [r for r in rows if r[col].strip() == settings["global_value"]]', "return rows"),
    ("smaller item decides, 'and' for 'and/or' (wrong aggregation)",
     "if best is None or rank[code] > rank[best]:", "if best is None or rank[code] < rank[best]:"),
    ("weights ignored under weighted (wrong weight)", "return float(v)", "return 1.0"),
    ("weights applied under none (wrong weight)",
     'if settings["weights"]["value"] == "none":\n        return 1.0',
     'if settings["weights"]["value"] == "none":\n        return float(row[settings["columns"]["weight"]])'),
    ("one record per organization keyed on the respondent id (wrong key)",
     'col = settings["columns"]["org"]', 'col = settings["columns"]["id"]'),
    ("don't know counted as no impact (wrong answer code)",
     "if code in skip or code not in rank:", 'if code in skip:\n            code = "1"\n        if code not in rank:'),
]


def planted(code_dir):
    src = open(os.path.join(code_dir, "impact.py")).read()
    for name, old, new in PLANTS:
        assert src.count(old) == 1, f"plant target not found once: {name}"
        tmp = tempfile.mkdtemp()
        d = os.path.join(tmp, "code")
        shutil.copytree(code_dir, d)
        open(os.path.join(d, "impact.py"), "w").write(src.replace(old, new))
        yield name, d
