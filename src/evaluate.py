"""Evaluate manual annotation and an LLM extraction against adjudicated reference values.

Fields not listed in data/reference_adjudicated.csv have an empty reference
(the article states no number for that field). 'EXCLUDED' items are not scored.

Usage:  python src/evaluate.py
"""
import csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT / "data", ROOT / "results"
FIELDS = ["deaths", "injured", "houses_damaged", "crop_area_value", "livestock_lost",
          "people_evacuated_or_in_relief_camps", "districts_mentioned", "is_preliminary"]
SOURCES = {"Annotator": "annotation_manual.csv", "ChatGPT": "llm_chatgpt.csv"}
ALIASES = {"ysr": "Kadapa", "sri potti sriramulu nellore": "Nellore"}


def districts(value):
    parts = []
    for p in re.split(r"[;,]", value or ""):
        p = p.strip()
        # a missing comma ("Prakasamm Kadapa") is split on spaces, multi-word aliases are kept
        parts += [p] if p.lower() in ALIASES else p.split()
    out = set()
    for p in parts:
        p = p.strip()
        if not p:
            continue
        p = ALIASES.get(p.lower(), p)
        p = re.sub(r"(.)\1$", r"\1", p) if p.lower().startswith("prakasam") else p  # 'Prakasamm' typo
        out.add(p.title())
    return frozenset(out)


def norm(field, value):
    value = (value or "").strip()
    if field == "districts_mentioned":
        return districts(value)
    if field == "is_preliminary":
        return "yes" if value.lower() in ("yes", "true") else "no"
    return float(value) if value else None


def load(name):
    with open(DATA / name, encoding="utf-8") as f:
        return {r["article_id"]: r for r in csv.DictReader(f)}


def main():
    ref = {}
    with open(DATA / "reference_adjudicated.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            ref[(r["article_id"], r["field"])] = r
    data = {k: load(v) for k, v in SOURCES.items()}
    articles = sorted(data["Annotator"])
    rows, score, by_field = [], {k: [0, 0] for k in SOURCES}, {}
    for a in articles:
        for fld in FIELDS:
            r = ref.get((a, fld))
            raw = r["reference_value"] if r else ""
            excluded = raw == "EXCLUDED"
            gold = None if excluded else norm(fld, raw.replace(";", ","))
            line = {"article_id": a, "field": fld,
                    "reference": "EXCLUDED" if excluded else raw,
                    "reason": r["reason"] if r else ""}
            for src in SOURCES:
                val = norm(fld, data[src][a].get(fld, ""))
                if a == "B08" and fld == "districts_mentioned":
                    ok = val in (frozenset({"Chittoor"}), frozenset({"Chittoor", "Kurnool"}))
                elif excluded:
                    ok = None
                else:
                    ok = val == gold
                shown = data[src][a].get(fld, "")
                line[src] = shown
                line[src + "_ok"] = "" if ok is None else ("yes" if ok else "no")
                if ok is not None:
                    score[src][1] += 1
                    score[src][0] += ok
                    s = by_field.setdefault((src, fld), [0, 0])
                    s[1] += 1
                    s[0] += ok
            rows.append(line)
    OUT.mkdir(exist_ok=True)
    keys = ["article_id", "field", "reference"] + [x for s in SOURCES for x in (s, s + "_ok")] + ["reason"]
    with open(OUT / "comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    # check that every deviation is classified in data/error_types.csv
    with open(DATA / "error_types.csv", encoding="utf-8") as f:
        types = list(csv.DictReader(f))
    classified = {(t["source"], t["article_id"], t["field"]) for t in types}
    found = {(s, r["article_id"], r["field"]) for r in rows for s in SOURCES if r[s + "_ok"] == "no"}
    assert found == classified, f"unclassified deviations: {found ^ classified}"
    order = []
    for t in types:
        if t["error_type"] not in order:
            order.append(t["error_type"])
    lines = ["| Error type | " + " | ".join(SOURCES) + " |", "|---" * (len(SOURCES) + 1) + "|"]
    for et in order:
        counts = [sum(1 for t in types if t["error_type"] == et and t["source"] == s) for s in SOURCES]
        lines.append(f"| {et} | " + " | ".join(str(c) for c in counts) + " |")
    lines += ["", f"Scored items per source: {score['Annotator'][1]} (three ambiguous items excluded)."]
    (OUT / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
