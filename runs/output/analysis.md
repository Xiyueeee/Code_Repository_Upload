# Auxiliary analysis (descriptive)

- Paired F1 B3 - B0: +0.000 (95% bootstrap CI [-0.0833, 0.0832])
- McNemar exact on conflict-flag discordance: p = 1.0
- Auxiliary API cost: 72 calls, ¥0.1199 (¥4/M input, ¥6/M output)

## Failure taxonomy (conflict gold = true but not reported)

| condition | not_visible | visible_not_reported |
|---|---:|---:|
| B0 | 0 | 2 |
| B0+ | 0 | 0 |
| B1 | 6 | 1 |
| B2 | 18 | 0 |
| B3 | 0 | 2 |
