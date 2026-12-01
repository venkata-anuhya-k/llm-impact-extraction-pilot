# LLM impact extraction pilot: Cyclone Nivar news reports (English and Telugu)

A small, blind test of whether a large language model can extract disaster
impact figures from regional news reports as reliably as a human annotator.
The test uses eight news articles on Cyclone Nivar (November 2020) in
Andhra Pradesh, India: four in English and four in Telugu.

## Design

- **Annotator:** one human annotator (native Telugu speaker, former village
  surveyor in Andhra Pradesh) annotated all eight articles alone, following
  nine written rules, before any model was run.
- **Model:** ChatGPT Go (default model, temporary chat without memory),
  1 December 2026. One new chat per article, with the same article text the
  annotator used ([`prompt/extraction_prompt.txt`](prompt/extraction_prompt.txt)).
  The prompt contains the same nine rules as the annotator's instructions.
- A second model (Claude) was also run but is not reported: the prompt and
  the reference values were prepared with Claude's help, so its result
  cannot be judged independently.
- **Fields:** deaths, injured, houses damaged, crop area damaged, livestock
  lost, people evacuated or in relief camps, districts mentioned, and
  whether figures are described as preliminary.
- **Reference:** where the annotator and the model disagreed, each item
  was checked against the article text and the rules
  ([`data/reference_adjudicated.csv`](data/reference_adjudicated.csv),
  with reasons). Three items the rules do not clearly settle are excluded.

An earlier round with fourteen other articles is **not** reported here:
its annotations had been shaped by AI-suggested values, so it could not
serve as an independent test.

## Results

The pilot is reported by **error type**, not as a ranking: with eight
articles and one run, it shows what goes wrong and where, not
how accurate each source is.

| Error type | Manual annotation | ChatGPT |
|---|---|---|
| Summed district or category figures | 0 | 2 |
| Selected one of several figures | 2 | 5 |
| Left out the only stated figure | 1 | 1 |
| Counted submerged area as damaged | 1 | 0 |
| Preliminary status | 2 | 1 |

62 items were scored per source; three ambiguous items were excluded.
Each deviation is listed in [`data/error_types.csv`](data/error_types.csv),
and the item-level comparison with reasons is in
[`results/comparison.csv`](results/comparison.csv).

## Main findings

1. **Directly stated figures are extracted reliably.** Where an article
   states a single figure, the model returned it correctly in English and
   Telugu. All AP districts were identified correctly.
2. **The dominant failure is unauthorised aggregation.** When an article
   gave only district or category figures without a total, the model
   added them up (e.g. 750 + 2,000 people; 93 + 99 houses) or selected one
   of them, despite the explicit rule "never add up". This accounts for
   seven of its nine deviations. Such values look like official totals but
   appear in no source.
3. **The same distinctions are hard for humans.** Four of the six
   deviations in the manual annotation involve the same two rules:
   several figures without a total, and submerged versus damaged crop
   area. Extraction rules need careful definition before scaling up.
4. **The rules have gaps.** The pilot exposed cases the rules do not
   settle: a single-district figure in a multi-district article, lower
   bounds such as "over 10,000", "estimated" as a preliminary signal, and
   towns named like their district.
5. **Some impact information is invisible to text-based methods.** One
   article carried additional figures only in an infographic.
6. **Preliminary status is easy to miss** when it is signalled indirectly
   (e.g. "report due by 15 December" in a Telugu article, missed by the
   model).

## Limitations

- Eight articles and one run: the results illustrate error
  types; they are not accuracy estimates.
- The prompt wording and the reference values were prepared with the help
  of another AI system (Claude). The reasons for every adjudicated item are
  listed so they can be checked independently.
- Some rules were clarified while the annotation was in progress (e.g.
  submerged versus damaged, single-district figures); the model received
  the final wording.
- Typos in the annotator's free-text notes were corrected after
  evaluation; scored fields were not changed.

## Data and reproduction

- [`data/articles.csv`](data/articles.csv): newspaper, date, URL and
  headline. **Article texts are not included** for copyright reasons.
- [`data/annotation_manual.csv`](data/annotation_manual.csv): manual
  annotation as scored.
- [`data/llm_chatgpt.csv`](data/llm_chatgpt.csv): model output (values).

```bash
python src/evaluate.py
```

No packages beyond the Python standard library are needed.

## Author

Venkata Anuhya Kavalakuntla – [github.com/venkata-anuhya-k](https://github.com/venkata-anuhya-k)

## Licence

Code: MIT. Annotations and evaluation data: CC BY 4.0.
