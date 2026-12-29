"""Write a made-up respondent file that looks like the real one as the report describes it.

python3 test/make_fake.py <out.csv> [seed]

From the report: 2,555 respondents of the global survey in 97 countries and 29 industries (page 3);
four maturity groups of 20, 30, 18 and 32 percent (page 3); a separate survey of 300 Chinese executives
(page 5); impact items on past and expected cost and revenue (Figure 4, page 8). Everything else is
made up: the answer scale (codes 1 to 5, 9 for don't know), blanks, partial responses, several
respondents of one organization, and a weight column. No printed result is used here.
"""
import csv
import random
import sys

GROUPS = [("Pioneer", 0.20), ("Investigator", 0.30), ("Experimenter", 0.18), ("Passive", 0.32)]
# probabilities of answers 1..5 on past items, by maturity group (made up)
PAST = {
    "Pioneer": [0.10, 0.15, 0.30, 0.30, 0.15],
    "Investigator": [0.35, 0.30, 0.20, 0.10, 0.05],
    "Experimenter": [0.30, 0.30, 0.25, 0.10, 0.05],
    "Passive": [0.70, 0.20, 0.07, 0.02, 0.01],
}
WEIGHT_MEAN = {"Pioneer": 0.7, "Investigator": 1.0, "Experimenter": 1.1, "Passive": 1.3}
FIELDS = ["resp_id", "org_id", "survey", "status", "maturity", "past_cost_impact", "past_revenue_impact",
          "future_cost_impact", "future_revenue_impact", "weight"]


def draw(rng, probs, shift=0):
    a = rng.choices([1, 2, 3, 4, 5], probs)[0] + shift
    return min(5, max(1, a))


def answer(rng, probs, shift, p_blank, p_dk):
    u = rng.random()
    if u < p_blank:
        return ""
    if u < p_blank + p_dk:
        return "9"
    return str(draw(rng, probs, shift))


def record(rng, rid, org, survey, group, junior=False, partial=False):
    probs = PAST[group]
    p_blank = 0.25 if partial else 0.03
    shift_cost = -1 if junior else 0
    shift_rev = (1 if survey == "china" else 0) + (-1 if junior else 0)
    pc = answer(rng, probs, shift_cost, p_blank, 0.04)
    pr = answer(rng, probs, shift_rev, p_blank, 0.04)
    fc = answer(rng, probs, 1, p_blank, 0.06)
    fr = answer(rng, probs, 1 + (1 if survey == "china" else 0), p_blank, 0.06)
    w = round(max(0.2, rng.gauss(WEIGHT_MEAN[group], 0.15)), 4)
    return [rid, org, survey, "partial" if partial else "complete", group, pc, pr, fc, fr, f"{w}"]


def main(argv):
    out = argv[1]
    rng = random.Random(int(argv[2]) if len(argv) > 2 else 3468)
    rows, n = [], 0
    for survey, size in (("global", 2555), ("china", 300)):
        made = 0
        orgs = []
        while made < size:
            n += 1
            group = rng.choices([g for g, _ in GROUPS], [p for _, p in GROUPS])[0]
            org = f"{'G' if survey == 'global' else 'C'}{len(orgs) + 1:05d}"
            orgs.append((org, group))
            # a later respondent of an organization already seen (about 1 in 10 records)
            if len(orgs) > 50 and rng.random() < 0.10:
                org, group = rng.choice(orgs[:-1])
                orgs.pop()
                rows.append(record(rng, f"R{n:05d}", org, survey, group, junior=True, partial=rng.random() < 0.08))
            else:
                rows.append(record(rng, f"R{n:05d}", org, survey, group, partial=rng.random() < 0.08))
            made += 1
    with open(out, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(FIELDS)
        wr.writerows(rows)
    print(f"wrote {len(rows)} records to {out}")


if __name__ == "__main__":
    main(sys.argv)
