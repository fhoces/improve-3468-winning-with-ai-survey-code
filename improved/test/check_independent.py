"""A second, separate implementation of the share (pandas, written apart from code/impact.py).

Used by run_tests.py to compare both implementations under every switch combination.
"""
import numpy as np
import pandas as pd

COLS = {"cost": "_cost", "revenue": "_revenue"}


def share(path, s):
    c = s["columns"]
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    if s["survey"]["value"] == "global_only":
        df = df[df[c["survey"]].str.strip() == s["global_value"]]
    if s["sample_filter"]["value"] == "complete_only":
        df = df[df[c["status"]].str.strip() == s["complete_value"]]
    if s["unit"]["value"] == "one_per_org":
        df = df.drop_duplicates(subset=[c["org"]], keep="first")
    codes = [k for k in s["answer_scale"] if not k.startswith("_")]
    rank = {code: i + 1 for i, code in enumerate(codes)}
    low_ranks = {rank[k] for k, v in s["answer_scale"].items() if not k.startswith("_") and v in s["minimal_or_none"]["value"]}
    comb = s["combine"]["value"]
    kinds = {"either": ["cost", "revenue"], "cost_only": ["cost"], "revenue_only": ["revenue"]}[comb]
    times = ["past"] if s["items"]["value"] == "past" else ["past", "future"]
    mats = []
    for t in times:
        for k in kinds:
            mats.append(df[c[f"{t}_{k}"]].str.strip().map(rank).astype(float).to_numpy())
    m = np.vstack(mats)
    top = np.where(np.isnan(m).all(axis=0), np.nan, np.nanmax(np.where(np.isnan(m), -1, m), axis=0))
    answered = ~np.isnan(top)
    low = answered & np.isin(top, list(low_ranks))
    w = df[c["weight"]].astype(float).to_numpy() if s["weights"]["value"] == "weighted" else np.ones(len(df))
    den = w[answered].sum() if s["response_base"]["value"] == "answered" else w.sum()
    return 100.0 * w[low].sum() / den
