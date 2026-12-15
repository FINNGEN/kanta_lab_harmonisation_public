# Outside evidence: what the lab code is

Outside evidence is **always** gathered (step 2): the data in the repo shows what the values look like, but
only the lab says what the test is (specimen, method, unit, reference range). Search the web for the Kanta code
as the labs write it.

## Writing the code

Finnish lab codes are `<specimen>-<analyte>`. In the lab catalogues a one-letter specimen has a space before the
dash: `P -TT-INR`, `B -Hb`, `S -Ca-Ion`, `U -Alb`; two letters do not: `fP-Gluk`, `cB-Hb`, `aB-pO2`. Kanta writes
them in lower case without the space (`p-tt-inr`). Search both forms, with and without the national code number.

Specimen letters: `B` whole blood, `P` plasma, `S` serum, `U` urine, `E` red cells, `L` leukocytes, `Li`
cerebrospinal fluid, `F` faeces, `Pf` pleural fluid, `Sy` synovial fluid, `As` ascites, `Bm` bone marrow; a
lowercase first letter qualifies it: `f` fasting, `a` arterial, `v` venous, `c` capillary, `d` 24 h (`dU`).
`DATA/2_Harmonisation/specimenSystems.tsv` maps each prefix to the `has_system` values it can have.

## Sources: Finnish only

The repo maps **Finnish** lab values (Kanta), so only Finnish sources say what a Kanta code is. Do not use labs of
other countries, even when they use similar codes: their tests, methods and ranges can differ.

1. **Finnish lab catalogues** (tutkimusohjekirja), each with one page per test: specimen tube, method, units,
   reference ranges.
   - HUSLAB / HUS Diagnostiikkakeskus: https://huslab.fi/ (Ohjekirja)
   - Fimlab: https://fimlab.fi/ (Tutkimusohjekirja)
   - Nordlab: https://www.nordlab.fi/ (Tutkimusohjekirja)
   - ISLAB / Itä-Suomen laboratoriokeskus: https://www.islab.fi/
   - Tyks Laboratoriot (Varha): https://www.varha.fi/ (Tutkimusohjekirja)
2. **The national lab test code list** (Kuntaliitto, Laboratoriotutkimusnimikkeistö): the official name,
   specimen and code number. Search "Laboratoriotutkimusnimikkeistö" on https://www.kuntaliitto.fi/ (e.g. the
   2021 guide: https://www.kuntaliitto.fi/sites/default/files/media/file/Laboratoriotutkimusnimikkeist%C3%B6-2021-ohjeistus.pdf).
3. Other Finnish sources: other Finnish labs (e.g. SYNLAB Suomi, Mehiläinen, Terveystalo) and Finnish clinical guidance (Terveyskirjasto, Käypä hoito,
   https://www.terveyskirjasto.fi/, https://www.kaypahoito.fi/).

LOINC (https://loinc.org/<code>) is not a source for the lab code: read it only for what a **concept** means
(system, method, notes).

## How to use and cite

- Quote what the source says that settles the case (e.g. "venous blood in a 3.2 % citrate tube"), not a summary.
- Cite every URL under **Sources** in the Evidence of the case report.
- Say when **no Finnish source** was found: the evidence is then only the data of the repo and the naming
  convention, and the confidence of the scenario is lower.
- A source that contradicts the data in the repo (e.g. a unit the deciles do not support) is reported as such;
  the data of the repo wins for the unit, the source for the specimen and the method.
