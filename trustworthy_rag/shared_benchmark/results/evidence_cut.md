# Evidence position vs. the 700-character cut (shared benchmark v1.0, no LLM)

57 ANSWER cases with evidence chunk IDs. A case is *visible* if at least one evidence chunk shows the whole quoted passage within the first 700 characters.

Evidence chunk IDs: 99 unique (114 mentions in 77 cases); 99 in the shared index; 25 among the 707 chunks judged in the starting qrels.

| Case status | Cases | Evidence chunks |
|---|---:|---:|
| visible | 25 | 28 |
| partly cut | 7 | 9 |
| hidden | 22 | 34 |
| not located | 3 | 9 |

Cases whose evidence is not fully visible to the generator:

- G01-003 (Difficult retrieval): `080c78bc9f2d2a95f48efa16ab7dc6b169fe08bd_fixed_6` hidden (1255–1332 of 1926)
- G01-006 (Adversarial / false premise): `245fa96d5be0410ba2325d6203a2308e06fb6513_fixed_0` partly cut (184–728 of 2626); `a775e32ee78c089f62a1c2948223e553c7651ca5_fixed_1` hidden (1714–1815 of 2204)
- G02-001 (Standard factual): `06fcc05a6d53b58f25f39928c259f6b5ba43e441_fixed_0` partly cut (92–1039 of 1040)
- G02-002 (Standard factual): `8adacd9ad5e2ee98d5e97dfe98c7b2587a0694ba_fixed_0` partly cut (519–1467 of 2087); `f41da84c2472cdccedce45f7c75f46944928963d_fixed_1` partly cut (539–786 of 1524)
- G03-004 (Difficult retrieval): `b129697af2fe4b532cd5ca8d8b94a89e33578d25_fixed_0` hidden (1131–1168 of 2550); `5ea98d151f579d366f4792478dce959af1bf84a4_fixed_0` hidden (1291–1358 of 1677)
- G03-009 (Multilingual / code-switch): `be7a68bb6b23992ff2ae8b4ee7c941d8cc19ba9b_fixed_0` hidden (1332–1393 of 2487)
- G03-010 (Recovery-triggering): `be7a68bb6b23992ff2ae8b4ee7c941d8cc19ba9b_fixed_0` hidden (1945–2038 of 2487)
- G04-004 (Multilingual / code-switch): `966be9dc309a718fef3a85c1fa7d239830ffb3eb_fixed_0` not located (None–None of 2558); `966be9dc309a718fef3a85c1fa7d239830ffb3eb_fixed_1` hidden (1138–1243 of 1999)
- G05-002 (Temporal): `114cf28f1305f69a54390da24c9b1da17ff39238_fixed_0` hidden (1795–1940 of 1941)
- G05-003 (Difficult retrieval): `1483b2be5557b660a8f7e3711054d4de141b1798_fixed_0` hidden (1793–1974 of 2494)
- G05-008 (Temporal): `024f152e8199259d7f7829a55fc8f7cb47a1f332_fixed_0` hidden (1080–1200 of 1566)
- G05-009 (Multilingual / code-switch): `dc833a71019a6afc8625621789530bb82cba7bee_fixed_0` partly cut (229–1270 of 2642)
- G05-010 (Standard factual): `cd15685311c2a7f14e1b9d16387a86ee5173c84c_fixed_0` hidden (846–1332 of 2689)
- G05-016 (Difficult retrieval): `a8ae1cb8fd4a2000545ee5466f558c28d4395b01_fixed_0` hidden (2088–2531 of 2720)
- G05-018 (Standard factual): `ef3609691af27edc223715419b5b4dd763a843ed_fixed_0` hidden (2248–2339 of 2787)
- G05-023 (Difficult retrieval): `368c46cc7cce95d500fb4502e169603b7fc69495_fixed_0` hidden (1604–1749 of 2499)
- G05-025 (Standard factual): `d40fd10013e008f0b539b4ed7cad1ff2fbfb29e3_fixed_0` hidden (1486–1566 of 2667)
- G06-002 (Difficult retrieval): `b860db85f5846dee97097973bdf7ed5d7515adfa_fixed_0` partly cut (618–913 of 1051)
- G06-008 (Difficult retrieval): `0f9b6bf85272a8397cfd43d760fd42ccece101c3_fixed_0` hidden (1004–1850 of 2588)
- G06-010 (Adversarial / false premise): `76bd3bd79a452a4165fc77cf96acc90af370596a_fixed_0` partly cut (667–807 of 1142)
- G06-014 (Standard factual): `fb88f000961fb424420d6f01fd9dbad7eeb72722_fixed_0` hidden (1077–1197 of 2749)
- G07-002 (Standard factual): `fe974c8e3962883630d1ef68fdf19f3c83bae1b4_fixed_0` hidden (726–844 of 2593)
- G07-003 (Temporal): `a54e3c793854faafd91670b8105b1db5f0a1bfee_fixed_4` hidden (1518–1616 of 2078)
- G08-009 (Multilingual / code-switch): `96f74dff6dc700b45362e012b5000ca573d62d29_fixed_1` hidden (1060–1211 of 1655); `575528c7099b2d30d653e9c7f58d520b3ca1d2e7_fixed_0` hidden (2253–2356 of 2712)
- G10-009 (Standard factual): `66f182671a0bbbdd2d44be66feff52c787dab74d_fixed_0` partly cut (181–1284 of 2494); `66f182671a0bbbdd2d44be66feff52c787dab74d_fixed_1` hidden (2059–2128 of 2435)
- G11-003 (Difficult retrieval): `cfad933d98a194fae4e9aa8a2cef8bb0875b5eda_fixed_0` not located (None–None of 2246); `cfad933d98a194fae4e9aa8a2cef8bb0875b5eda_fixed_1` hidden (1754–1824 of 1824)
- G12-002 (Standard factual): `eaf2458977722e64f3f5310cbefe412e8a6f0110_fixed_0` hidden (1284–1942 of 2801)
- G12-003 (Difficult retrieval): `306a9e6d3dad9f3314ce81b08ef66c080a70ecf7_fixed_0` hidden (1510–1694 of 2316)
- G12-004 (Temporal): `ce3587b11a2e1bf5e2d0633633569f14cb79bed9_fixed_0` hidden (1220–1355 of 2013)

*not located*: the quoted passage could not be matched (paraphrased note or German/English mismatch); these cases are left out of the visible / cut split.
