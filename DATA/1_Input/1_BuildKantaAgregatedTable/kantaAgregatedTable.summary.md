# Name Unit Value combinations

Name / unit / value coverage of `kantaAgregatedTable.tsv`, one row per `TEST_NAME` + `MEASUREMENT_UNIT` pair. An `X` under unit means the pair has a recorded unit; under value, that at least one of its records has a value.

| name | unit | value | n rows | % rows | n records | % rec |
| --- | --- | --- | --- | --- | --- | --- |
| X | X | X | 9,323 | 32.4% | 230,853,360 | 82.2% |
| X | X |  | 172 | 0.6% | 27,960 | 0.0% |
| X |  | X | 3,359 | 11.7% | 10,491,115 | 3.7% |
| X |  |  | 15,921 | 55.3% | 39,587,196 | 14.1% |
| total |  |  | 28,775 | 100% | 280,959,631 | 100% |

# Units

Where the unit of the records came from (`unit_source_extracted_injection_na_p`). A pair counts in a source when some of its records come from it, so `% rows` does not add up to 100%. `n records` is approximate (shares are rounded).

| source | n rows | % rows | n records | % rec |
| --- | --- | --- | --- | --- |
| Source | 9,360 | 32.5% | 195,572,647 | 69.6% |
| Extracted | 762 | 2.6% | 10,279,798 | 3.7% |
| PrimaryInjection | 415 | 1.4% | 25,023,950 | 8.9% |
|  | 19,820 | 68.9% | 50,079,773 | 17.8% |
| total | 28,775 | 100% | 280,959,631 | 100% |

# Values

Where the value of the records came from (`value_source_extracted_qcout_na_p`); `na` is records with no value. Same counting as Units.

| source | n rows | % rows | n records | % rec |
| --- | --- | --- | --- | --- |
| Source | 10,503 | 36.5% | 200,316,027 | 71.3% |
| Extracted | 3,570 | 12.4% | 32,327,868 | 11.5% |
| QCOut | 56 | 0.2% | 32,387 | 0.0% |
|  | 19,953 | 69.3% | 48,278,783 | 17.2% |
| total | 28,775 | 100% | 280,959,631 | 100% |

# Reference Ranges

Combinations of demographic bins with a reference range (`reference_range_AF`, `_AM`, `_MF`, `_MM`): `AF` adult female, `AM` adult male, `MF` minor female, `MM` minor male. An `X` means the pair has a range for that bin; the row with no `X` has no reference range.

| AF | AM | MF | MM | n rows | % rows | n records | % rec |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  | 24,332 | 84.6% | 35,220,349 | 12.5% |
| X | X |  |  | 2,516 | 8.7% | 21,167,293 | 7.5% |
| X |  |  |  | 724 | 2.5% | 662,810 | 0.2% |
| X | X | X | X | 671 | 2.3% | 214,811,164 | 76.5% |
|  | X |  |  | 250 | 0.9% | 2,080,742 | 0.7% |
| X | X | X |  | 192 | 0.7% | 3,208,085 | 1.1% |
| X | X |  | X | 82 | 0.3% | 3,755,841 | 1.3% |
|  | X |  | X | 5 | 0.0% | 13,565 | 0.0% |
| X |  | X |  | 3 | 0.0% | 39,782 | 0.0% |
| total |  |  |  | 28,775 | 100% | 280,959,631 | 100% |

# Test Outcomes

Combinations of test outcomes (`test_outcome`, from `summaryOutcomes.tsv`), e.g. `N` normal, `A` abnormal, `L` / `H` low / high, `AA` / `LL` / `HH` very abnormal / low / high, `POS` / `NEG` positive / negative. An `X` means some records of the pair have that outcome; the row with no `X` has no test outcome.

| N | A | AA | L | LL | H | HH | POS | NEG | IND | I | n rows | % rows | n records | % rec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |  |  |  | 16,636 | 57.8% | 4,912,170 | 1.7% |
| X |  |  |  |  |  |  |  |  |  |  | 5,101 | 17.7% | 12,069,797 | 4.3% |
|  | X |  |  |  |  |  |  |  |  |  | 2,372 | 8.2% | 3,776,352 | 1.3% |
| X | X |  |  |  |  |  |  |  |  |  | 1,913 | 6.6% | 21,097,824 | 7.5% |
| X | X |  |  |  | X |  |  |  |  |  | 815 | 2.8% | 23,036,802 | 8.2% |
| X | X |  | X |  | X |  |  |  |  |  | 498 | 1.7% | 68,759,198 | 24.5% |
| X |  |  |  |  | X |  |  |  |  |  | 285 | 1.0% | 477,448 | 0.2% |
| X | X |  | X |  |  |  |  |  |  |  | 187 | 0.6% | 7,969,083 | 2.8% |
|  |  |  |  |  | X |  |  |  |  |  | 169 | 0.6% | 87,381 | 0.0% |
|  | X |  |  |  | X |  |  |  |  |  | 126 | 0.4% | 146,057 | 0.1% |
| X |  |  | X |  | X |  |  |  |  |  | 123 | 0.4% | 434,627 | 0.2% |
| X |  |  | X |  |  |  |  |  |  |  | 94 | 0.3% | 184,704 | 0.1% |
|  | X |  | X |  |  |  |  |  |  |  | 59 | 0.2% | 29,326 | 0.0% |
| X | X | X |  |  |  |  |  |  |  |  | 55 | 0.2% | 1,218,478 | 0.4% |
|  |  |  | X |  | X |  |  |  |  |  | 52 | 0.2% | 123,367 | 0.0% |
|  |  |  | X |  |  |  |  |  |  |  | 49 | 0.2% | 8,194 | 0.0% |
|  | X |  | X |  | X |  |  |  |  |  | 37 | 0.1% | 385,850 | 0.1% |
| X | X |  | X |  | X | X |  |  |  |  | 34 | 0.1% | 17,294,994 | 6.2% |
| X | X |  |  |  | X | X |  |  |  |  | 23 | 0.1% | 3,519,610 | 1.3% |
| X |  | X |  |  |  |  |  |  |  |  | 21 | 0.1% | 41,899 | 0.0% |
| X | X |  | X | X | X |  |  |  |  |  | 21 | 0.1% | 5,544,973 | 2.0% |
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
|  |  |  |  |  | X | X |  |  |  |  | 2 | 0.0% | 154 | 0.0% |
|  | X |  | X |  | X | X |  |  |  |  | 2 | 0.0% | 71,282 | 0.0% |
| X |  |  | X | X | X |  |  |  |  |  | 2 | 0.0% | 5,891 | 0.0% |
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
| X |  |  |  |  |  |  |  | X |  |  | 1 | 0.0% | 164 | 0.0% |
| X |  |  |  |  |  |  | X | X |  |  | 1 | 0.0% | 3,846 | 0.0% |
| X |  |  |  |  |  | X |  |  |  |  | 1 | 0.0% | 12,120 | 0.0% |
| X |  |  |  |  | X |  |  |  |  | X | 1 | 0.0% | 4,539 | 0.0% |
| X |  |  |  |  | X | X |  |  |  |  | 1 | 0.0% | 87 | 0.0% |
| X | X |  | X |  |  |  |  |  | X |  | 1 | 0.0% | 1,411,145 | 0.5% |
| X | X | X |  |  |  |  | X | X |  |  | 1 | 0.0% | 900,997 | 0.3% |
| total |  |  |  |  |  |  |  |  |  |  | 28,775 | 100% | 280,959,631 | 100% |

# Test Pos/Neg

Combinations of the result texts read as positive / negative (`test_pos_neg`, from `summaryPosNeg.tsv`): `POS` positive, `NEG` negative, `ABOVE` / `BELOW` above / below a limit. An `X` means some records of the pair have that label; the row with no `X` has none.

| POS | NEG | ABOVE | BELOW | n rows | % rows | n records | % rec |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  | 22,991 | 79.9% | 251,536,385 | 89.5% |
|  | X |  |  | 2,193 | 7.6% | 1,863,264 | 0.7% |
|  |  |  | X | 1,713 | 6.0% | 1,362,316 | 0.5% |
| X | X |  |  | 1,020 | 3.5% | 11,070,136 | 3.9% |
|  |  | X | X | 333 | 1.2% | 2,730,138 | 1.0% |
|  |  | X |  | 136 | 0.5% | 516,672 | 0.2% |
|  | X |  | X | 119 | 0.4% | 178,679 | 0.1% |
| X |  |  |  | 93 | 0.3% | 3,041,371 | 1.1% |
| X | X |  | X | 56 | 0.2% | 1,387,605 | 0.5% |
|  | X | X | X | 53 | 0.2% | 2,725,103 | 1.0% |
| X | X | X | X | 53 | 0.2% | 3,428,963 | 1.2% |
| X | X | X |  | 7 | 0.0% | 1,034,007 | 0.4% |
|  | X | X |  | 4 | 0.0% | 82,807 | 0.0% |
| X |  |  | X | 2 | 0.0% | 2,054 | 0.0% |
| X |  | X |  | 1 | 0.0% | 88 | 0.0% |
| X |  | X | X | 1 | 0.0% | 43 | 0.0% |
| total |  |  |  | 28,775 | 100% | 280,959,631 | 100% |
