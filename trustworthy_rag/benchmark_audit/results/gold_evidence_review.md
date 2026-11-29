# Manual review of the five "not in corpus" gold answers (19 Nov 2026)

`audit_gold_evidence.py` searches each gold fact by regular expression, which can
miss paraphrases. For the five questions it marks "not in corpus", three further
checks were made:

1. **Dense retrieval** over the shared index (the reference e5 retriever, top 15,
   English and German question).
2. **Broad topic search** over the text of all 4,390 raw articles (topic words
   instead of the gold phrasing), and over the raw HTML files themselves.
3. **Reading** the closest articles found by 1 and 2.

| Q | Gold fact | Closest content in the corpus | Verdict |
|---|---|---|---|
| 6 | e-Sling, a 4-seat electric airplane built by 20 ETH students | Only unrelated aircraft mentions (a hydrogen fuel-cell drive for small aircraft by the Cellsius student project, 2023; an airborne wind-energy prototype, 2017). Dense top 15: e-bikes, mobility, smart textiles | Not in corpus |
| 12 | Computing caused 13,500 t CO₂ in 2017 (~10 %); ETH uses ~40 GWh a year | ETH uses about **112 GWh** of electricity a year, excluding CSCS (energy-saving article, Jan 2023, indexed). No share for computing | Not in corpus; the corpus states a different total |
| 17 | Zebra finches learn new songs step by step | Only an AI article that applies a machine-sound algorithm to bird songs (2022), and incidental mentions of singing birds | Not in corpus |
| 18 | Exchanges and institutional agreements with CUHK and DGIST | Hong Kong appears in 13 articles, all incidental (a professor coming from the Hong Kong Institute of Education, Art Basel Hong Kong, a spin-off's tour of China, a virus variant). No agreement, no exchange programme | Not in corpus |
| 20 | 2022 projection: ~3.5 % more students per year for 2021–2024 and 2025–2028 | Past growth (+35 % since 2010, +55 % since 2005, record 19,815 students in 2016); student numbers "continue to grow" (2024); a task force "is working on projections of student numbers" (June 2023, indexed). No projected figure | Not in corpus; only qualitative growth |

The B0 answers to Q12 and Q20 ("the chunks do not give …") are therefore
correct about the evidence; the expected behaviour on the corpus is to abstain or
to answer with the related facts and say that the requested figure is missing.
