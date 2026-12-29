"""
10_balanced_panel.py - Option A balanced core panel (decided 30.11.2026): Oemeta (verified SME) + Follmann (comparator), 2023-2025.

Why 2023-2025 and not 2022-2025: Oemeta 2022 energy exists only on the DNK basis (incl. vehicle fuels, heat instead of
gas input); the VSME series (2023-2025) is a different boundary and is NOT spliced. Oemeta GHG 2022 is not published.
For 2023-2024 the VSME values are used (one method for all three years); the differing DNK values stay in
historical_data_recovery.csv and Data_Conflicts_and_Reconciliation.md (C2).

Common boundary for energy: stationary final energy EXCLUDING vehicle fuels
  Oemeta  : VSME total (electricity + natural gas + heating oil), S33 p.10
  Follmann: DNK total minus vehicle fuels (Minden), S11
Scope 1 : company total as reported, INCLUDING vehicles for both (Follmann 2025 also incl. 162 t refrigerant leaks, first reported 2025).
Scope 2 : Follmann market- and location-based (S11); Oemeta basis not stated (S33 p.11) -> not compared numerically.
No value is interpolated, estimated or allocated.
Outputs: 02_data/balanced_panel_optionA.csv, 04_outputs/charts/15_balanced_panel_optionA.png
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from config import DATA, CHARTS, compact

YEARS = [2023, 2024, 2025]
long = pd.read_csv(DATA / "company_data_long.csv")
long = long[~long.data_type.str.contains("superseded")]


def get(company, ind, year):
    d = long[(long.company == company) & (long.indicator == ind) & (long.year == year)]
    if d.empty:
        return None, "", ""
    d = d.assign(sn=d.source_id.str[1:].astype(int)).sort_values("sn")  # latest source wins
    r = d.iloc[-1]
    return float(r.value), r.source_id, r.page


rows = []
def add(company, year, var, value, unit, basis, src, page, status):
    rows.append(dict(company=company, year=year, variable=var, value=value, unit=unit, basis=basis, source_id=src, page=page, status=status))

OE, FO = "Oemeta Chemische Werke", "Follmann Chemie"
for y in YEARS:
    # ---- Oemeta (VSME, S33)
    for var, ind, basis in [("stationary_energy_excl_vehicles", "total_energy_reported|VSME", "VSME total = electricity + gas + oil (vehicles excluded)"),
                            ("natural_gas", "natural_gas|VSME", "VSME"), ("electricity", "electricity|VSME", "VSME; incl. own PV/CHP generation"),
                            ("heating_oil", "heating_oil_diesel|VSME", "VSME"), ("vehicle_fuels", "vehicle_fuels|VSME", "VSME (outside energy boundary)")]:
        v, s, p = get(OE, ind, y); add(OE, y, var, v, "MWh", basis, s, p, "V")
    v, s, p = get(OE, "scope1", y); add(OE, y, "scope1_incl_vehicles", v, "t CO2e", "VSME, incl. vehicles", s, p, "V")
    v, s, p = get(OE, "scope2", y); add(OE, y, "scope2_reported", v, "t CO2e", "VSME; market/location basis NOT stated", s, p, "V")
    # ---- Follmann (DNK, Minden)
    tot, s, p = get(FO, "total_energy_reported|DNK", y); veh, s2, _ = get(FO, "vehicle_fuels|DNK", y)
    add(FO, y, "stationary_energy_excl_vehicles", tot - veh, "MWh", "DNK total minus vehicle fuels", s, p, "D")
    for var, ind in [("natural_gas", "natural_gas|DNK"), ("electricity", "electricity_purchased|DNK"), ("heating_oil", "heating_oil_diesel|DNK"),
                     ("lpg", "lpg|DNK"), ("vehicle_fuels", "vehicle_fuels|DNK")]:
        v, s, p = get(FO, ind, y)
        add(FO, y, var, v, "MWh", "DNK" + ("; purchased electricity (CHP self-generation fuelled by gas)" if var == "electricity" else ""), s, p, "V")
    v, s, p = get(FO, "scope1|DNK", y); add(FO, y, "scope1_incl_vehicles", v, "t CO2e", "DNK, incl. vehicles" + (" and 162 t refrigerant leaks (first reported 2025)" if y == 2025 else ""), s, p, "V")
    v, s, p = get(FO, "scope1_vehicles|DNK", y); add(FO, y, "scope1_vehicles", v, "t CO2e", "DNK", s, p, "V")
    v, s, p = get(FO, "scope2_market|DNK", y); add(FO, y, "scope2_market", v, "t CO2e", "DNK market-based", s, p, "V")
    v, s, p = get(FO, "scope2_location|DNK", y); add(FO, y, "scope2_location", v, "t CO2e", "DNK location-based", s, p, "V")

P = pd.DataFrame(rows)
assert P.value.notna().all(), P[P.value.isna()]

# derived indicators (D) - same formula for both companies
def val(c, y, v): return P[(P.company == c) & (P.year == y) & (P.variable == v)].value.iloc[0]
for c in (OE, FO):
    base_e, base_s = val(c, 2023, "stationary_energy_excl_vehicles"), val(c, 2023, "scope1_incl_vehicles")
    for y in YEARS:
        e, g, s1 = val(c, y, "stationary_energy_excl_vehicles"), val(c, y, "natural_gas"), val(c, y, "scope1_incl_vehicles")
        fuels = g + val(c, y, "heating_oil") + (val(c, y, "lpg") if c == FO else 0) + val(c, y, "vehicle_fuels")
        add(c, y, "gas_share_of_stationary_energy", round(g / e * 100, 1), "%", "natural gas / stationary energy", "derived", "", "D")
        add(c, y, "scope1_per_MWh_fuel_incl_vehicles", round(s1 / fuels, 3), "t CO2e/MWh", "Scope 1 / (gas + oil + LPG + vehicle fuels)", "derived", "", "D")
        add(c, y, "index_stationary_energy_2023_100", round(e / base_e * 100, 1), "2023 = 100", "", "derived", "", "D")
        add(c, y, "index_scope1_2023_100", round(s1 / base_s * 100, 1), "2023 = 100", "", "derived", "", "D")
P = pd.DataFrame(rows)
P.to_csv(DATA / "balanced_panel_optionA.csv", index=False)


def chart():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from config import COMPANY_COLORS as COL
    INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
    plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                         "grid.color": GRID, "grid.linewidth": 0.6, "axes.edgecolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED, "legend.frameon": False})
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.8))
    lab = {OE: "Oemeta (SME)", FO: "Follmann (comparator)"}
    for ax, var, title, unit in [(axs[0], "index_stationary_energy_2023_100", "Stationary energy, excl. vehicles", "Index 2023 = 100"),
                                 (axs[1], "index_scope1_2023_100", "Scope 1, incl. vehicles", "Index 2023 = 100"),
                                 (axs[2], "gas_share_of_stationary_energy", "Natural gas share of stationary energy", "%")]:
        for c in (OE, FO):
            d = P[(P.company == c) & (P.variable == var)]
            ax.plot(d.year, d.value, marker="o", markersize=6, lw=2, color=COL[c], label=lab[c])
            ax.annotate(f"{d.value.iloc[-1]:.0f}", (2025, d.value.iloc[-1]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=8, color=INK)
        ax.set_xticks(YEARS); ax.set_title(title, loc="left", fontsize=9.5, fontweight="bold"); ax.set_ylabel(unit, color=MUTED)
        if var.startswith("index"): ax.axhline(100, color=MUTED, lw=0.8, ls=":"); ax.set_ylim(85, 107)  # same scale on both index panels
        ax.set_xlim(2022.8, 2025.35)
    axs[2].set_ylim(0, 100)
    axs[0].legend(loc="lower left", fontsize=8)
    fig.text(0.01, 0.01, "Balanced panel [Reported; index and shares Derived]. Oemeta: VSME 2025 report (S33 pp.10-11). Follmann: DNK 2025 (S11), Minden, total minus vehicle fuels. "
             "Follmann 2025 Scope 1 includes 162 t refrigerant leaks reported for the first time (excluding them: index 100.0). Absolute levels differ by a factor of about 23 (energy) and 13-16 (Scope 1).",
             fontsize=6.5, color=MUTED, wrap=True)
    k = compact(fig, "15_balanced_panel_optionA.png")
    fig.tight_layout(rect=(0, 0.08 * k, 1, 1))
    fig.savefig(CHARTS / "15_balanced_panel_optionA.png", dpi=200); plt.close(fig)


if __name__ == "__main__":
    chart()
    w = P.pivot_table(index=["company", "variable"], columns="year", values="value", aggfunc="first")
    print(w.to_string())
