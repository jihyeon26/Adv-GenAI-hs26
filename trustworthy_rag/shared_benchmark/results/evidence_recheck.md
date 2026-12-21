# Top-5 evidence misses re-checked against the chunk text

| Benchmark | System | Retrieval | Listed evidence in top 5 | Misses | Answer in other top-5 chunks | Answer in top 5 |
|---|---|---|---:|---:|---:|---:|
| shared | Reference (B0) | first | 18/57 | 39 | 0 | 18/57 |
| shared | Reference (B0) | final | 38/57 | 19 | 3 | 41/57 |
| shared | Track F + E | first | 47/57 | 10 | 3 | 50/57 |
| shared | Track F + E | final | 53/57 | 4 | 3 | 56/57 |
| test | Reference (B0) | first | 10/31 | 21 | 0 | 10/31 |
| test | Reference (B0) | final | 25/31 | 6 | 2 | 27/31 |
| test | Track F + E | first | 24/31 | 7 | 2 | 26/31 |
| test | Track F + E | final | 29/31 | 2 | 2 | 31/31 |

Cases whose answer is in other top-5 chunks:

- shared/reference/final: G03-002, G03-004, G08-002
- shared/full_e/first: G03-004, G05-020, G06-020
- shared/full_e/final: G03-004, G05-020, G06-020
- test/reference/final: G06-013, G07-010
- test/full_e/first: G03-003, G07-010
- test/full_e/final: G03-003, G07-010
