"""From respondent records to the share reporting minimal or no impact from AI so far.

Steps: read the file, keep the global survey if asked, apply the sample filter, keep one
record per organization if asked, map answer codes of the impact items to the scale,
take the larger of the items (cost and/or revenue), mark minimal or none, choose the
response base, compute the (weighted) share, round it to a count out of 10.
"""
import csv
from decimal import Decimal, ROUND_HALF_UP


class InputError(Exception):
    pass


def item_keys(settings):
    mode = settings["items"]["value"]
    comb = settings["combine"]["value"]
    if comb == "either":
        kinds = ["cost", "revenue"]
    elif comb == "cost_only":
        kinds = ["cost"]
    elif comb == "revenue_only":
        kinds = ["revenue"]
    else:
        raise ValueError(f"unknown combine: {comb}")
    if mode == "past":
        times = ["past"]
    elif mode == "past_and_future":
        times = ["past", "future"]
    else:
        raise ValueError(f"unknown items: {mode}")
    return [f"{t}_{k}" for t in times for k in kinds]


def read_rows(path, settings):
    try:
        f = open(path, newline="", encoding="utf-8")
    except FileNotFoundError:
        raise InputError(f"input file not found: {path}")
    with f:
        reader = csv.DictReader(f)
        cols = settings["columns"]
        need = [cols[k] for k in ["id", "org", "survey", "status"] + item_keys(settings)]
        if settings["weights"]["value"] == "weighted":
            need.append(cols["weight"])
        missing = [c for c in need if c not in (reader.fieldnames or [])]
        if missing:
            raise InputError(f"missing columns in {path}: {missing}")
        return list(reader)


def keep_survey(rows, settings):
    mode = settings["survey"]["value"]
    if mode == "include_china":
        return rows
    if mode == "global_only":
        col = settings["columns"]["survey"]
        return [r for r in rows if r[col].strip() == settings["global_value"]]
    raise ValueError(f"unknown survey: {mode}")


def apply_filter(rows, settings):
    mode = settings["sample_filter"]["value"]
    if mode == "all":
        return rows
    if mode == "complete_only":
        col = settings["columns"]["status"]
        return [r for r in rows if r[col].strip() == settings["complete_value"]]
    raise ValueError(f"unknown sample_filter: {mode}")


def apply_unit(rows, settings):
    mode = settings["unit"]["value"]
    if mode == "respondent":
        return rows
    if mode == "one_per_org":
        col = settings["columns"]["org"]
        seen, out = set(), []
        for i, r in enumerate(rows):
            key = r[col].strip() or f"__blank_{i}"
            if key in seen:
                continue
            seen.add(key)
            out.append(r)
        return out
    raise ValueError(f"unknown unit: {mode}")


def scale_rank(settings):
    """Answer code -> rank on the scale (1 = lowest), from the order of answer_scale."""
    codes = [k for k in settings["answer_scale"] if not k.startswith("_")]
    return {c: i + 1 for i, c in enumerate(codes)}


def level_of(row, settings):
    """Largest answered impact item of the record, as (rank, label); None when no item is answered."""
    rank = scale_rank(settings)
    labels = settings["answer_scale"]
    skip = set(settings["no_answer_codes"]["codes"])
    best = None
    for k in item_keys(settings):
        code = row[settings["columns"][k]].strip()
        if code in skip or code not in rank:
            continue
        if best is None or rank[code] > rank[best]:
            best = code
    return None if best is None else (rank[best], labels[best])


def weight_of(row, settings):
    if settings["weights"]["value"] == "none":
        return 1.0
    if settings["weights"]["value"] == "weighted":
        v = row[settings["columns"]["weight"]].strip()
        if v == "":
            raise InputError(f"blank weight for record {row[settings['columns']['id']]}")
        return float(v)
    raise ValueError(f"unknown weights: {settings['weights']['value']}")


def compute(rows, settings):
    n_read = len(rows)
    rows = keep_survey(rows, settings)
    n_survey = len(rows)
    rows = apply_filter(rows, settings)
    n_filter = len(rows)
    rows = apply_unit(rows, settings)
    n_unit = len(rows)
    low = set(settings["minimal_or_none"]["value"])
    base = settings["response_base"]["value"]
    if base not in ("answered", "all_in_sample"):
        raise ValueError(f"unknown response_base: {base}")
    num = den = 0.0
    n_answered = n_low = 0
    for r in rows:
        lev = level_of(r, settings)
        w = weight_of(r, settings)
        if lev is None:
            if base == "all_in_sample":
                den += w
            continue
        n_answered += 1
        den += w
        if lev[1] in low:
            n_low += 1
            num += w
    if den == 0:
        raise InputError("no record in the response base")
    share = 100.0 * num / den
    out_of_10 = int(Decimal(str(share / 10)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return {
        "n_read": n_read, "n_after_survey": n_survey, "n_after_filter": n_filter,
        "n_after_unit": n_unit, "n_answered": n_answered, "n_minimal_or_none": n_low,
        "share_percent": share, "out_of_10": out_of_10,
    }
