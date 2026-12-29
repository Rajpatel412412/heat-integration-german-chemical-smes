# Heat Integration in German Chemical SMEs: Code and Data

Python code and data for a techno-economic screening of heat integration in German chemical companies,
based on public energy and waste-heat data. Part of a Master's thesis by Raj Patel.

## Contents

| Folder | Content |
|---|---|
| `01_sources/raw_downloads/pfa/` | Data table of the federal waste-heat platform (Plattform für Abwärme) |
| `02_data/` | Company dataset, source register and all result files |
| `03_scripts/` | Python code |
| `04_outputs/` | Charts and an Excel workbook with live formulas |

## How to run

```bash
pip install -r requirements.txt
python3 03_scripts/run_all.py
```

`run_all.py` rebuilds the dataset, the Pinch Analysis (Problem Table Algorithm), the techno-economic cases,
the sensitivity and Monte Carlo analyses, all charts and the Excel workbook.

## Notes on the data

- Every value is labelled as Reported, Derived or Scenario and linked to a source ID in `02_data/source_register.csv`.
- Case A is an illustrative process with assumed streams. All investment costs are scenario values, not company data.
- The source documents are not included, for copyright reasons. Their links are in the source register.
- Waste-heat platform data: Bundesstelle für Energieeffizienz (BfEE), licence CC BY 4.0.
