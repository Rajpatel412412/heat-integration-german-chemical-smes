"""
01_build_dataset.py - clean & standardise the transcribed records.

Outputs (02_data/):
  company_data_long.csv     every transcribed record + standardised value/unit + source metadata
  derived_values.csv        researcher calculations (clearly labelled 'Derived'), with formula text
  annual_panel.csv          one row per company-year with standardised headline indicators (MWh, t CO2e)
  missing_data_matrix.csv   availability of key indicators 2015-2026 per company
  source_register.csv       company/government/data sources
Run:  python -I 03_scripts/01_build_dataset.py
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import numpy as np
from config import DATA, UBA_ELEC_CO2_G_PER_KWH, EF_FUEL_T_PER_MWH_HI, HS_HI_RATIO_NATURAL_GAS
from data_entry import R, SOURCES

COLS = ["company", "year", "indicator", "value", "unit", "boundary", "data_type", "source_id", "page", "quality", "notes"]
df = pd.DataFrame(R, columns=COLS)
from recovery_entry import SOURCES_R  # sources added in the Historical Data Recovery task
src = pd.DataFrame(SOURCES + SOURCES_R, columns=["source_id", "title", "publisher", "pub_date", "url", "access_note", "source_type"])
src.to_csv(DATA / "source_register.csv", index=False)

# ---------------- unit standardisation ---------------------------------------
def std(row):
    v, u = row["value"], str(row["unit"])
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return pd.Series([np.nan, ""])
    if u.startswith("kWh (Hi)") or u == "kWh":
        return pd.Series([v / 1000, "MWh"])
    if u == "GJ":
        return pd.Series([v / 3.6, "MWh"])
    if u.startswith("GWh"):
        return pd.Series([v * 1000, "MWh"])
    if u in ("MWh",):
        return pd.Series([v, "MWh"])
    if u in ("kWh/a",):
        return pd.Series([v / 1000, "MWh/a"])
    if u.startswith("t CO2"):
        return pd.Series([v, "t CO2e"])
    return pd.Series([v, u])
df[["value_std", "unit_std"]] = df.apply(std, axis=1)
df = df.merge(src[["source_id", "title", "url", "pub_date"]], on="source_id", how="left")
df.rename(columns={"title": "source_title", "url": "source_url", "pub_date": "publication_date"}, inplace=True)
df.to_csv(DATA / "company_data_long.csv", index=False)

# primary (non-superseded) numeric records
prim = df[~df["data_type"].str.contains("superseded") & df["value_std"].notna()].copy()
def get(company, year, ind):
    s = prim[(prim.company == company) & (prim.year == year) & (prim.indicator == ind)]
    return float(s.value_std.iloc[0]) if len(s) else np.nan

D = []   # derived records
def derive(company, year, ind, value, unit, formula, basis, quality="C", note=""):
    D.append(dict(company=company, year=year, indicator=ind, value=value, unit=unit,
                  data_type="Derived (researcher calculation)", formula=formula, basis=basis, quality=quality, notes=note))

# ---------------- Worlée -----------------------------------------------------
for y in range(2016, 2024):
    fu, el, ht = get("Worlée-Chemie", y, "fuel_nonrenewable"), get("Worlée-Chemie", y, "electricity"), get("Worlée-Chemie", y, "purchased_heat")
    tot_rep = get("Worlée-Chemie", y, "total_energy_reported")
    it = get("Worlée-Chemie", y, "energy_intensity_reported")
    tot_calc = fu + el + ht
    derive("Worlée-Chemie", y, "total_energy_check", tot_calc, "MWh", "fuel + electricity + purchased heat", "S01-S04",
           "B", f"Reported total {tot_rep:,.1f} MWh; difference {tot_calc - tot_rep:+.1f} MWh (rounding)")
    prod = tot_calc * 1000 / it / 1000     # MWh*1000 = kWh ; / (kWh/kg) = kg ; /1000 = t
    derive("Worlée-Chemie", y, "production_volume_derived", prod, "t", "total energy (kWh) / reported intensity (kWh/kg) / 1000", "S01-S04", "C",
           "Back-calculated; intensity printed to 3 decimals -> approx. +/-0.1% precision. Not a published production figure.")
    s1, s2 = get("Worlée-Chemie", y, "scope1"), get("Worlée-Chemie", y, "scope2")
    derive("Worlée-Chemie", y, "electricity_share", el / tot_calc, "fraction", "electricity / total", "S01-S04", "B")
    derive("Worlée-Chemie", y, "fuel_share", fu / tot_calc, "fraction", "fuels / total (natural gas share NOT identifiable)", "S01-S04", "B")
    derive("Worlée-Chemie", y, "implied_fuel_ef", s1 / fu, "t CO2e/MWh fuel", "Scope 1 / fuel (Hi)", "S01-S04", "C",
           "Mixed-fuel average incl. heating oil, LPG, car fuels, HLMG (heavy-fuel-oil factor)")
    ef = UBA_ELEC_CO2_G_PER_KWH.get(y)
    derive("Worlée-Chemie", y, "scope2_location_recalc", el * ef / 1000, "t CO2", "electricity (MWh) x UBA grid factor (g/kWh)/1000", f"UBA CC 16/2026 ({ef} g/kWh)", "C",
           "Researcher location-based estimate; company figure reflects green-power contracts")

# ---------------- Follmann ---------------------------------------------------
for y in [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022]:
    gas = get("Follmann Chemie", y, "natural_gas"); el = get("Follmann Chemie", y, "electricity_purchased")
    tot = get("Follmann Chemie", y, "total_energy_reported")
    derive("Follmann Chemie", y, "gas_share_seriesA", gas / tot, "fraction", "natural gas / total purchased energy", "S05-S09", "B")
    sg = get("Follmann Chemie", y, "scope1_natural_gas")
    if not np.isnan(sg):
        derive("Follmann Chemie", y, "implied_gas_ef_seriesA", sg / gas, "t CO2/MWh gas", "Scope1 gas / gas MWh", "S05-S09", "C",
               "~0.20 t/MWh = Hi-based factor applied to gas quantities; DNK series implies ~0.18 (Hs basis) -> methodological break")
    ef = UBA_ELEC_CO2_G_PER_KWH.get(y)
    derive("Follmann Chemie", y, "scope2_location_recalc", el * ef / 1000, "t CO2", "purchased electricity x UBA grid factor", f"UBA CC 16/2026 ({ef} g/kWh)", "C")
    kpi = get("Follmann Chemie", y, "co2_per_t_product_reported")
    co2 = get("Follmann Chemie", y, "co2_total_reported")
    if not np.isnan(kpi) and not np.isnan(co2) and y >= 2018:
        derive("Follmann Chemie", y, "production_volume_derived", co2 / kpi, "t", "reported CO2 total / reported t CO2 per t product", "S06-S09", "C",
               "Back-calculated, KPI printed to 3 decimals (+/-0.4%); differs from group '>60,000 t' (other boundary)")
for y in range(2021, 2026):
    gas = get("Follmann Chemie", y, "natural_gas|DNK"); sg = get("Follmann Chemie", y, "scope1_natural_gas|DNK")
    derive("Follmann Chemie", y, "implied_gas_ef_DNK", sg / gas, "t CO2e/MWh gas (Hs)", "Scope1 gas / gas MWh (Brennwert)", "S10-S11", "C",
           f"x Hs/Hi {HS_HI_RATIO_NATURAL_GAS} = {sg / gas * HS_HI_RATIO_NATURAL_GAS:.3f} t/MWh(Hi)")
    tot = get("Follmann Chemie", y, "total_energy_reported|DNK")
    parts = ["electricity_purchased", "electricity_pv_selfgen", "electricity_fed_in", "natural_gas", "heating_oil_diesel", "lpg", "vehicle_fuels"]
    s = sum(get("Follmann Chemie", y, p + "|DNK") for p in parts)
    derive("Follmann Chemie", y, "total_energy_check_DNK", s, "MWh", "purchased el + PV - fed-in + gas + oil + LPG + vehicles (CHP electricity excluded)", "S10-S11", "B",
           f"Reported {tot:,.0f}; diff {s - tot:+.0f} MWh (EV charging partly inside purchased electricity, per S11 footnote)")
    chp_el, chp_gas = get("Follmann Chemie", y, "electricity_chp_selfgen|DNK"), get("Follmann Chemie", y, "natural_gas_to_chp|DNK")
    derive("Follmann Chemie", y, "chp_electrical_efficiency_Hs", chp_el / chp_gas, "fraction", "CHP electricity / CHP gas input (Hs)", "S10-S11", "C",
           "Electrical efficiency only; thermal output not published")
    el_use = get("Follmann Chemie", y, "electricity_total_use|DNK")
    derive("Follmann Chemie", y, "selfgen_share_electricity", (chp_el + get('Follmann Chemie', y, 'electricity_pv_selfgen|DNK')) / el_use, "fraction",
           "(CHP + PV) / total electricity use", "S10-S11", "B")

# ---------------- Dr. Weigert ------------------------------------------------
for y, gj in [(2022, 6262.08), (2023, 6296.22)]:
    derive("Dr. Weigert", y, "diesel_energy", gj / 3.6, "MWh", "company-stated diesel GJ / 3.6", "S14/S15", "B")
    el, gas = get("Dr. Weigert", y, "electricity"), get("Dr. Weigert", y, "natural_gas")
    derive("Dr. Weigert", y, "total_energy_incl_diesel", el + gas + gj / 3.6, "MWh", "electricity + gas + diesel", "S14/S15", "C",
           "Company 'total' excludes diesel; this harmonised total includes it")
    derive("Dr. Weigert", y, "implied_gas_ef", get("Dr. Weigert", y, "scope1_natural_gas") / gas if y == 2022 else np.nan, "t CO2e/MWh",
           "Scope1 heating / gas", "S14", "C", "Only 2022 breakdown published")
derive("Dr. Weigert", 2022, "production_volume_derived", 1799.09 / 0.063, "t", "electricity 2022 / stated 0.063 MWh per t", "S14 + S16 p.7", "C",
       "Back-calculated from a rounded KPI (0.063) -> +/-0.8%; indicative only")
derive("Dr. Weigert", 2022, "turnover_derived", 28551.64 / 0.274 / 1000, "EUR million", "Scope1-3 total / 274 kg per TEUR", "S14 + S16 p.7", "C",
       "Indicative only; derived from a rounded KPI")

# ---------------- KAPP -------------------------------------------------------
derive("KAPP-Chemie", 2024, "gas_share", 1314 / 2766, "fraction", "natural gas / total energy", "S18", "B")
derive("KAPP-Chemie", 2024, "renewable_share", (236 + 832) / 2766, "fraction", "(renewable electricity + wood pellets)/total", "S18", "B")
derive("KAPP-Chemie", 2024, "implied_gas_lpg_ef", np.nan, "", "not computable (Scope 1 not split by fuel)", "S18", "C")

dv = pd.DataFrame(D)
dv.to_csv(DATA / "derived_values.csv", index=False)

# ---------------- annual panel (headline indicators, MWh / t) ----------------
rows = []
def panel(company, y, total, elec, gas, fuel_total, renew_el, s1, s2, prod, boundary, comparable_note):
    rows.append(dict(company=company, year=y, total_energy_MWh=total, electricity_MWh=elec, natural_gas_MWh=gas,
                     fuel_total_MWh=fuel_total, renewable_electricity_MWh=renew_el, scope1_t=s1, scope2_t=s2,
                     production_t=prod, boundary=boundary, comparability_note=comparable_note))
for y in range(2016, 2024):
    fu, el, ht = get("Worlée-Chemie", y, "fuel_nonrenewable"), get("Worlée-Chemie", y, "electricity"), get("Worlée-Chemie", y, "purchased_heat")
    p = dv[(dv.company == "Worlée-Chemie") & (dv.year == y) & (dv.indicator == "production_volume_derived")].value.iloc[0]
    panel("Worlée-Chemie", y, fu + el + ht, el, np.nan, fu, el if y >= 2017 else np.nan, get("Worlée-Chemie", y, "scope1"), get("Worlée-Chemie", y, "scope2"),
          p, "Company (3 German sites)", "Natural gas not separable; production derived; 'predominantly' green electricity from 2017")
for y in [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022]:
    g = lambda i: get("Follmann Chemie", y, i)
    s1 = sum(g(i) for i in ["scope1_natural_gas", "scope1_oil_diesel", "scope1_lpg"])
    panel("Follmann Chemie", y, g("total_energy_reported"), g("electricity_purchased"), g("natural_gas"), g("natural_gas") + g("heating_oil_diesel") + g("lpg"),
          g("electricity_purchased") if y >= 2022 else 0.0, s1, g("scope2"),
          np.nan, "Minden site, series A (purchased energy, no vehicles)", "Series A 2015-2022; 2018 rounded to 0.1 GWh; production not published per year")
for y in range(2023, 2026):
    g = lambda i: get("Follmann Chemie", y, i + "|DNK")
    panel("Follmann Chemie", y, g("total_energy_reported") - g("vehicle_fuels"), g("electricity_purchased"), g("natural_gas"),
          g("natural_gas") + g("heating_oil_diesel") + g("lpg"), g("electricity_purchased"),
          g("scope1") - g("scope1_vehicles"), g("scope2_market"), np.nan,
          "Minden site, series B (DNK) minus vehicle fuels to approximate series A boundary",
          "Spliced: DNK total minus company vehicles; gas on Hs basis (series A basis not stated); Scope 1 excl. vehicles")
for y in [2022, 2023]:
    el, gas = get("Dr. Weigert", y, "electricity"), get("Dr. Weigert", y, "natural_gas")
    dsl = dv[(dv.company == "Dr. Weigert") & (dv.year == y) & (dv.indicator == "diesel_energy")].value.iloc[0]
    panel("Dr. Weigert", y, el + gas + dsl, el, gas, gas + dsl, el, get("Dr. Weigert", y, "scope1"), get("Dr. Weigert", y, "scope2_market"),
          1799.09 / 0.063 if y == 2022 else np.nan, "Hamburg site / German company", "Total incl. diesel (researcher-harmonised)")
panel("KAPP-Chemie", 2024, 2766, 236, 1314, 2530, 236, 342, 74, np.nan, "KAPP-Chemie entity, FY Mar 2024-Feb 2025", "Single year; tonnage handled (24,128 t) is not production")
for y in (2023, 2024, 2025):
    g = lambda i: get("Oemeta Chemische Werke", y, i + "|VSME")
    panel("Oemeta Chemische Werke", y, g("total_energy_reported"), g("electricity"), g("natural_gas"), g("natural_gas") + g("heating_oil_diesel"),
          g("electricity_renewable"), get("Oemeta Chemische Werke", y, "scope1"), get("Oemeta Chemische Werke", y, "scope2"), np.nan,
          "Oemeta Chemische Werke GmbH, Uetersen (VSME boundary: electricity + gas + oil; vehicles excluded)",
          "Scope 1 includes company vehicles (not separable); renewable = purchased green electricity (PV/CHP self-generation not separately reported in VSME)")
for y in (2019, 2020, 2021):
    g = lambda i: get("Karl Bucher", y, i)
    panel("Karl Bucher", y, g("total_energy_reported"), g("electricity"), g("natural_gas"), g("total_energy_reported") - g("electricity"),
          g("electricity") if y == 2021 else (g("electricity") * 2 / 12 if y == 2020 else 0.0),
          g("scope1_natural_gas") + g("scope1_oil"), g("scope2"), np.nan, "Chemische Fabrik Karl Bucher GmbH, single site Waldstetten",
          "ALL VALUES READ FROM BAR CHARTS (quality C, approx. +/-0.3 GWh / +/-50 t); renewable 2020 assumes green power from Oct (approx. 2/12)")
pd.DataFrame(rows).to_csv(DATA / "annual_panel.csv", index=False)

# ---------------- missing-data matrix -----------------------------------------
KEY = {"Total energy": ["total_energy_reported", "total_energy_reported|DNK", "total_energy_reported|VSME"], "Electricity": ["electricity", "electricity_purchased", "electricity_purchased|DNK", "electricity|VSME", "electricity|DNK"],
       "Natural gas (separate)": ["natural_gas", "natural_gas|DNK", "natural_gas|VSME", "natural_gas_volume|DNK"], "Production volume (published)": ["production_volume"],
       "Scope 1": ["scope1", "scope1_natural_gas", "scope1|DNK"], "Scope 2": ["scope2", "scope2_market", "scope2|DNK", "scope2_market|DNK", "scope2_location"],
       "Scope 3": ["scope3", "ghg_total_scope123"], "Waste heat (site, quantified)": [i for i in df.indicator.unique() if i.startswith("wasteheat")],
       "Turnover": ["turnover"], "Employees": ["employees_headcount", "employees_band", "employees_headcount_group", "employees_fte"]}
M = []
for c in ["Oemeta Chemische Werke", "Karl Bucher", "KAPP-Chemie", "Follmann Chemie", "Worlée-Chemie", "Dr. Weigert", "Pulcra Chemicals"]:
    for k, inds in KEY.items():
        r = {"company": c, "indicator_group": k}
        for y in range(2015, 2027):
            hit = df[(df.company == c) & (df.year == y) & (df.indicator.isin(inds)) & ~df.data_type.str.contains("superseded")]
            r[str(y)] = "X" if len(hit) else ""
        M.append(r)
pd.DataFrame(M).to_csv(DATA / "missing_data_matrix.csv", index=False)
print(f"records: {len(df)} | derived: {len(dv)} | panel rows: {len(rows)} | sources: {len(src)}")
