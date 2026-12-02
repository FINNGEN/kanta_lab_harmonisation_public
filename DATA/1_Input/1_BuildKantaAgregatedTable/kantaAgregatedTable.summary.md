# Name Unit Value combinations

Name / unit / value coverage of `kantaAgregatedTable.tsv`, one row per `TEST_NAME` + `MEASUREMENT_UNIT` pair. An `X` under unit means the pair has a recorded unit; under value, that at least one of its records has a value.

| name | unit | value | n rows | % rows | n records | % rec |
| --- | --- | --- | --- | --- | --- | --- |
| X | X | X | 9,311 | 32.4% | 231,106,974 | 82.3% |
| X | X |  | 172 | 0.6% | 27,960 | 0.0% |
| X |  | X | 3,320 | 11.6% | 9,436,623 | 3.4% |
| X |  |  | 15,924 | 55.4% | 40,388,276 | 14.4% |
| total |  |  | 28,727 | 100% | 280,959,833 | 100% |

# Units

Where the unit of the records came from (`unit_source_injection_correction_na_p`). A pair counts in a source when some of its records come from it, so `% rows` does not add up to 100%. `n records` is approximate (shares are rounded).

| source | n rows | % rows | n records | % rec |
| --- | --- | --- | --- | --- |
| Source | 9,356 | 32.6% | 195,572,535 | 69.6% |
| PrimaryInjection | 973 | 3.4% | 35,561,002 | 12.7% |
| SecondaryCorrection | 0 | 0.0% | 0 | 0.0% |
|  | 19,759 | 68.8% | 49,826,296 | 17.7% |
| total | 28,727 | 100% | 280,959,833 | 100% |

# Values

Where the value of the records came from (`value_source_extracted_qcout_na_p`); `na` is records with no value. Same counting as Units.

| source | n rows | % rows | n records | % rec |
| --- | --- | --- | --- | --- |
| Source | 10,497 | 36.5% | 200,315,750 | 71.3% |
| Extracted | 3,526 | 12.3% | 32,278,257 | 11.5% |
| QCOut | 55 | 0.2% | 30,954 | 0.0% |
|  | 19,956 | 69.5% | 48,330,297 | 17.2% |
| total | 28,727 | 100% | 280,959,833 | 100% |

# Reference Ranges

Combinations of demographic bins with a reference range (`reference_range`): `AF` adult female, `AM` adult male, `MF` minor female, `MM` minor male. An `X` means the pair has a range for that bin; the row with no `X` has no reference range.

| AF | AM | MF | MM | n rows | % rows | n records | % rec |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  | 23,995 | 83.5% | 35,241,510 | 12.5% |
| X | X |  |  | 2,805 | 9.8% | 21,432,018 | 7.6% |
| X |  |  |  | 747 | 2.6% | 335,250 | 0.1% |
| X | X | X | X | 689 | 2.4% | 215,253,213 | 76.6% |
|  | X |  |  | 206 | 0.7% | 2,055,796 | 0.7% |
| X | X | X |  | 199 | 0.7% | 3,107,608 | 1.1% |
| X | X |  | X | 77 | 0.3% | 3,479,676 | 1.2% |
|  | X |  | X | 6 | 0.0% | 14,980 | 0.0% |
| X |  | X |  | 3 | 0.0% | 39,782 | 0.0% |
| total |  |  |  | 28,727 | 100% | 280,959,833 | 100% |

# Test Outcomes

Combinations of test outcomes (`test_outcome`, from `summaryOutcomes.tsv`), e.g. `N` normal, `A` abnormal, `L` / `H` low / high, `AA` / `LL` / `HH` very abnormal / low / high, `POS` / `NEG` positive / negative. An `X` means some records of the pair have that outcome; the row with no `X` has no test outcome.

| N | A | AA | L | LL | H | HH | POS | NEG | IND | I | n rows | % rows | n records | % rec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |  |  |  | 15,158 | 52.8% | 4,819,823 | 1.7% |
| X |  |  |  |  |  |  |  |  |  |  | 5,975 | 20.8% | 11,917,282 | 4.2% |
|  | X |  |  |  |  |  |  |  |  |  | 2,627 | 9.1% | 3,785,555 | 1.3% |
| X | X |  |  |  |  |  |  |  |  |  | 2,015 | 7.0% | 21,205,494 | 7.5% |
| X | X |  |  |  | X |  |  |  |  |  | 835 | 2.9% | 23,059,140 | 8.2% |
| X | X |  | X |  | X |  |  |  |  |  | 500 | 1.7% | 68,768,488 | 24.5% |
| X |  |  |  |  | X |  |  |  |  |  | 348 | 1.2% | 479,594 | 0.2% |
| X | X |  | X |  |  |  |  |  |  |  | 193 | 0.7% | 7,968,426 | 2.8% |
|  |  |  |  |  | X |  |  |  |  |  | 191 | 0.7% | 82,835 | 0.0% |
| X |  |  | X |  | X |  |  |  |  |  | 151 | 0.5% | 527,572 | 0.2% |
|  | X |  |  |  | X |  |  |  |  |  | 141 | 0.5% | 147,269 | 0.1% |
| X |  |  | X |  |  |  |  |  |  |  | 134 | 0.5% | 143,364 | 0.1% |
|  | X |  | X |  |  |  |  |  |  |  | 58 | 0.2% | 29,200 | 0.0% |
| X | X | X |  |  |  |  |  |  |  |  | 55 | 0.2% | 1,218,478 | 0.4% |
|  |  |  | X |  |  |  |  |  |  |  | 52 | 0.2% | 8,188 | 0.0% |
|  |  |  | X |  | X |  |  |  |  |  | 52 | 0.2% | 123,367 | 0.0% |
|  | X |  | X |  | X |  |  |  |  |  | 37 | 0.1% | 385,857 | 0.1% |
| X | X |  | X |  | X | X |  |  |  |  | 34 | 0.1% | 17,341,477 | 6.2% |
| X | X |  |  |  | X | X |  |  |  |  | 24 | 0.1% | 3,516,964 | 1.3% |
| X |  | X |  |  |  |  |  |  |  |  | 21 | 0.1% | 41,899 | 0.0% |
| X | X |  | X | X | X |  |  |  |  |  | 21 | 0.1% | 5,545,044 | 2.0% |
| X | X |  | X | X | X | X |  |  |  |  | 20 | 0.1% | 15,631,282 | 5.6% |
| X | X | X | X |  | X |  |  |  |  |  | 11 | 0.0% | 9,920,471 | 3.5% |
| X | X | X | X |  | X | X |  |  |  |  | 10 | 0.0% | 18,192,673 | 6.5% |
| X | X | X | X | X | X | X |  |  |  |  | 6 | 0.0% | 41,223,967 | 14.7% |
|  | X |  |  |  | X | X |  |  |  |  | 5 | 0.0% | 21,334 | 0.0% |
|  |  | X |  |  |  |  |  |  |  |  | 4 | 0.0% | 233 | 0.0% |
|  | X | X |  |  |  |  |  |  |  |  | 4 | 0.0% | 1,055 | 0.0% |
| X | X |  |  |  | X |  |  |  |  | X | 4 | 0.0% | 983,661 | 0.4% |
| X | X |  | X | X |  |  |  |  |  |  | 4 | 0.0% | 21,892 | 0.0% |
| X | X | X |  |  | X |  |  |  |  |  | 4 | 0.0% | 1,899,063 | 0.7% |
| X | X | X |  |  | X | X |  |  |  |  | 4 | 0.0% | 6,284,163 | 2.2% |
| X |  |  | X | X | X |  |  |  |  |  | 3 | 0.0% | 8,998 | 0.0% |
|  |  |  |  |  | X | X |  |  |  |  | 2 | 0.0% | 154 | 0.0% |
|  | X |  | X |  | X | X |  |  |  |  | 2 | 0.0% | 71,282 | 0.0% |
| X |  |  |  |  |  |  | X | X |  |  | 2 | 0.0% | 4,010 | 0.0% |
| X | X |  |  |  |  |  |  |  | X |  | 2 | 0.0% | 774,191 | 0.3% |
| X | X |  |  |  |  |  | X | X |  |  | 2 | 0.0% | 113,190 | 0.0% |
| X | X |  |  |  |  | X |  |  |  |  | 2 | 0.0% | 28,559 | 0.0% |
| X | X |  | X |  | X |  |  |  |  | X | 2 | 0.0% | 397,595 | 0.1% |
| X | X | X | X |  |  |  |  |  |  |  | 2 | 0.0% | 6,356 | 0.0% |
| X | X | X | X | X | X |  |  |  |  |  | 2 | 0.0% | 11,885,671 | 4.2% |
|  |  |  | X |  | X | X |  |  |  |  | 1 | 0.0% | 12,438 | 0.0% |
|  |  |  | X | X | X |  |  |  |  |  | 1 | 0.0% | 24,113 | 0.0% |
|  | X |  | X |  |  | X |  |  |  |  | 1 | 0.0% | 826 | 0.0% |
| X |  |  |  |  |  |  |  |  | X |  | 1 | 0.0% | 8,539 | 0.0% |
| X |  |  |  |  |  | X |  |  |  |  | 1 | 0.0% | 12,120 | 0.0% |
| X |  |  |  |  | X |  |  |  |  | X | 1 | 0.0% | 4,539 | 0.0% |
| X | X |  | X |  |  |  |  |  | X |  | 1 | 0.0% | 1,411,145 | 0.5% |
| X | X | X |  |  |  |  | X | X |  |  | 1 | 0.0% | 900,997 | 0.3% |
| total |  |  |  |  |  |  |  |  |  |  | 28,727 | 100% | 280,959,833 | 100% |
