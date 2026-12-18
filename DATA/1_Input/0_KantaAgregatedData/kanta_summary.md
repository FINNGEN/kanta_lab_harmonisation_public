**Table: summaryTest**

Summary for the kanta `TEST_NAME` + `MEASUREMENT_UNIT` pairs

* `TEST_NAME`: Character,  lab test name
* `MEASUREMENT_UNIT`: Character, lab test unit
* `n_records`: Integer, number of records for each `TEST_NAME` + `MEASUREMENT_UNIT` pair
* `n_subjects`: Integer, number of patients for each `TEST_NAME` + `MEASUREMENT_UNIT` pair (removed if <=5)


**Table: summaryValuesSource**

Source distrubution for the value for the `TEST_NAME` + `MEASUREMENT_UNIT` pairs

* `TEST_NAME`: Character, lab test name
* `MEASUREMENT_UNIT`: Character, lab test unit
* `unit_source`: label for the type of unit source
* `n_subjects`: Integer, number of subjects (removed if <=5)
* `n_records`: Integer, number of records


**Table: summaryUnitSource**

Source distributions for the units `TEST_NAME` + `MEASUREMENT_UNIT` pairs

* `TEST_NAME`: Character, lab test name
* `MEASUREMENT_UNIT`: Character, lab test unit
* `unit_source`: label for the type of unit source
* `n_subjects`: Integer, number of subjects (removed if <=5)
* `n_records`: Integer, number of records


**Table: summaryValues**

Value distributions for the `TEST_NAME` + `MEASUREMENT_UNIT` pairs

* `TEST_NAME`: Character, lab test name
* `MEASUREMENT_UNIT`: Character, lab test unit
* `n_subjects`: Integer, number of subjects (removed if <=5)
* `n_records`: Integer, number of records
* `decile`: Numeric, decile value
* `decile_MEASUREMENT_VALUE`: Numeric, decile of measurement value


**Table: summaryOutcomes**

Outcome distributions for the `TEST_NAME` + `MEASUREMENT_UNIT` pairs

* `TEST_NAME`: Character, lab test name
* `MEASUREMENT_UNIT`: Character, lab test unit
* `TEST_OUTCOME`: Character, test outcome
* `n_TEST_OUTCOME`: Integer, number of test outcomes
* `n_subjects`: Integer, number of subjects (removed if <=5)


**Table: summaryReference**

Reference ranges for the `TEST_NAME` + `MEASUREMENT_UNIT` pairs, per demographic bin

* `TEST_NAME`: Character, lab test name
* `MEASUREMENT_UNIT`: Character, lab test unit
* `DEMOGRAPHICS_BIN`: Character, `Adult-Female`, `Adult-Male`, `Minor-Female` or `Minor-Male`
* `REFERENCE_RANGE_LOW_MEDIAN`, `REFERENCE_RANGE_HIGH_MEDIAN`: Numeric, median of the low / high limits (empty for a side with too few limits)
* `n_records_low`, `n_subjects_low`, `n_records_high`, `n_subjects_high`: Integer, records and subjects of each side (removed if <=5)


**Table: summaryPosNeg**

Positive / negative result texts for the `TEST_NAME` + `MEASUREMENT_UNIT` pairs

* `TEST_NAME`: Character, lab test name
* `MEASUREMENT_UNIT`: Character, lab test unit
* `POS_NEG`: Character, `POS`, `NEG`, `ABOVE` or `BELOW`: the result text reads as positive, negative, above or below a limit
* `n_POS_NEG`: Integer, number of records
* `n_subjects`: Integer, number of subjects (removed if <=5)

`upstreamSettings.yaml` lists the settings the summaries were built with.


**Note on `MEASUREMENT_UNIT`**

The tables are keyed by `TEST_NAME` + `MEASUREMENT_UNIT`, the unit as it comes out of the preprocessing of
`kanta_lab_preprocessing` (v4-dev). A test can come both in a wrong unit, which `unitFix.tsv` fixes, and in the
right one.
