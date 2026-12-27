| System | Scenario | Passed validator | Correct status | Vetoes | Trip cost (ILS, passing runs) | Avg tokens | Avg seconds | $ per run |
|---|---|---|---|---|---|---|---|---|
| Single agent | s1 | 1/3 | 1/3 | - | 19,950-19,950 | 30,709 | 69 | 0.009 |
| Single agent | s2 | 2/3 | 2/3 | - | 14,260-17,305 | 30,483 | 67 | 0.009 |
| Single agent | s3 | 1/3 | 1/3 | - | 18,945-18,945 | 30,166 | 68 | 0.009 |
| Single agent | s4 | 0/3 | 3/3 | - | - | 20,371 | 27 | 0.004 |
| Tiered single agent | s1 | 3/3 | 3/3 | - | 18,865-21,310 | 43,274 | 90 | 0.064 |
| Tiered single agent | s2 | 3/3 | 3/3 | - | 17,185-17,245 | 53,102 | 121 | 0.113 |
| Tiered single agent | s3 | 3/3 | 3/3 | - | 18,275-20,650 | 51,328 | 106 | 0.096 |
| Tiered single agent | s4 | 0/3 | 3/3 | - | - | 39,879 | 59 | 0.073 |
| Team | s1 | 3/3 | 3/3 | 0 | 19,450-21,750 | 149,884 | 165 | 0.029 |
| Team | s2 | 3/3 | 3/3 | 0 | 16,350-16,650 | 94,883 | 119 | 0.060 |
| Team | s3 | 3/3 | 3/3 | 0 | 18,350-21,750 | 164,870 | 191 | 0.043 |
| Team | s4 | 3/3 | 3/3 | 1 | - | 186,186 | 257 | 0.169 |

| System | Passed | $ for all 12 runs | $ per run | $ per passing run |
|---|---|---|---|---|
| Single agent | 4/12 | 0.10 | 0.008 | 0.024 |
| Tiered single agent | 9/12 | 1.04 | 0.087 | 0.115 |
| Team | 12/12 | 0.90 | 0.075 | 0.075 |
