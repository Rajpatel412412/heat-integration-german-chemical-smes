"""
config.py - shared paths, reference factors and scenario assumptions.

Every factor below carries its source. Values marked SCENARIO are researcher
assumptions for illustrative techno-economic analysis; they are NOT company data
and must be replaced by measured/quoted values in a real feasibility study.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "02_data"
OUT = ROOT / "04_outputs"
CHARTS = OUT / "charts"
REPORTS = ROOT / "05_reports"
for p in (DATA, OUT, CHARTS, REPORTS):
    p.mkdir(parents=True, exist_ok=True)

KWH_PER_GJ = 1 / 0.0036          # 1 GJ = 277.78 kWh
MWH_PER_GJ = 1 / 3.6

# --------------------------------------------------------------------------
# Electricity: UBA Climate Change 16/2026 (Icha & Lauf), Table 2, PDF pp.14-16.
# Column "CO2-Emissionsfaktor Strommix [g/kWh]" (direct CO2, no upstream chain).
# 2024 = provisional, 2025 = estimate (as flagged by UBA).
# --------------------------------------------------------------------------
UBA_ELEC_CO2_G_PER_KWH = {
    2015: 529, 2016: 524, 2017: 490, 2018: 473, 2019: 409, 2020: 365,
    2021: 406, 2022: 433, 2023: 379, 2024: 353, 2025: 344,
}
# Same table, THG factor incl. upstream chains (g CO2e/kWh) - for sensitivity
UBA_ELEC_GHG_UPSTREAM_G_PER_KWH = {
    2015: 603, 2016: 597, 2017: 558, 2018: 545, 2019: 478, 2020: 435,
    2021: 477, 2022: 503, 2023: 442, 2024: 414, 2025: 406,
}

# --------------------------------------------------------------------------
# Fuels: KfW Infoblatt "CO2-Faktoren" (Bestellnr. 600 000 5200, Stand 24.10.2024),
# table p.2 - factors are binding for KfW/BAFA EEW applications and relate to the
# net calorific value (Heizwert, Hi).
# --------------------------------------------------------------------------
EF_FUEL_T_PER_MWH_HI = {
    "natural_gas": 0.201, "lpg": 0.239, "light_fuel_oil_diesel": 0.266,
    "heavy_fuel_oil": 0.288, "district_heat": 0.280,
    "electricity_efficiency_measure_kfw": 0.435,
}
# UBA CC 16/2026 Table 4: natural gas 202 g CO2/kWh fuel input (cross-check)
UBA_NATURAL_GAS_G_PER_KWH = 202
# Ratio gross/net calorific value of natural gas, Hs/Hi ~ 1.11 - commonly used
# conversion (GEG Anlage 4 / DIN V 18599). Used ONLY to show sensitivity of the
# gas factor to the calorific basis (Follmann reports gas on Brennwert = Hs).
HS_HI_RATIO_NATURAL_GAS = 1.11

# --------------------------------------------------------------------------
# Energy prices: Destatis press releases on average prices for non-household
# customers (excl. VAT and other recoverable taxes), ct/kWh.
# --------------------------------------------------------------------------
DESTATIS_GAS_NONHH_CT = {          # all non-household consumers
    "2023-H2": 6.73, "2024-H1": 6.04, "2024-H2": 6.35,
    "2025-H1": 6.75, "2025-H2": 6.18, "2026-H1 (prov.)": 6.29,
}
DESTATIS_GAS_10k_100kGJ_CT = {"2023-H2": 7.42, "2024-H1": 6.78, "2024-H2": 7.13}
DESTATIS_GAS_1k_10kGJ_CT = {"2024-H1": 8.16, "2024-H2": 8.63, "2025-H1": 8.59, "2025-H2": 8.60}  # small consumers (PD24_375, PD25_123, PD25_354, PD26_111)
DESTATIS_ELEC_NONHH_CT = {
    "2023-H2": 20.35, "2024-H1": 19.73, "2024-H2": 20.55,
    "2025-H1": 19.33, "2025-H2": 19.22, "2026-H1 (prov.)": 17.64,
}
# BEHG national CO2 price (EUR/t) - fixed prices 2021-2025, corridor 55-65 in 2026
BEHG_CO2_PRICE_EUR_T = {2021: 25, 2022: 30, 2023: 30, 2024: 45, 2025: 55, 2026: 60}

# --------------------------------------------------------------------------
# SCENARIO assumptions for techno-economic analysis (researcher assumptions)
# --------------------------------------------------------------------------
SCENARIO = {
    "gas_price_eur_per_mwh": round(sum([6.04, 6.35, 6.75, 6.18]) / 4 * 10, 2),  # mean 2024-H1..2025-H2 Destatis
    "elec_price_eur_per_mwh": round(sum([19.73, 20.55, 19.33, 19.22]) / 4 * 10, 2),
    "boiler_efficiency": 0.90,            # SCENARIO: modern gas steam/hot-water boiler (Hi basis)
    "operating_hours": 6000,              # SCENARIO: 3-shift, 5-day batch chemical plant
    "recovery_effectiveness": 0.80,       # SCENARIO: share of pinch target realised in practice
    "capex_eur_per_kw_recovered": 600,    # SCENARIO (Case B, no stream data): all-in installed cost per kW recovered
    "capex_fixed_eur_per_kw": 250,        # SCENARIO (Case A): piping, buffer storage, controls per kW recovered
    "hx_cost_eur_per_m2_installed": 3750, # SCENARIO (Case A): purchased HX ~1,500 EUR/m2 x installation factor 2.5
    "U_kW_per_m2K": 0.5,                  # SCENARIO: overall heat-transfer coefficient, liquid/liquid & water/flue gas mix
    "interest_rate": 0.08,                # SCENARIO: for annualised cost (supertargeting)
    "lifetime_years": 15,                 # SCENARIO
    "maintenance_share_of_capex": 0.03,   # SCENARIO: annual O&M as share of CAPEX
    "retrofit_allowance": 0.30,           # SCENARIO (supervisor review 07.12.2026): engineering and contingency for retrofits, share of installed cost
    "pump_aux_elec_share": 0.01,          # SCENARIO: auxiliary electricity per unit of heat recovered
    "co2_price_eur_t": 55,                # BEHG 2025 fixed price (relevant to non-ETS SMEs)
    "dTmin_K": 10,                        # SCENARIO: typical for liquid-liquid in chemical batch plants
}

# --------------------------------------------------------------------------
# Case set after SME re-screening (30.11.2026) - see Research Report §2 and §15
# --------------------------------------------------------------------------
CASE_ROLES = {
    "Oemeta Chemische Werke": "Core SME case (EU SME verified at entity level)",
    "Karl Bucher": "SME-scale case (headcount <250; SME status depends on balance sheet)",
    "KAPP-Chemie": "SME-scale case (stand-alone SME size; linked to STOCKMEIER group)",
    "Follmann Chemie": "Mid-sized comparator (not SME)",
    "Worlée-Chemie": "Mid-sized comparator (not SME)",
}
APPENDIX_CASES = {"Dr. Weigert": "Appendix (not SME, 2 years of data)", "Pulcra Chemicals": "Appendix (not SME, no energy data)"}
COMPANY_COLORS = {"Oemeta Chemische Werke": "#009E73", "Karl Bucher": "#CC79A7", "KAPP-Chemie": "#E69F00", "Follmann Chemie": "#D55E00",
                  "Worlée-Chemie": "#0072B2", "Dr. Weigert": "#8C8C8C", "Pulcra Chemicals": "#56B4E9"}

# Compact layout for the thesis (2026-12-01): charts keep their width and font sizes, height is reduced.
COMPACT = {"05_carbon_emissions.png": 0.85, "07_waste_heat_register.png": 0.85, "14_recovery_availability_status.png": 0.85}
def compact(fig, name, default=0.8):
    """shrink figure height by the factor for this chart; returns the factor needed to keep absolute note space"""
    f = COMPACT.get(name, default)
    w, h = fig.get_size_inches(); fig.set_size_inches(w, h * f)
    return 1 / f

# draw grid lines behind bars and lines (otherwise they look like cuts through the bars)
import matplotlib as _mpl
_mpl.rcParams["axes.axisbelow"] = True
