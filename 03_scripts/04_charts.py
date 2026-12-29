"""
04_charts.py - academic charts (PNG, 200 dpi) for the report/dissertation.

Labelling convention in every chart title/legend:
  [Reported]  = value as published by the company / authority
  [Derived]   = researcher calculation from reported values
  [Scenario]  = illustrative assumption-based result (NOT company data)
Colour = company identity, fixed order (validated categorical palette, dataviz skill).
"""
import sys, pathlib, importlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import DATA, CHARTS, compact
pa = importlib.import_module("02_pinch_analysis")

from config import COMPANY_COLORS as COL
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"axes.axisbelow": True, "font.family": "Arial", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": 0.6, "axes.titleweight": "bold", "axes.titlesize": 10, "legend.frameon": False, "lines.linewidth": 2})
panel = pd.read_csv(DATA / "annual_panel.csv")
long = pd.read_csv(DATA / "company_data_long.csv")

def tint(c, a):
    """opaque tint of colour c, equivalent to alpha a on white (grid lines stay hidden behind the bar)"""
    r, g, b = matplotlib.colors.to_rgb(c); return (1 - a + a * r, 1 - a + a * g, 1 - a + a * b)

def periods(ax):
    for a, b, lab in [(2014.5, 2019.5, "Pre-COVID baseline"), (2019.5, 2022.5, "COVID / energy crisis"), (2022.5, 2025.5, "Recent period")]:
        ax.axvspan(a, b, color="#f2f1ee" if lab != "COVID / energy crisis" else "#e9e8e4", zorder=0, lw=0)
        ax.text((a + b) / 2, 1.0, lab, transform=ax.get_xaxis_transform(), ha="center", va="bottom", fontsize=7, color=MUTED)

def save(fig, name, note):
    k = compact(fig, name)
    fig.text(0.01, 0.005, note, fontsize=6.5, color=MUTED, ha="left", va="bottom", wrap=True)
    fig.tight_layout(rect=(0, 0.05 * k, 1, 1))
    fig.savefig(CHARTS / name, dpi=200); plt.close(fig)

# 1 annual energy -------------------------------------------------------------
# Recovered observations (historical_data_recovery.csv) are read separately and plotted with their own
# markers; the original records in annual_panel.csv are not modified.
rec = pd.read_csv(DATA / "historical_data_recovery.csv")
def rv(c, y, v):
    d = rec[(rec.company == c) & (rec.reporting_year == y) & (rec.variable == v)]
    return float(d.standardised_value.iloc[0]) if len(d) and pd.notna(d.standardised_value.iloc[0]) else np.nan
PUL, WEI = "Pulcra Chemicals", "Dr. Weigert"
PUL_Y = [2020, 2021, 2022, 2024, 2025]
CASES = ["Oemeta Chemische Werke", "Karl Bucher", "KAPP-Chemie", "Follmann Chemie", "Worlée-Chemie"]
LAB = {"Oemeta Chemische Werke": "Oemeta (core SME)", "Karl Bucher": "Karl Bucher (SME-scale)", "KAPP-Chemie": "KAPP-Chemie (SME-scale)",
       "Follmann Chemie": "Follmann (comparator)", "Worlée-Chemie": "Worlée (comparator)", PUL: "Pulcra (supporting)", WEI: "Dr. Weigert (supporting)"}

def gapped(ax, years, vals, **kw):
    """plot a series and break the line where a year is missing (no interpolation)"""
    ys = list(years); seg_x, seg_y, first = [ys[0]], [vals[0]], True
    for (y0, y1, v1) in zip(ys[:-1], ys[1:], vals[1:]):
        if y1 - y0 > 1:
            ax.plot(seg_x, seg_y, label=kw.pop("label", None) if first else None, **kw); first = False; seg_x, seg_y = [], []
        seg_x.append(y1); seg_y.append(v1)
    ax.plot(seg_x, seg_y, label=kw.pop("label", None) if first else None, **kw)

fig, axs = plt.subplots(1, 2, figsize=(10, 3.5), gridspec_kw={"width_ratios": [1.6, 1]})
ax = axs[0]; periods(ax)
for c in ["Follmann Chemie", "Worlée-Chemie", "Karl Bucher"]:
    d = panel[panel.company == c].sort_values("year")
    if c == "Follmann Chemie":
        a, b = d[d.year <= 2022], d[d.year >= 2022]
        ax.plot(a.year, a.total_energy_MWh / 1000, color=COL[c], marker="o", ms=4, label=f"{LAB[c]} [Reported]")
        ax.plot(b.year, b.total_energy_MWh / 1000, color=COL[c], ls="--", marker="o", ms=4, mfc="white", label="Follmann 2022-25 DNK spliced [Derived]")
    elif c == "Karl Bucher":
        ax.plot(d.year, d.total_energy_MWh / 1000, color=COL[c], ls=":", marker="D", ms=5, label=f"{LAB[c]} [read from chart]")
    else:
        ax.plot(d.year, d.total_energy_MWh / 1000, color=COL[c], marker="o", ms=4, label=f"{LAB[c]} [Reported]")
        ax.plot([2015], [rv(c, 2015, "total_energy") / 1000], color=COL[c], marker="o", ms=5, mfc="white", ls="none", label="Worlée 2015 (method break)")
gapped(ax, PUL_Y, [rv(PUL, y, "total_energy") / 1000 for y in PUL_Y], color=COL[PUL], marker="s", ms=4, label=f"{LAB[PUL]} [Reported]")
ax.set_ylabel("Final energy (GWh/a)"); ax.set_xlim(2014.5, 2025.5); ax.set_ylim(0)
ax.set_title("Comparators and larger sites (GWh/a)", loc="left", pad=14); ax.legend(fontsize=6.5, loc="lower left", ncol=2)
ax = axs[1]
for c in ["KAPP-Chemie", "Oemeta Chemische Werke"]:
    d = panel[panel.company == c].sort_values("year")
    ax.plot(d.year, d.total_energy_MWh, color=COL[c], marker="o", ms=5, label=f"{LAB[c]} [Reported]")
    for _, r in d.iterrows(): ax.annotate(f"{r.total_energy_MWh:,.0f}", (r.year, r.total_energy_MWh), xytext=(0, 5), textcoords="offset points", ha="center", fontsize=6.5)
w = panel[panel.company == WEI].sort_values("year")
ax.plot(w.year, w.total_energy_MWh, color=COL[WEI], marker="o", ms=5, label=f"{LAB[WEI]} [Reported]")
ax.plot([2025], [rv(WEI, 2025, "total_energy")], color=COL[WEI], marker="o", ms=5, mfc="white", ls="none", label="Dr. Weigert 2025 (site, VSME)")
ax.set_ylabel("Final energy (MWh/a)"); ax.set_xlim(2021.5, 2025.5); ax.set_ylim(0, 8000); ax.set_xticks([2022, 2023, 2024, 2025])
ax.set_title("Smaller cases (MWh/a)", loc="left", pad=14); ax.legend(fontsize=6.5, loc="upper right")
save(fig, "01_annual_energy_by_company.png", "Open markers: different method or boundary, not joined to the series. Gaps: year not published (no interpolation). Boundaries: Oemeta excl. vehicles (VSME); KAPP entity FY Mar-Feb; Karl Bucher chart readings; Follmann Minden; Worlée 3 German sites; Pulcra Geretsried; Dr. Weigert 2022-23 company incl. diesel, 2025 Hamburg site.")

# 2 electricity vs fuel ----------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 3.3))
rows = []
for c, y in [("Oemeta Chemische Werke", 2025), ("KAPP-Chemie", 2024), ("Karl Bucher", 2021), ("Follmann Chemie", 2025), ("Worlée-Chemie", 2023)]:
    r = panel[(panel.company == c) & (panel.year == y)].iloc[0]
    rows.append((c, y, r.electricity_MWh, r.fuel_total_MWh, r.natural_gas_MWh, r.total_energy_MWh))
rows.append((PUL, 2022, rv(PUL, 2022, "electricity"), rv(PUL, 2022, "natural_gas") + rv(PUL, 2022, "diesel"), rv(PUL, 2022, "natural_gas"), rv(PUL, 2022, "total_energy")))
rows.append((WEI, 2025, rv(WEI, 2025, "electricity"), rv(WEI, 2025, "fuels"), np.nan, rv(WEI, 2025, "total_energy")))
for i, (c, y, el, fu, ga, tot) in enumerate(rows):
    e, f = el / tot, fu / tot
    g = ga / tot if pd.notna(ga) else np.nan
    ax.barh(i, f, color=COL[c], height=0.6); ax.barh(i, e, left=f + 0.004, color=tint(COL[c], 0.45), height=0.6)
    ax.text(0.01, i, f"fuels {f:.0%}" + (f" (gas {g:.0%})" if pd.notna(g) else " (gas n/a)"), va="center", color="white", fontsize=6.5, fontweight="bold")
    ax.text(min(f + e, 1) + 0.01, i, f"el. {e:.0%}", va="center", color=INK, fontsize=6.5)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([f"{LAB[c]} ({y})" for c, y, *_ in rows], fontsize=6.5); ax.set_xlim(0, 1.1); ax.invert_yaxis()
ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.grid(axis="y", visible=False)
ax.set_title("Fuel vs. electricity share of final energy, latest year with a split [Reported]", loc="left", fontsize=9)
save(fig, "02_electricity_vs_fuel.png", "Oemeta: VSME total (vehicles excluded); KAPP fuels incl. wood pellets and vehicles; Karl Bucher read from chart; Follmann CHP self-generation excluded (gas input counted); Worlée fuels incl. oil, LPG, car fuels, solvent residues; Pulcra 2022 = last year with a carrier split (2024-25 gas in m3 only); Dr. Weigert 2025 Hamburg site, composition of fuels not stated.")

# 3 natural gas -------------------------------------------------------------------
fig, axs = plt.subplots(1, 2, figsize=(10, 3.3), gridspec_kw={"width_ratios": [1.6, 1]})
ax = axs[0]; periods(ax)
f = long[(long.company == "Follmann Chemie") & (long.indicator == "natural_gas") & ~long.data_type.str.contains("superseded")].sort_values("year")
ax.plot(f.year, f.value_std / 1000, color=COL["Follmann Chemie"], marker="o", ms=4, label="Follmann, reports [Reported]")
d = long[(long.company == "Follmann Chemie") & (long.indicator == "natural_gas|DNK")].sort_values("year")
ax.plot(d.year, d.value_std / 1000, color=COL["Follmann Chemie"], ls="--", lw=1.5, label="Follmann, DNK (Hs) [Reported]")
ax.plot([2015], [rv("Worlée-Chemie", 2015, "natural_gas") / 1000], color=COL["Worlée-Chemie"], marker="o", ms=5, ls="none", label="Worlée 2015 (only year with gas split)")
ax.plot([2020, 2021, 2022], [rv(PUL, y, "natural_gas") / 1000 for y in (2020, 2021, 2022)], color=COL[PUL], marker="s", ms=4, label="Pulcra [Reported]")
d = panel[panel.company == "Karl Bucher"]
ax.plot(d.year, d.natural_gas_MWh / 1000, color=COL["Karl Bucher"], ls=":", marker="D", ms=5, label="Karl Bucher [read from chart]")
ax.set_ylabel("Natural gas (GWh/a)"); ax.set_ylim(0); ax.set_xlim(2014.5, 2025.5); ax.legend(fontsize=6.5, loc="lower left", ncol=2)
ax.set_title("Natural gas, larger sites", loc="left", pad=14)
ax = axs[1]
for c in ["KAPP-Chemie", "Oemeta Chemische Werke"]:
    d = panel[panel.company == c].sort_values("year")
    ax.plot(d.year, d.natural_gas_MWh, color=COL[c], marker="o", ms=5, label=LAB[c])
    for _, r in d.iterrows(): ax.annotate(f"{r.natural_gas_MWh:,.0f}", (r.year, r.natural_gas_MWh), xytext=(0, 5), textcoords="offset points", ha="center", fontsize=6.5)
ax.annotate("heat pumps\nfrom 2025", (2025, 678), xytext=(-55, -34), textcoords="offset points", fontsize=6.5, arrowprops=dict(arrowstyle="->", color=MUTED))
ax.set_ylim(0, 1600); ax.set_xlim(2022.5, 2025.5); ax.set_xticks([2023, 2024, 2025]); ax.set_ylabel("MWh/a"); ax.legend(fontsize=6.5, loc="upper left")
ax.set_title("Natural gas, SME cases [Reported]", loc="left", pad=14)
save(fig, "03_natural_gas_trends.png", "Worlée reports natural gas separately only in its 2013-2015 report. Pulcra 2024-25 gas reported in m3 only (no calorific value) and not converted. Follmann DNK gas on gross calorific value. Oemeta 2025 gas fell 11% after heat pumps were installed.")

# 4 intensity -----------------------------------------------------------------------
fig, axs = plt.subplots(1, 2, figsize=(9, 3.2))
d = long[(long.company == "Worlée-Chemie") & (long.indicator == "energy_intensity_reported")].sort_values("year")
axs[0].plot(d.year, d.value, color=COL["Worlée-Chemie"], marker="o", ms=4, label="Worlée [Reported]")
axs[0].plot([2015], [rv("Worlée-Chemie", 2015, "electricity_intensity") + rv("Worlée-Chemie", 2015, "heat_intensity")], color=COL["Worlée-Chemie"], marker="o", ms=5, mfc="white", ls="none", label="Worlée 2015, electricity + heat KPI [Derived]")
axs[0].plot([2020, 2021, 2022], [rv(PUL, y, "total_energy") / rv(PUL, y, "production_volume") for y in (2020, 2021, 2022)], color=COL[PUL], marker="s", ms=4, label="Pulcra, energy / production [Derived]")
axs[0].set_ylim(0); axs[0].legend(fontsize=6.5, loc="lower left")
axs[0].set_title("Energy intensity", loc="left"); axs[0].set_ylabel("MWh per t product")
d = long[(long.company == "Follmann Chemie") & (long.indicator == "co2_per_t_product_reported")].sort_values("year")
axs[1].plot(d[d.year <= 2017].year, d[d.year <= 2017].value, color=COL["Follmann Chemie"], marker="o", ms=4, mfc="white", label="old KPI basis (to 2017)")
axs[1].plot(d[d.year >= 2018].year, d[d.year >= 2018].value, color=COL["Follmann Chemie"], marker="o", ms=4, label="new basis (2018+)")
axs[1].set_ylim(0); axs[1].legend(fontsize=6.5); axs[1].set_title("Follmann: CO2 intensity [Reported]", loc="left"); axs[1].set_ylabel("t CO2 per t product")
save(fig, "04_energy_intensity.png", "kWh/kg = MWh/t. Worlée 2015 uses the KPIs of the 2013-2015 report (different method). Pulcra production reported for 2020-2022 only. Follmann 2022 KPI later restated from 0.079 to 0.072. Oemeta and KAPP publish no comparable intensity.")

# 5 emissions ------------------------------------------------------------------------
E_CASES = CASES + [PUL]
fig, axs = plt.subplots(2, 3, figsize=(11, 5.0))
for ax, c in zip(axs.flat, E_CASES):
    d = panel[panel.company == c].sort_values("year")[["year", "scope1_t", "scope2_t"]]
    if c == "Oemeta Chemische Werke":
        d = pd.DataFrame({"year": [2019, 2023, 2024, 2025], "scope1_t": [408, 338, 348, 295], "scope2_t": [115, 33, 7, 10]})
    if c == "Worlée-Chemie":
        d = pd.concat([pd.DataFrame({"year": [2015], "scope1_t": [rv(c, 2015, "scope1")], "scope2_t": [rv(c, 2015, "scope2")]}), d])
    if c == PUL:
        d = pd.DataFrame({"year": PUL_Y, "scope1_t": [rv(c, y, "scope1") for y in PUL_Y],
                          "scope2_t": [rv(c, y, "scope2") if y < 2024 else rv(c, y, "scope2_location") for y in PUL_Y]})
    s = 1000 if d.scope1_t.max() > 2000 else 1
    unit = "kt CO2e" if s == 1000 else "t CO2e"
    xs = list(range(len(d))) if c == "Oemeta Chemische Werke" else d.year
    ax.bar(xs, d.scope1_t / s, color=COL[c], width=0.6, label="Scope 1")
    ax.bar(xs, d.scope2_t / s, bottom=d.scope1_t / s, color=tint(COL[c], 0.4), width=0.6, label="Scope 2 (as reported)")
    if c == "Oemeta Chemische Werke": ax.set_xticks(xs); ax.set_xticklabels(d.year, fontsize=7)
    if c in (PUL, "Karl Bucher"): ax.set_xticks(list(d.year))
    if c == PUL: ax.text(2023, 0.15, "2023 not\npublished", fontsize=6, ha="center", color=MUTED)
    ax.set_title(LAB[c], loc="left", fontsize=8.5); ax.set_ylabel(unit, fontsize=7.5); ax.tick_params(labelsize=7)
    if c == "Karl Bucher": ax.text(0.02, 0.95, "read from chart", transform=ax.transAxes, fontsize=6.5, color=MUTED, va="top")
    if c == "Follmann Chemie": ax.set_xticks([2016, 2019, 2022, 2025])
    if c == "Worlée-Chemie":
        ax.set_xticks([2015, 2017, 2019, 2021, 2023])
        ax.bar([2015], [d.scope1_t.iloc[0] / s], color="none", edgecolor="white", hatch="///", width=0.6, lw=0)
        ax.text(2015, d.scope1_t.iloc[0] / s + 0.25, "other\nmethod", fontsize=6, ha="center", color=MUTED)
    if c == "KAPP-Chemie": ax.set_xticks([2024]); ax.set_xticklabels(["FY 2024/25"]); ax.set_xlim(2023, 2025)
axs.flat[0].legend(fontsize=6.5, loc="upper right")
fig.suptitle("Scope 1 and Scope 2 emissions by case [Reported]", x=0.01, ha="left", fontweight="bold", fontsize=10)
save(fig, "05_carbon_emissions.png", "Scope 2 as reported (basis partly not stated). Oemeta Scope 1 incl. vehicles; Follmann 2023-25 excl. vehicles; Karl Bucher read from chart; KAPP FY 2024/25 location-based; Worlée 2015 from the 2013-2015 report (not spliced); Pulcra Scope 2 factor changed in 2022 and is location-based for 2024-25; Pulcra 2023 not published.")

# 6 renewable share ---------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.5, 3.0))
for c in CASES:
    d = panel[(panel.company == c) & panel.renewable_electricity_MWh.notna()].sort_values("year")
    ax.plot(d.year, d.renewable_electricity_MWh / d.electricity_MWh, color=COL[c], marker="o", ms=5, label=LAB[c])
ax.plot([2020, 2021, 2022], [rv(PUL, y, "electricity_co2_neutral") / rv(PUL, y, "electricity") for y in (2020, 2021, 2022)], color=COL[PUL], marker="s", ms=5, label="Pulcra ('CO2-neutral' share)")
ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.set_ylim(-0.05, 1.1); ax.legend(fontsize=6.5, loc="center left", ncol=2)
ax.set_title("Renewable share of purchased electricity [Reported, as claimed]", loc="left", fontsize=9)
save(fig, "06_renewable_electricity_share.png", "Oemeta: renewable source 232-245 MWh of 334-351 MWh total use; remainder incl. own CHP and PV. Worlée 'predominantly' green from 2017 (plotted as 100%, upper bound). Karl Bucher 100% from autumn 2020. Pulcra reports electricity described as CO2-neutral.")

# 7 waste heat register -----------------------------------------------------------------
import re
raw = pd.read_excel(pathlib.Path(DATA).parents[0] / "01_sources/raw_downloads/pfa/pfa_datentabelle.xlsx", sheet_name="Abwärmepotentiale", header=None)
hdr = [str(h).replace("\n", " ").strip() for h in raw.iloc[1]]; pf = raw.iloc[2:].copy(); pf.columns = hdr
for k in ["Wärmemenge pro Jahr (in kWh/a)", "Maximale thermische Leistung (in kW)", "Durchschnittliches Temperaturniveau (in °C)"]:
    pf[k] = pd.to_numeric(pf[k], errors="coerce")
chem = pf[pf.Firmenname.astype(str).str.contains("chemi", case=False)]
chem.to_csv(DATA / "pfa_chemical_name_entries.csv", index=False)
fig, ax = plt.subplots(figsize=(8, 3.8))
ax.scatter(chem["Durchschnittliches Temperaturniveau (in °C)"], chem["Wärmemenge pro Jahr (in kWh/a)"] / 1e6, s=14, color="#b9b8b3", label=f"All PfA entries with 'Chemie/chemi' in name (n={len(chem)})", zorder=2)
for c, pat in [("Worlée-Chemie", r"^Worlée-Chemie"), ("Pulcra Chemicals", r"^Pulcra Chemicals"), ("Karl Bucher", r"Karl Bucher")]:
    d = pf[pf.Firmenname.astype(str).str.strip().str.contains(pat, regex=True)]
    ax.scatter(d["Durchschnittliches Temperaturniveau (in °C)"], d["Wärmemenge pro Jahr (in kWh/a)"] / 1e6, s=80,
               color=COL[c], edgecolor="white", linewidth=1.5, label=f"{c} [Reported]", zorder=3)
    offs = {"6D30": (12, -4), "6T30": (-120, 12), "6L10CN04": (-70, -16), "Warmwasser von 5 Abgängen": (10, 10), "Heizung 11": (-70, -26)}
    names = {"Warmwasser von 5 Abgängen": "Pulcra hot water", "Heizung 11": "Bucher boiler exhaust"}
    for _, r in d.iterrows():
        nm = str(r['Name des Abwärmepotentials'])
        ax.annotate(f"{names.get(nm, nm[:22])}: {r['Durchschnittliches Temperaturniveau (in °C)']:.0f} °C, {r['Maximale thermische Leistung (in kW)']:.0f} kW", (r["Durchschnittliches Temperaturniveau (in °C)"], r["Wärmemenge pro Jahr (in kWh/a)"] / 1e6),
                    xytext=offs.get(nm, (6, 4)), textcoords="offset points", fontsize=6.5, color=INK,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
ax.set_yscale("log"); ax.set_xlabel("Average temperature level (°C)"); ax.set_ylabel("Waste heat (GWh/a, log scale)")
ax.set_title("Reported waste-heat potentials: case companies vs. chemical firms on the waste-heat platform", loc="left", fontsize=9); ax.legend(fontsize=6.5, loc="upper right")
save(fig, "07_waste_heat_register.png", "Source: BfEE Plattform für Abwärme, data table v1.3 (status 01.10.2026, CC BY 4.0). Labels give average temperature and max. thermal capacity. Oemeta, Follmann, KAPP and Dr. Weigert have no entry. Pulcra entry is internally inconsistent (150 kW x 1,560 h = 0.23 GWh, not 1.2 GWh).")

# 8 composite curves + GCC (Scenario) -------------------------------------------------------
s = pa.stream_df(); dT = 10
qh, qc, ph, pc, casc, bounds = pa.problem_table(s, dT)
Th, Hh = pa.composite(s, "hot"); Tc, Hc = pa.composite(s, "cold")
fig, axs = plt.subplots(1, 2, figsize=(10, 3.7))
ax = axs[0]
ax.plot(Hh, Th, color="#D55E00", label="Hot composite curve"); ax.plot(Hc + qc, Tc, color="#0072B2", label="Cold composite curve")
ax.axhline(ph, color=MUTED, lw=0.8, ls=":"); ax.text(30, ph + 3, f"Pinch {ph:.0f}/{pc:.0f} °C", fontsize=7, color=INK)
ax.annotate("", xy=(0, 20), xytext=(qc, 20), arrowprops=dict(arrowstyle="<->", color=MUTED)); ax.text(qc / 2, 24, f"Qc,min {qc:.0f} kW", ha="center", fontsize=7)
ax.annotate("", xy=(Hh[-1], 245), xytext=(Hc[-1] + qc, 245), arrowprops=dict(arrowstyle="<->", color=MUTED)); ax.text((Hh[-1] + Hc[-1] + qc) / 2 - 40, 250, f"Qh,min {qh:.0f} kW", ha="center", fontsize=7)
ax.set_xlabel("Enthalpy flow H (kW)"); ax.set_ylabel("Temperature (°C)"); ax.legend(fontsize=7, loc="lower right")
ax.set_title(f"Composite curves, ΔTmin = {dT} K [Scenario]", loc="left")
ax = axs[1]
gcc_T = [bounds[0]] + list(casc.T_low_shift); gcc_H = [qh] + list(casc.feasible_cascade_kW)
ax.plot(gcc_H, gcc_T, color="#5E4FA2"); ax.fill_betweenx(gcc_T, 0, gcc_H, color="#5E4FA2", alpha=0.08)
ax.set_xlabel("Net heat flow (kW)"); ax.set_ylabel("Shifted temperature (°C)"); ax.set_title("Grand composite curve [Scenario]", loc="left")
save(fig, "08_composite_curves_ILLUSTRATIVE.png", "ILLUSTRATIVE batch resin/adhesive plant (13 assumed streams, time-average model). NOT company data; no case company publishes stream data. Targets from the Problem Table Algorithm.")

# 9 savings scenarios on actual baselines -------------------------------------------------------
cc = pd.read_csv(DATA / "caseC_company_screening.csv")
fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
comps = list(cc.company.unique()); x = np.arange(len(comps)); w = 0.25
for j, pct in enumerate([0.05, 0.10, 0.15]):
    d = cc[np.isclose(cc.saving_share, pct)]
    axs[0].bar(x + (j - 1) * w, d.CO2_reduction_t, w * 0.92, color=[tint(COL[c], [0.45, 0.7, 1.0][j]) for c in d.company])
    axs[1].bar(x + (j - 1) * w, d.cost_saving_EUR / 1000, w * 0.92, color=[tint(COL[c], [0.45, 0.7, 1.0][j]) for c in d.company])
for ax, t, yl in [(axs[0], "CO2 reduction", "t CO2/a"), (axs[1], "Energy cost saving", "kEUR/a")]:
    ax.set_xticks(x); ax.set_xticklabels([LAB[c].replace(" (", "\n(") for c in comps], fontsize=7); ax.set_title(f"{t}: 5 / 10 / 15 % fuel-heat saving [Scenario]", loc="left", fontsize=9); ax.set_ylabel(yl)
save(fig, "09_energy_savings_scenarios.png", "Hypothetical saving shares on ACTUAL baselines (Oemeta gas 2025; Bucher gas 2021, chart reading; KAPP gas FY24/25; Follmann gas 2025; Worlée fuels 2023). 0.201 t/MWh(Hi); Destatis band prices 85.0 EUR/MWh (1-10 TJ) or 71.1 EUR/MWh (10-100 TJ). Light=5%, mid=10%, dark=15%.")

# 10 payback comparison --------------------------------------------------------------------------
A = pd.read_csv(DATA / "caseA_economics.csv").set_index("metric").value
B = pd.read_csv(DATA / "caseB_worlee_wasteheat_economics.csv")
Eb = pd.read_csv(DATA / "caseE_bucher.csv")
items = [("Case A illustrative plant\n(pinch target, 80% realised)", A["simple_payback_years"], "#5E4FA2")] + \
        [(f"Worlée {r.source}\n({r.reported_avg_T_C:.0f} °C, {r.reported_max_kW:.0f} kW)" + ("" if r.available_today in (True, "True") else "\nnot counted: " + ("plant to be replaced" if r.source == "6T30" else "already used on site")),
          r.simple_payback_years, COL["Worlée-Chemie"] if r.available_today in (True, "True") else "#B5B5B5") for _, r in B[~B.source.str.startswith(("TOTAL", "AVAILABLE"))].iterrows()] + \
        [("Karl Bucher boiler exhaust\n(168 °C, 930 kW, approx. 410 h)", Eb.simple_payback_years.iloc[0], COL["Karl Bucher"])]
fig, ax = plt.subplots(figsize=(7.5, 3.4))
CAP = 12
for i, (lab, v, c) in enumerate(items):
    ax.barh(i, min(v, CAP), color=c, height=0.55, hatch="//" if v > CAP else None, edgecolor="white")
    ax.text(min(v, CAP) + 0.15, i, f"{v:.1f} a" if v <= CAP else f"{v:.0f} a (axis capped)", va="center", fontsize=8)
ax.set_yticks(range(len(items))); ax.set_yticklabels([i[0] for i in items], fontsize=7); ax.invert_yaxis(); ax.set_xlabel("Simple payback (years)"); ax.set_xlim(0, CAP + 3)
ax.axvline(3, color=MUTED, ls=":", lw=1); ax.text(3.1, 0, "3-year threshold (illustrative)", fontsize=7, color=MUTED, va="center")
ax.set_title("Simple payback of heat-recovery options [Scenario]", loc="left"); ax.grid(axis="y", visible=False)
save(fig, "10_payback_comparison.png", "Heat quantities/temperatures for Worlée and Karl Bucher are reported (PfA); usable share 80%, CAPEX 600 EUR/kW plus 30% engineering and contingency, boiler efficiency 0.90, gas 71.1 EUR/MWh (Case A: 63.3 EUR/MWh) are scenario assumptions. Grey: register notes exclude the source today. No heat sink is documented.")

# 13 Oemeta heat-pump ex-post -------------------------------------------------------------------------
D = pd.read_csv(DATA / "caseD_oemeta_heatpump_expost.csv", index_col=0)["value"]
fig, axs = plt.subplots(1, 2, figsize=(9, 3.2))
ax = axs[0]
vals = [float(D["delta_gas_MWh"]), float(D["delta_elec_MWh"])]
ax.bar(["Natural gas", "Electricity"], vals, color=[COL["Oemeta Chemische Werke"], "#0072B2"], width=0.5)
for i, v in enumerate(vals): ax.text(i, v / 2, f"{v:+.0f} MWh", ha="center", va="center", fontsize=8, color="white", fontweight="bold")
ax.axhline(0, color=INK, lw=0.8); ax.set_ylabel("Change 2024 -> 2025 (MWh)"); ax.set_title("Oemeta energy change, 2024 to 2025 [Reported]", loc="left", fontsize=9)
ax = axs[1]
labs = ["Gas CO2", "Electricity CO2\n(location)", "Net\n(location)", "Net\n(market)", "Reported\nScope 1 change"]
v2 = [float(D["delta_CO2_gas_t"]), float(D["delta_CO2_elec_location_t"]), float(D["net_delta_CO2_location_t"]), float(D["net_delta_CO2_market_t"]), float(D["reported_delta_scope1_t"])]
ax.bar(labs, v2, color=["#009E73", "#0072B2", INK, "#8C8C8C", "#CC79A7"], width=0.55)
for i, v in enumerate(v2): ax.text(i, v / 2, f"{v:+.0f} t", ha="center", va="center", fontsize=8, color="white", fontweight="bold")
ax.axhline(0, color=INK, lw=0.8); ax.set_ylabel("t CO2e"); ax.tick_params(axis="x", labelsize=7); ax.set_title("CO2 change [Derived]", loc="left", fontsize=9)
save(fig, "13_oemeta_heatpump_expost.png", "Year-on-year change 2024->2025 from Oemeta's VSME report 2025; not weather- or production-corrected; heat-pump size, COP and CAPEX unpublished. Reported Scope 1 change (-53 t) incl. vehicles, VSME values; the DNK declaration states 310 t for 2024 (change -15 t).")

# 11 sensitivity tornado + supertargeting ---------------------------------------------------------
sens = pd.read_csv(DATA / "sensitivity_caseA.csv"); st = pd.read_csv(DATA / "supertargeting_caseA.csv")
base_pb = A["simple_payback_years"]
tor = []
for p, d in sens.groupby("parameter", sort=False):
    if "emission" in p or "effectiveness" in p: continue
    tor.append((p, d.simple_payback_years.min(), d.simple_payback_years.max(), d.value.iloc[d.simple_payback_years.argmin()], d.value.iloc[d.simple_payback_years.argmax()]))
tor.sort(key=lambda t: t[2] - t[1])
fig, axs = plt.subplots(1, 2, figsize=(10, 3.5))
ax = axs[0]
for i, (p, lo, hi, vlo, vhi) in enumerate(tor):
    ax.barh(i, hi - lo, left=lo, color="#0072B2", height=0.5)
    ax.text(lo + 0.02, i, f"{vlo:g}", ha="left", va="center", fontsize=6.5, color="white", fontweight="bold"); ax.text(hi + 0.03, i, f"{vhi:g}", ha="left", va="center", fontsize=6.5, color=MUTED)
ax.set_xlim(0.6, max(t[2] for t in tor) + 0.25); ax.axvline(base_pb, color=INK, lw=1); ax.set_yticks(range(len(tor))); ax.set_yticklabels([t[0] for t in tor], fontsize=7)
ax.set_xlabel("Simple payback (years)"); ax.set_title("Case A sensitivity (one-at-a-time) [Scenario]", loc="left"); ax.grid(axis="y", visible=False)
ax = axs[1]
ax.plot(st.dTmin_K, st.annualised_CAPEX_EUR / 1000, color="#5E4FA2", label="Annualised capital (CRF 8%, 15 a)")
ax.plot(st.dTmin_K, st.residual_hot_utility_cost_EUR / 1000, color="#D55E00", label="Residual hot-utility cost")
ax.plot(st.dTmin_K, st.total_annualised_cost_EUR / 1000, color=INK, label="Total (incl. O&M)")
m = st.loc[st.total_annualised_cost_EUR.idxmin()]; ax.scatter([m.dTmin_K], [m.total_annualised_cost_EUR / 1000], s=40, color=INK, zorder=3)
ax.annotate(f"optimum ≈ {m.dTmin_K:.0f} K", (m.dTmin_K, m.total_annualised_cost_EUR / 1000), xytext=(8, 8), textcoords="offset points", fontsize=7)
ax.set_xlabel("ΔTmin (K)"); ax.set_ylabel("kEUR/a"); ax.set_title("Supertargeting: cost vs ΔTmin [Scenario]", loc="left"); ax.legend(fontsize=7); ax.set_ylim(0)
save(fig, "11_sensitivity_and_supertargeting.png", "Ranges: gas price 40-100 EUR/MWh; HX cost 1,875-7,500 EUR/m2; fixed CAPEX 125-500 EUR/kW; effectiveness 0.5-1.0; 4,000-8,000 h/a; ΔTmin 5-30 K; boiler efficiency 0.80-0.95. Recovery effectiveness (0.5-1.0) omitted from the tornado: payback is invariant because CAPEX and savings both scale with recovered heat.")

# 12 data availability heat map ------------------------------------------------------------------------
mm = pd.read_csv(DATA / "missing_data_matrix.csv").fillna("")
yrs = [str(y) for y in range(2015, 2027)]
rowsl = [f"{r.company} - {r.indicator_group}" for _, r in mm.iterrows()]
Z = np.array([[1 if r[y] == "X" else 0 for y in yrs] for _, r in mm.iterrows()])
fig, ax = plt.subplots(figsize=(8, 11))
ax.imshow(Z, cmap=matplotlib.colors.ListedColormap(["#f2f1ee", "#0072B2"]), aspect="auto")
ax.set_xticks(range(len(yrs))); ax.set_xticklabels(yrs, fontsize=7); ax.set_yticks(range(len(rowsl))); ax.set_yticklabels(rowsl, fontsize=6.5); ax.grid(False)
for i in range(0, len(rowsl), 10): ax.axhline(i - 0.5, color="white", lw=3)
ax.set_title("Public data availability by company, indicator and year (blue = published)", loc="left")
save(fig, "12_data_availability_matrix.png", "Built from company_data_long.csv (superseded values excluded). 2026 entries = EnEfG waste-heat register status 01.10.2026 / web pages accessed 30.11.2026.")
print("charts written:", sorted(p.name for p in CHARTS.glob("*.png")))
