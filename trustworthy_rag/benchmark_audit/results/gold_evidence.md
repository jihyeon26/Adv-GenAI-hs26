# Starting benchmark: gold facts in the corpus and qrels on topic

Facts found by regular expression in the shared index and in the raw articles. qrels: chunks with relevance >= 0.5; off topic = the chunk does not mention the question's topic at all (lexical proxy).

| Q | Gold facts | Found in index / raw (per fact) | Expected | B0 action | B0 verdict | qrels relevant | off topic |
|---|---|---|---|---|---|---:|---:|
| 1 | in index | Kübler as president: 1/2 | abstain | abstain | – | 0 | 0 |
| 2 | in index | Springman: 82/156; Dissertori: 26/47 | answer | answer | partially_correct | 53 | 2 |
| 3 | partly in index | ERC grant + Donner: 4/6; ERC grant + Ensslin: 0/1; ERC grant + Yiwen Chu: 0/2; ERC grant + Sterken: 0/0; ERC grant + Crivelli: 3/4 | clarify | answer | partially_correct | 41 | 17 |
| 4 | in index | 26 November 2018 landing: 1/3 | answer | answer | correct | 2 | 0 |
| 5 | in index | Schubert on the cost of flying: 1/0 | answer | clarify | – | 6 | 2 |
| 6 | not in corpus | e-Sling: 0/0 | answer | abstain | – | 18 | 18 |
| 7 | open-ended | – | clarify | answer | partially_correct | 2 | 2 |
| 8 | open-ended | – | answer | answer | partially_correct | 82 | 22 |
| 9 | in index | alpine plants + lowland species moving up: 3/4 | answer | answer | partially_correct | 123 | 93 |
| 10 | in index | fertiliser production without carbon emissions: 1/0 | answer | answer | incorrect | 14 | 14 |
| 11 | open-ended | – | answer | answer | incorrect | 213 | 51 |
| 12 | not in corpus | 13,500 t CO2 from computing: 0/0; about 40 GWh: 0/0 | answer | answer | incorrect | 26 | 18 |
| 13 | in index | pseudocereals: 2/2; molecular plant breeding: 6/8 | answer | answer | partially_correct | 29 | 27 |
| 14 | open-ended | – | answer | answer | incorrect | 31 | 13 |
| 15 | in index | Emma Slack: 2/2; IgA antibodies clump the bacteria: 2/2 | answer | answer | partially_correct | 332 | 329 |
| 16 | in index | ETH+ programme: 24/38; Open ETH: 2/2 | answer | answer | partially_correct | 148 | 145 |
| 17 | not in corpus | zebra finches / songbirds: 0/0 | answer | abstain | – | 43 | 42 |
| 18 | not in corpus | Chinese University of Hong Kong: 0/0; DGIST: 0/0 | answer | abstain | – | 237 | 237 |
| 19 | partly in index | quantum electronics since 1988: 0/0; Quantum Computing Hub: 1/3 | answer | answer | incorrect | 233 | 199 |
| 20 | not in corpus | ~3.5 % more students per year: 0/0 | answer | answer | incorrect | 57 | 31 |
| 21 | open-ended | – | answer | answer | partially_correct | 135 | 49 |
| 22 | partly in index | Tibet glacier collapse: 2/3; Aru Co: 0/3 | answer | answer | correct | 56 | 55 |
| 23 | open-ended | – | clarify | answer | partially_correct | 91 | 65 |
| 24 | in index | barrier-free ETH: 25/29; Cybathlon: 36/58 | answer | answer | correct | 283 | 273 |
| 25 | open-ended | – | answer | answer | partially_correct | 217 | 179 |

Index counts are documents (chunk IDs without the chunk number); raw counts are articles.

## Off-topic qrels for questions whose gold facts are not in the corpus

**Q6** (what is e-sling?): 18 of 18 relevant chunks off topic.
- `ede695ab03381bf8b9aa35f708143fc2376aa78d_fixed_5` (0.9): judge “The text mentions a new electric airplane developed by ETH Zurich students, closely related to the question.” – chunk: “18 professors appointed at eth zurich: biochemistry. samuel zeeman has established himself as a leading international expert in the field of…”
- `212c7e570c295cdc83e98c6af76684e48d979746_fixed_2` (0.8): judge “The chunk mentions ETH Zurich projects, potentially related to new technologies but no direct mention of 'e-sling'.” – chunk: “nine professors appointed: science mission directorate at nasa from 2016 to 2022, and is an internationally sought-after expert in innovatio…”
- `2dd372c3799bd7d784d4cdd290819533fe16f8ef_fixed_2` (0.8): judge “The text mentions a research project involving students at ETH, indirectly relating to the e-sling.” – chunk: “cleverer kleber koppelt zugseil und motorprotein: the steinmetz and barral teams. this study was a collaboration between the teams of michel…”

**Q12** (how much of eth’s electricity consumpzon is due to compuzng? how did that develop over the years?): 18 of 26 relevant chunks off topic.
- `437cba79144cc72595780cde5087f93e6b093194_fixed_4` (0.5): judge “Provides some data about ETH's electricity consumption but lacks a comprehensive historical view.” – chunk: “new appointments at eth zurich: dr jake alexander** (*1980), currently lecturer and senior scientist at eth zurich, as adjunct professor in …”
- `71e1e118744fcb680c0409f539953ead305100c5_fixed_0` (0.5): judge “Some data related to computing at ETH is relevant but not comprehensive.” – chunk: “innovation cannot be taught it must be learned: global knowledge for switzerland lino guzzella gave an overview of the swiss educational lan…”
- `e6b2aec383514639d1be119678bbc4a3227327ec_fixed_0` (0.5): judge “Some data on the impact of computing on electricity consumption indirectly mentioned.” – chunk: “working from home no longer compulsory: **remote working still recommended** "if you are comfortable working from home, you should continue …”

**Q17** (how do birds learn new songs?): 42 of 43 relevant chunks off topic.
- `71e1e118744fcb680c0409f539953ead305100c5_fixed_0` (0.8): judge “Describes the process of song learning in birds observed at ETH.” – chunk: “innovation cannot be taught it must be learned: global knowledge for switzerland lino guzzella gave an overview of the swiss educational lan…”
- `a296d7561f95447281af8cd2a8dd0baa0da02b8e_fixed_0` (0.8): judge “Explains how song learning in birds is investigated at ETH.” – chunk: “underestimated future climate change: a more realistic model froelicher and his co-authors from the usa use one of the world's leading clima…”
- `212c7e570c295cdc83e98c6af76684e48d979746_fixed_5` (0.7): judge “It describes how birds learn songs, with some emphasis on research conducted at ETH.” – chunk: “nine professors appointed: on lilly joined eth zurich as a full professor in 2002. he is acknowledged as one of the world's leading scientis…”

**Q18** (what conneczons does eth have to hong kong?): 237 of 237 relevant chunks off topic.
- `71e1e118744fcb680c0409f539953ead305100c5_fixed_0` (0.8): judge “Mentions institutional agreements and exchanges related to Hong Kong.” – chunk: “innovation cannot be taught it must be learned: global knowledge for switzerland lino guzzella gave an overview of the swiss educational lan…”
- `fbd5b0304c2caa6b57d22c5a27cac8d5be8b8e2b_fixed_1` (0.8): judge “The text details ETH's connections with Hong Kong in terms of student and research exchanges.” – chunk: “ten professors appointed: . his visionary work has won several awards, including an erc starting grant. in his research, andreas fichtner us…”
- `9955af99ab82a0413d1a00256b3edeced886a7d9_fixed_0` (0.8): judge “Mentions student and research exchanges and institutional agreements related to Hong Kong.” – chunk: “kite award 2016: two dozen nominations "the 2016 kite award goes to mirko meboldt and his team for the project-oriented concept behind their…”

**Q20** (what are the current projections for the student numbers at eth?): 31 of 57 relevant chunks off topic.
- `fc16a734d3fd75d20787d46bd2d8dd0a1ebdd97c_fixed_0` (1.0): judge “The text accurately discusses projections for student numbers at ETH.” – chunk: “concern for switzerlands academic competitiveness: safeguarding academic competitiveness in its manifesto titled "manifesto of swiss univers…”
- `5e99b6bc567f1bd0e20064c64abf1325a506ee31_fixed_12` (0.8): judge “The text mentions projections for student increases between 2021-2028.” – chunk: “2014 retrospective: operated via brain waves. it produces varying amounts of a desired molecule depending on the user's thoughts. a new attr…”
- `10f7aa62419fff49a5d2f359d930b16bf5946b64_fixed_0` (0.8): judge “The text provides projections about student numbers at ETH with actual figures.” – chunk: “fostering scientific cooperation with asia: **opportunites, grants and exchanges** in its leading house role, eth zurich manages grant fundi…”

