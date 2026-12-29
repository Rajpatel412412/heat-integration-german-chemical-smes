"""run_all.py - reproduce every dataset, chart and the Excel workbook in order.
Usage (from project root):  .venv/bin/python -I 03_scripts/run_all.py
Then recalculate the workbook formulas (LibreOffice) - see README.md."""
import runpy, pathlib
HERE = pathlib.Path(__file__).resolve().parent
for s in ["01_build_dataset.py", "02_pinch_analysis.py", "03_techno_economic.py", "04_charts.py", "07_sme_screening.py", "09_historical_recovery.py", "10_balanced_panel.py", "11_review_additions.py", "12_real_site_ranges.py", "05_build_workbook.py", "06_reference_list.py"]:
    print(f"\n===== {s} =====")
    runpy.run_path(str(HERE / s), run_name="__main__")
