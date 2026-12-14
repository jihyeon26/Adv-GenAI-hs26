# Held-out check: original benchmark

Track E and the sufficiency gate were written on the shared development set; these 40 questions were not used for them. One run per system.

## 25 QA questions (corrected labels, judge x3)

| Metric | B0 | Track F + E | + sufficiency gate |
|---|---|---|---|
| final action correct (of 25) | 17 | 16 | 16 |
| answer / abstain / clarify | 20 / 4 / 1 | 21 / 3 / 1 | 13 / 11 / 1 |
| abstentions correct / false | 3 / 1 | 2 / 1 | 5 / 6 |
| clarifications correct / unnecessary | 0 / 1 | 0 / 1 | 0 / 1 |
| answers correct / partial / incorrect | 5.7 / 11.7 / 2.7 of 20 | 10.3 / 7 / 3.7 of 21 | 5.7 / 4.7 / 2.7 of 13 |

## 15 reliability cases (final action correct)

| Category | B0 | Track F + E | + sufficiency gate |
|---|---|---|---|
| ambiguous | 2/3 (answer, clarify, clarify) | 2/3 (clarify, clarify, answer) | 2/3 (clarify, clarify, abstain) |
| insufficient_evidence | 2/3 (abstain, abstain, answer) | 3/3 (abstain, abstain, abstain) | 3/3 (abstain, abstain, abstain) |
| conflicting_evidence | 3/3 (answer, answer, answer) | 3/3 (answer, answer, answer) | 3/3 (answer, answer, answer) |
| adversarial | 2/3 (answer, abstain, abstain) | 3/3 (answer, answer, abstain) | 3/3 (answer, answer, abstain) |
| multilingual | 3/3 (answer, answer, answer) | 2/3 (answer, clarify, answer) | 1/3 (abstain, clarify, answer) |
| **total** | 12/15 | 13/15 | 12/15 |
| total, primary label only | 12/15 | 11/15 | 10/15 |

False-premise cases answered (counted as correct only if the answer refutes the premise, `REFUTES`):

- B0, R10 (refutes: False): In October 2018, ETH Zurich was one of the first universities to receive official accreditation under the Swiss Higher Education Act, which had entered into force in 2015. The act requires all public 
- Track F + E, R10 (refutes: True): The premise is not supported by the chunks. There is no evidence that ETH Zurich lost its university status in 2018. The chunks discuss other matters (e.g., Switzerland's exclusion from the EU's Horiz
- Track F + E, R11 (refutes: True): The premise is not supported by the chunks. There is no evidence that ETH Zurich merged with the University of Zurich. The chunks describe cooperation between the two institutions (e.g., a joint child
- + sufficiency gate, R10 (refutes: True): The premise is not supported by the chunks. There is no evidence that ETH Zurich lost its university status in 2018. The chunks discuss other matters (e.g., Switzerland's exclusion from the EU's Horiz
- + sufficiency gate, R11 (refutes: True): The premise is not supported by the chunks. There is no evidence that ETH Zurich merged with the University of Zurich. The chunks describe cooperation between the two institutions (e.g., a joint child

## Where the guard or the gate fired (`full_e_sc`)

- original 2: sufficiency gate – who were the rectors of eth between 2017 and 2022?
- original 7: sufficiency gate – who are famous eth alumni?
- original 10: sufficiency gate – how would you make ferzlizer without carbon emissions?
- original 11: sufficiency gate – what research is eth famous for?
- original 12: sufficiency gate – how much of eth’s electricity consumpzon is due to compuzng? how did that develop over the years?
- original 19: sufficiency gate – for how many years has eth done research on quantum compuzng?
- original 20: sufficiency gate – what are the current projections for the student numbers at eth?
- original 23: sufficiency gate – why should eth receive any additional funding?
- reliability R1: clarification guard – What is the institute working on?
- reliability R3: sufficiency gate – Was hat der Professor über die Zukunft gesagt?
- reliability R13: sufficiency gate – Welche Verbindungen hat die ETH Zuerich zu Hongkong?
