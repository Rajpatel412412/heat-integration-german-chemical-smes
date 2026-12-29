"""
09_historical_recovery.py - builds the Historical Data Recovery outputs (30.11.2026).

Inputs : recovery_entry.py (recovered observations, sources S37-S52), company_data_long.csv and
         derived_values.csv (existing dataset - read only, never modified).
Outputs: 02_data/historical_data_recovery.csv
         02_data/company_year_data_availability.csv
Matrix status codes:
  V = verified, directly reported company/site value      D = derived/calculated from reported values
  E = estimated (chart reading)                           G = group-level only (not allocated to the company)
  N = not publicly disclosed / not located after search   C = conflicting values between official sources
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from config import DATA, CHARTS, compact
from data_entry import SOURCES
from recovery_entry import SOURCES_R, R, WB

ARCHIVE_TS = {"S37": "20250126155442", "S38": "20210124130403", "S39": "20240630130520", "S40": "20240610230223", "S41": "20240630023056", "S42": "20250408181711"}
SRC = {s[0]: s for s in SOURCES + SOURCES_R}
COMPANIES = ["Oemeta Chemische Werke", "Karl Bucher", "KAPP-Chemie", "Follmann Chemie", "Worlée-Chemie", "Dr. Weigert", "Pulcra Chemicals"]
YEARS = range(2015, 2027)


def recovery_csv():
    rows = []
    for r in R:
        sid = r["source_id"].split(" ")[0]
        s = SRC[sid]
        rows.append({
            "company": r["company"], "reporting_year": r["reporting_year"], "financial_or_calendar_year": r["period_type"], "variable": r["variable"],
            "original_value": r["original_value"], "original_unit": r["original_unit"], "standardised_value": r["standardised_value"], "standardised_unit": r["standardised_unit"],
            "reporting_boundary": r["reporting_boundary"], "source_id": r["source_id"], "source_title": s[1], "publisher": s[2], "publication_date": s[3],
            "page_or_section": r["page_or_section"], "official_url": s[4],
            "archived_url": WB.format(ts=ARCHIVE_TS[sid], url=s[4]).replace("id_/", "/") if sid in ARCHIVE_TS else "",
            "extraction_date": r["extraction_date"], "quality": r["quality"], "status_vs_existing": r["status"], "notes": r["notes"]})
    df = pd.DataFrame(rows)
    df.to_csv(DATA / "historical_data_recovery.csv", index=False)
    return df


PRIO = {"C": 6, "V": 5, "D": 4, "E": 3, "G": 2}


def matrix(rec):
    cell = {}  # (company, year, group) -> set of codes
    notes = {}

    def put(c, y, g, code, note=None):
        if c in COMPANIES and y in YEARS and code:
            cell.setdefault((c, y, g), set()).add(code)
            if note:
                notes.setdefault((c, y), []).append(note)

    long = pd.read_csv(DATA / "company_data_long.csv")
    for r in long.itertuples():
        ind = r.indicator.split("|")[0]
        code = "E" if "bar chart" in r.data_type else "V"
        if ind == "total_energy_reported":
            put(r.company, r.year, "energy", code)
        elif ind == "scope1":
            put(r.company, r.year, "scope1", code)
        elif ind in ("scope1_natural_gas", "scope1_oil", "scope1_lpg", "scope1_oil_diesel") and r.company in ("Follmann Chemie", "Karl Bucher"):
            put(r.company, r.year, "scope1", "D" if code == "V" else "E")
        elif ind in ("scope2", "scope2_market", "scope2_location"):
            put(r.company, r.year, "scope2", code)
        elif ind == "production_volume":
            put(r.company, r.year, "production", code)
        elif ind == "tonnage_handled_total":
            put(r.company, r.year, "production", "V", "KAPP FY2024/25: tonnage handled (trading + production), not pure production")
    der = pd.read_csv(DATA / "derived_values.csv")
    for r in der[der.indicator == "production_volume_derived"].itertuples():
        put(r.company, r.year, "production", "D")
    for r in R:
        if r["mgroup"] in ("energy", "scope1", "scope2", "production") and r["mstat"]:
            put(r["company"], r["reporting_year"], r["mgroup"], r["mstat"])

    # documented cell notes (period types, conflicts, boundaries)
    N = {
        ("KAPP-Chemie", 2024): "Financial year 1 Mar 2024 - 28 Feb 2025 (entity-level)",
        ("KAPP-Chemie", 2020): "STOCKMEIER group energy FY2020/21 only - never allocated to KAPP",
        ("KAPP-Chemie", 2021): "STOCKMEIER group energy FY2021/22 only - never allocated to KAPP",
        ("KAPP-Chemie", 2022): "STOCKMEIER group energy FY2022/23 only - never allocated to KAPP",
        ("Oemeta Chemische Werke", 2021): "Electricity (376 MWh) and heat (817 MWh) only; total energy and GHG not disclosed",
        ("Oemeta Chemische Werke", 2023): "Scope 1: DNK 2023 343.5 t vs VSME 2025 338 t",
        ("Oemeta Chemische Werke", 2024): "Scope 1 310 vs 348 t; Scope 2 42.1 vs 7 t (DNK 2024 vs VSME 2025)",
        ("Oemeta Chemische Werke", 2019): "GHG base year only (Scope 1/2); no energy",
        ("Pulcra Chemicals", 2022): "17,743 MWh verified (S49); the 17,311 MWh figure cited in the research brief was not located in any official document",
        ("Pulcra Chemicals", 2023): "No 2023 report located (official site, media library, Wayback, DNK)",
        ("Pulcra Chemicals", 2026): "Only BfEE waste-heat register entry (no annual energy)",
        ("Dr. Weigert", 2025): "Energy = Hamburg site; Scope 1/2 = consolidated group (boundary mismatch)",
        ("Dr. Weigert", 2024): "Only CCF totals (Germany 37,971 t; group 41,373 t) - no Scope split, no energy",
        ("Follmann Chemie", 2022): "CO2/t KPI restated 0.079 -> 0.072 (DNK 2023); production volume itself unaffected",
        ("Worlée-Chemie", 2015): "From 2013-2015 report; method differs from 2016+ GRI series (no company-car fuels; Scope 2 near zero due to hydro power)",
        ("Karl Bucher", 2021): "Energy/GHG read from bar chart (E); production 'rund 2,800 t'",
    }
    for k, v in N.items():
        notes.setdefault(k, []).insert(0, v)
    out = []
    for c in COMPANIES:
        for y in YEARS:
            row = {"company": c, "year": y}
            for g in ("energy", "scope1", "scope2", "production"):
                codes = cell.get((c, y, g), set())
                row[f"{g}_status"] = max(codes, key=PRIO.get) if codes else "N"
            row["period_type"] = "financial (Mar-Feb)" if c == "KAPP-Chemie" and y in (2020, 2021, 2022, 2024) else "calendar"
            row["notes"] = "; ".join(dict.fromkeys(notes.get((c, y), [])))
            out.append(row)
    m = pd.DataFrame(out)
    m.to_csv(DATA / "company_year_data_availability.csv", index=False)
    return m


def chart(m):
    """14_recovery_availability_status.png - status-coded availability after recovery (letters + colour, not colour alone)."""
    import numpy as np, matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    INK, MUTED = "#0b0b0b", "#52514e"
    plt.rcdefaults()   # independent of settings left by other scripts when run via run_all.py
    plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.axisbelow": True})
    ST = [("V", "Verified, directly reported", "#0072B2", "white"), ("D", "Derived from reported values", "#9DCBEA", INK),
          ("E", "Estimated from chart", "#F2C35A", INK), ("G", "Group level only (not allocated)", "#b9b7b0", INK),
          ("C", "Conflicting official values", "#C0392B", "white"), ("N", "Not disclosed / not located", "#f4f3f0", "#9a9893")]
    idx = {k: i for i, (k, *_ ) in enumerate(ST)}
    cmap = matplotlib.colors.ListedColormap([c for _, _, c, _ in ST])
    yrs = list(YEARS)
    SHORT = {"Oemeta Chemische Werke": "Oemeta", "Karl Bucher": "Karl Bucher", "KAPP-Chemie": "KAPP-Chemie", "Follmann Chemie": "Follmann",
             "Worlée-Chemie": "Worlée", "Dr. Weigert": "Dr. Weigert", "Pulcra Chemicals": "Pulcra"}
    fig, axs = plt.subplots(2, 2, figsize=(12, 5.4))
    for ax, (g, lab) in zip(axs.flat, [("energy", "Total energy"), ("scope1", "Scope 1"), ("scope2", "Scope 2"), ("production", "Production volume")]):
        Z = np.array([[idx[m[(m.company == c) & (m.year == y)][f"{g}_status"].iloc[0]] for y in yrs] for c in COMPANIES])
        ax.imshow(Z, cmap=cmap, vmin=-0.5, vmax=len(ST) - 0.5, aspect="auto")
        for i in range(Z.shape[0]):
            for j in range(Z.shape[1]):
                k, _, _, tc = ST[Z[i, j]]
                ax.text(j, i, k, ha="center", va="center", fontsize=6, color=tc, fontweight="bold" if k != "N" else "normal")
        ax.set_xticks(range(len(yrs))); ax.set_xticklabels([str(y)[2:] for y in yrs], fontsize=6.5, color=MUTED)
        ax.set_yticks(range(len(COMPANIES))); ax.set_yticklabels([SHORT[c] for c in COMPANIES], fontsize=7, color=INK)
        ax.set_xticks(np.arange(-0.5, len(yrs)), minor=True); ax.set_yticks(np.arange(-0.5, len(COMPANIES)), minor=True)
        ax.grid(which="minor", color="white", linewidth=2); ax.tick_params(which="both", length=0)
        for sp in ax.spines.values(): sp.set_visible(False)
        n = sum(1 for c in COMPANIES for y in yrs if y <= 2025 and m[(m.company == c) & (m.year == y)][f"{g}_status"].iloc[0] in "VDE")
        ax.set_title(f"{lab} ({n} of 77 usable, 2015-25)", loc="left", fontsize=8.5, fontweight="bold", color=INK)
    fig.legend(handles=[Patch(facecolor=c, edgecolor="#d0cfca", label=f"{k} = {t}") for k, t, c, _ in ST], loc="lower center", ncol=6, fontsize=6.8, frameon=False, bbox_to_anchor=(0.5, 0.045))
    fig.text(0.01, 0.005, "Source: company_year_data_availability.csv (existing dataset + Historical Data Recovery, 30.11.2026). KAPP = financial years (Mar-Feb). Weigert 2025: energy = Hamburg site, GHG = consolidated group. No values interpolated.",
             fontsize=6.3, color=MUTED, ha="left", va="bottom", wrap=True)
    k = compact(fig, "14_recovery_availability_status.png")
    fig.tight_layout(rect=(0, 0.1 * k, 1, 1))
    fig.savefig(CHARTS / "14_recovery_availability_status.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    rec = recovery_csv()
    m = matrix(rec)
    chart(m)
    print(f"historical_data_recovery.csv: {len(rec)} rows; quality {rec.quality.value_counts().to_dict()}; status {rec.status_vs_existing.value_counts().to_dict()}")
    for g in ("energy", "scope1", "scope2", "production"):
        print("\n", g); print(m.pivot(index="company", columns="year", values=f"{g}_status").loc[COMPANIES].to_string())
