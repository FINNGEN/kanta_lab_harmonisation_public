# Outside evidence: what the lab code is

The data in the repo shows what the values look like; only the lab says what the test is (specimen, method, unit,
reference range). Search the web for the Kanta code as the labs write it, in **Finnish** sources only.

## When to search, and how much

- **Search** when the case turns on what the test is: the specimen (SpecimenMismatch, SharedProperty), the method
  (two concepts that differ only in the method), the unit of a new pair (MISSING), a real difference (an Ignore
  warning).
- **Usually one or two targeted searches.** If they find no Finnish page, stop and say so.
- **Not needed** when no lab page could change the answer: an error about a concept (a missing target unit, a
  Group with mixed units), or a pure 10^n factor error where the raw values already match the siblings. Write
  "Sources: not needed: <why>".
- **No Finnish source found** does not lower the confidence when the repo evidence is strong (sibling consensus,
  matching deciles, the values after the test). Say that the decision rests on the repo data, and name the evidence
  that carried it.

## Writing the code

Finnish lab codes are `<specimen>-<analyte>`. In the lab catalogues a one-letter specimen has a space before the
dash: `P -TT-INR`, `B -Hb`, `S -Ca-Ion`, `U -Alb`; two letters do not: `fP-Gluk`, `cB-Hb`, `aB-pO2`. Kanta writes
them in lower case without the space (`p-tt-inr`).

- **Search the short code, not the long Kanta name.** Kanta names are often free-text variants
  (`b-hemoglobiini-a1c`); catalogues use the short code (`B -HbA1c`).
- **A prefix-less Kanta name** (`leukosyytit`, `mono`) has no catalogue page: search the prefixed codes
  (`B -Leuk`, `U -Leuk`).
- **The national code number** (Kuntaliitto) is the most precise search term; look it up first when you can.
- **Sample metadata** written with the request (bladder time `rakkoaika`, time since the last void) is not a test:
  the Finnish source is a sample-collection instruction (näytteenotto-ohje, potilasohje), not a catalogue.

Specimen letters: `B` whole blood, `P` plasma, `S` serum, `U` urine, `E` red cells, `L` leukocytes, `Li`
cerebrospinal fluid, `F` faeces, `Pf` pleural fluid, `Sy` synovial fluid, `As` ascites, `Bm` bone marrow; a
lowercase first letter qualifies it: `f` fasting, `a` arterial, `v` venous, `c` capillary, `d` 24 h (`dU`).
`DATA/2_Harmonisation/specimenSystems.tsv` maps each prefix to the `has_system` values it can have.

## Sources: Finnish only

The repo maps **Finnish** lab values (Kanta), so only Finnish sources say what a Kanta code is. Do not use labs of
other countries, even when they use similar codes (Swedish `kB-`, Estonian, Danish pages come up often): their
tests, methods and ranges can differ. A general web search returns mostly those; restrict it to Finnish sites with
`site:` (e.g. `site:fimlab.fi "B -HbA1c"`).

1. **Finnish lab catalogues** (tutkimusohjekirja), each with one page per test: specimen tube, method, units,
   reference ranges.
   - HUSLAB / HUS Diagnostiikkakeskus: the old `huslab.fi/ohjekirja` addresses redirect to
     `diagnostiikka.hus.fi/hakusivu`, whose search runs in JavaScript and returns nothing to a fetch. Find its test
     pages through a web search (`site:diagnostiikka.hus.fi` or `site:huslab.fi`).
   - Fimlab: https://fimlab.fi/ (Tutkimusohjekirja; English test pages under `fimlab.fi/en/`), found with
     `site:fimlab.fi`.
   - Nordlab: https://www.nordlab.fi/ (Tutkimusohjekirja); do not guess its search URLs (`?s=` returned 404).
   - ISLAB / Itä-Suomen laboratoriokeskus: https://www.islab.fi/
   - Tyks Laboratoriot (Varha): https://www.varha.fi/ (Tutkimusohjekirja)
2. **The national lab test code list** (Kuntaliitto, Laboratoriotutkimusnimikkeistö): the official name,
   specimen and code number. Search "Laboratoriotutkimusnimikkeistö" on https://www.kuntaliitto.fi/ (e.g. the
   2021 guide: https://www.kuntaliitto.fi/sites/default/files/media/file/Laboratoriotutkimusnimikkeist%C3%B6-2021-ohjeistus.pdf).
3. Other Finnish sources: other Finnish labs (e.g. SYNLAB Suomi, Mehiläinen, Terveystalo), wellbeing services
   counties' instructions (e.g. hyvaep.fi), and Finnish clinical guidance (Terveyskirjasto, Käypä hoito,
   https://www.terveyskirjasto.fi/, https://www.kaypahoito.fi/).

**Never cite risteys.finngen.fi.** Its lab-test pages are made from this harmonisation, so citing them is circular.

LOINC (https://loinc.org/<code>) is not a source for the lab code: read it only for what a **concept** means
(system, method, notes).

## How to use and cite

- **Cite only pages you opened** (fetched and read). A search snippet, a page you did not open, or what you know
  from elsewhere is not a source: do not present it as evidence. A PDF whose text cannot be read is not a source
  either.
- Quote what the source says that settles the case (e.g. "venous blood in a 3.2 % citrate tube"), not a summary.
- Cite every URL under **Sources** in the Evidence of the case report.
- Say when **no Finnish source** was found, and that the decision rests on the repo data.
- A source that contradicts the data in the repo (e.g. a unit the deciles do not support) is reported as such;
  the data of the repo wins for the unit, the source for the specimen and the method.
