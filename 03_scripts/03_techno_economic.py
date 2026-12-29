"""
03_techno_economic.py - carbon and techno-economic assessment + sensitivity analysis.

Cases
 A  Illustrative batch resin/adhesive plant (pinch targets from 02_pinch_analysis.py)  -> SCENARIO
 B  Worlée-Chemie Lauenburg: waste-heat sources ACTUALLY reported under EnEfG §17 (PfA, S23);
    heat-sink availability, efficiencies, CAPEX and prices are SCENARIO assumptions
 C  Company-level screening: hypothetical 5/10/15 % fuel-heat savings applied to each
    company's ACTUAL reported fuel/gas baseline -> SCENARIO results on actual baselines

Formulas (master prompt §8-9):
 CO2 reduction            = energy saved x emission factor
 Annual energy cost saving = energy saved x energy price
 Simple payback           = CAPEX / annual net savings
Carbon cost note: Destatis non-household gas prices already contain the BEHG CO2 cost
pass-through, so the CO2 price is NOT added on top (avoids double counting); the
embedded share is reported for information only.
"""
import sys, pathlib, importlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd, numpy as np
from config import DATA, SCENARIO, EF_FUEL_T_PER_MWH_HI, UBA_ELEC_CO2_G_PER_KWH, HS_HI_RATIO_NATURAL_GAS, DESTATIS_GAS_10k_100kGJ_CT, DESTATIS_GAS_1k_10kGJ_CT, CASE_ROLES
pa = importlib.import_module("02_pinch_analysis")

EF_GAS = EF_FUEL_T_PER_MWH_HI["natural_gas"]
EF_EL = UBA_ELEC_CO2_G_PER_KWH[2024] / 1000          # t/MWh, 2024 provisional
P_BAND = round(np.mean(list(DESTATIS_GAS_10k_100kGJ_CT.values())) * 10, 2)   # EUR/MWh, 10-100 TJ/a
P_SMALL = round(np.mean(list(DESTATIS_GAS_1k_10kGJ_CT.values())) * 10, 2)    # EUR/MWh, 1-10 TJ/a (2024-2025)

def economics(heat_kw_target, p, area_m2=None):
    """heat_kw_target: theoretical recoverable heat (kW); area_m2: pinch area target (Case A).
    If area is given CAPEX = (fixed EUR/kW x kW + EUR/m2 x area) x effectiveness-scaling, else EUR/kW x kW."""
    kw = heat_kw_target * p["recovery_effectiveness"]
    heat_mwh = kw * p["operating_hours"] / 1000
    fuel_mwh = heat_mwh / p["boiler_efficiency"]
    aux_mwh = heat_mwh * p["pump_aux_elec_share"]
    co2 = fuel_mwh * p["ef_gas"] - aux_mwh * p["ef_el"]
    saving = fuel_mwh * p["gas_price"] - aux_mwh * p["elec_price"]
    if area_m2 is None:
        capex = kw * p["capex_eur_per_kw_recovered"]
        area = np.nan
    else:
        area = area_m2 * p["recovery_effectiveness"]
        capex = kw * p["capex_fixed_eur_per_kw"] + area * p["hx_cost_eur_per_m2_installed"]
    capex_installed = capex
    capex = capex_installed * (1 + p["retrofit_allowance"])   # engineering and contingency for retrofits
    om = capex * p["maintenance_share_of_capex"]
    net = saving - om
    i, n = p["interest_rate"], p["lifetime_years"]
    crf = i * (1 + i) ** n / ((1 + i) ** n - 1)
    return dict(HX_area_m2=area, recovered_kW=kw, heat_recovered_MWh=heat_mwh, fuel_saved_MWh_Hi=fuel_mwh, aux_electricity_MWh=aux_mwh,
                CO2_reduction_t=co2, gross_energy_cost_saving_EUR=saving, CAPEX_installed_EUR=capex_installed, CAPEX_EUR=capex, OandM_EUR=om,
                net_annual_saving_EUR=net, simple_payback_years=capex / net if net > 0 else np.inf,
                annualised_CAPEX_EUR=capex * crf,
                embedded_CO2_cost_in_gas_saving_EUR=fuel_mwh * p["ef_gas"] * p["co2_price_eur_t"])

base = dict(SCENARIO, gas_price=SCENARIO["gas_price_eur_per_mwh"], elec_price=SCENARIO["elec_price_eur_per_mwh"], ef_gas=EF_GAS, ef_el=EF_EL)

# ---------------------------------------------------------------- Case A ----
s = pa.stream_df()
cold_tot = s[s.type == "cold"].duty_kW.sum()
qh, qc, ph, pc, *_ = pa.problem_table(s, base["dTmin_K"])
areaA, _ = pa.area_target(s, base["dTmin_K"], base["U_kW_per_m2K"])
caseA = economics(cold_tot - qh, base, areaA)
caseA_rows = [("Case A - illustrative plant", k, v) for k, v in caseA.items()]

# ---------------------------------------------------------------- Case B ----
src = [("6D30", 331351, 213, 188), ("6T30", 677437, 83, 131), ("6L10CN04", 457448, 56, 90)]
# register notes (S23): only 6D30 is an unused source today; no heat sink is documented for any of them
STATUS = {"6D30": ("unused; 5 days x 24 h; regulation not retrofittable", True),
          "6T30": ("plant to be replaced in the coming years (register note)", False),
          "6L10CN04": ("already used on site; 56 kW entered only because 0 kW could not be entered (register note)", False)}
pB = dict(base, gas_price=P_BAND)
B = []
for name, kwh, kw, t in src:
    mwh = kwh / 1000
    flh = kwh / kw
    rec = mwh * pB["recovery_effectiveness"]
    fuel = rec / pB["boiler_efficiency"]
    aux = rec * pB["pump_aux_elec_share"]
    capex = kw * pB["recovery_effectiveness"] * pB["capex_eur_per_kw_recovered"] * (1 + pB["retrofit_allowance"])
    sav = fuel * pB["gas_price"] - aux * pB["elec_price"]
    net = sav - capex * pB["maintenance_share_of_capex"]
    B.append(dict(source=name, reported_MWh_a=mwh, reported_max_kW=kw, reported_avg_T_C=t, full_load_hours=flh,
                  usable_heat_MWh=rec, fuel_saved_MWh_Hi=fuel, CO2_reduction_t_gas_basis=fuel * EF_GAS - aux * EF_EL,
                  CO2_reduction_t_oil_basis=fuel * EF_FUEL_T_PER_MWH_HI["light_fuel_oil_diesel"] - aux * EF_EL,
                  gross_saving_EUR=sav, CAPEX_EUR=capex, net_saving_EUR=net, simple_payback_years=capex / net if net > 0 else np.inf,
                  register_status=STATUS[name][0], available_today=STATUS[name][1]))
caseB = pd.DataFrame(B)
rows = []
for label, sel in [("TOTAL (gross register potential)", caseB), ("AVAILABLE TODAY (unused sources)", caseB[caseB.available_today])]:
    t = sel.drop(columns=["source", "reported_avg_T_C", "full_load_hours", "simple_payback_years", "register_status", "available_today"]).sum(numeric_only=True)
    t = t.astype(object); t["source"] = label; t["simple_payback_years"] = t.CAPEX_EUR / t.net_saving_EUR
    rows.append(t)
caseB = pd.concat([caseB, pd.DataFrame(rows)], ignore_index=True)
caseB["share_of_Worlee_2023_fuel"] = caseB.fuel_saved_MWh_Hi / 16017.242
caseB.to_csv(DATA / "caseB_worlee_wasteheat_economics.csv", index=False)

# ---------------------------------------------------------------- Case C ----
# Hypothetical 5/10/15 % fuel-heat savings on ACTUAL reported gas baselines of the rebuilt case set.
# Gas price = Destatis band matching each firm's annual gas use (1-10 TJ or 10-100 TJ).
panel = pd.read_csv(DATA / "annual_panel.csv")
C = []
for comp, yr, label in [("Oemeta Chemische Werke", 2025, "natural gas (VSME)"), ("Karl Bucher", 2021, "natural gas (chart reading)"), ("KAPP-Chemie", 2024, "natural gas"),
                        ("Follmann Chemie", 2025, "natural gas (Hs, DNK)"), ("Worlée-Chemie", 2023, "all fuels (Hi)")]:
    col = "fuel_total_MWh" if comp == "Worlée-Chemie" else "natural_gas_MWh"
    v = float(panel[(panel.company == comp) & (panel.year == yr)][col].iloc[0])
    v_hi = v / HS_HI_RATIO_NATURAL_GAS if "Hs" in label else v
    tj = v_hi * 3.6 / 1000
    price, band = (P_SMALL, "Destatis 1-10 TJ band") if tj < 10 else (P_BAND, "Destatis 10-100 TJ band")
    for pct in (0.05, 0.10, 0.15):
        f = v_hi * pct
        C.append(dict(company=comp, role=CASE_ROLES.get(comp, ""), baseline_year=yr, baseline=label, baseline_MWh=v, baseline_MWh_Hi=v_hi, annual_gas_TJ=round(tj, 1),
                      price_band=band, gas_price_EUR_MWh=price, saving_share=pct, fuel_saved_MWh=f, CO2_reduction_t=f * EF_GAS,
                      cost_saving_EUR=f * price, cost_saving_EUR_at_national_avg=f * base["gas_price"], max_CAPEX_for_3yr_payback_EUR=3 * f * price,
                      data_status="SCENARIO on actual reported baseline" + (" (baseline read from chart, quality C)" if comp == "Karl Bucher" else "")))
pd.DataFrame(C).to_csv(DATA / "caseC_company_screening.csv", index=False)

# ---------------------------------------------------------------- Case D ----
# Oemeta: ex-post evaluation of the heat-pump retrofit (2025) using REPORTED energy data only (S33 p.10).
oe = panel[panel.company == "Oemeta Chemische Werke"].set_index("year")
dgas = oe.loc[2025, "natural_gas_MWh"] - oe.loc[2024, "natural_gas_MWh"]
del_ = oe.loc[2025, "electricity_MWh"] - oe.loc[2024, "electricity_MWh"]
D = dict(gas_2024_MWh=oe.loc[2024, "natural_gas_MWh"], gas_2025_MWh=oe.loc[2025, "natural_gas_MWh"], delta_gas_MWh=dgas,
         elec_2024_MWh=oe.loc[2024, "electricity_MWh"], elec_2025_MWh=oe.loc[2025, "electricity_MWh"], delta_elec_MWh=del_,
         implied_heat_delivered_per_MWh_el_apparent=(-dgas * base["boiler_efficiency"]) / del_ if del_ > 0 else np.nan,
         delta_CO2_gas_t=dgas * EF_GAS, delta_CO2_elec_location_t=del_ * UBA_ELEC_CO2_G_PER_KWH[2025] / 1000, delta_CO2_elec_market_t=0.0,
         net_delta_CO2_location_t=dgas * EF_GAS + del_ * UBA_ELEC_CO2_G_PER_KWH[2025] / 1000, net_delta_CO2_market_t=dgas * EF_GAS,
         reported_delta_scope1_t=float(oe.loc[2025, "scope1_t"] - oe.loc[2024, "scope1_t"]),
         energy_cost_change_EUR=dgas * P_SMALL + del_ * base["elec_price"],
         caveat="Year-on-year difference; not weather- or production-corrected; heat-pump size, COP and investment not published; 'apparent' ratio is NOT a COP")
pd.DataFrame([D]).T.rename(columns={0: "value"}).to_csv(DATA / "caseD_oemeta_heatpump_expost.csv")

# ---------------------------------------------------------------- Case E ----
# Karl Bucher: (i) registered boiler-exhaust waste heat (PfA row 3458; ACTUAL quantities) -> flue-gas economiser,
#              (ii) reported gas-saving project approx. 420 MWh/a (S35 p.9) -> break-even CAPEX.
E = []
mwh, kw, T = 381.023, 930, 168
rec = mwh * base["recovery_effectiveness"]; fuel = rec / base["boiler_efficiency"]
capex = kw * base["recovery_effectiveness"] * base["capex_eur_per_kw_recovered"] * (1 + base["retrofit_allowance"])
sav = fuel * P_BAND - rec * base["pump_aux_elec_share"] * base["elec_price"]; net = sav - capex * base["maintenance_share_of_capex"]
E.append(dict(option="(i) Flue-gas economiser on 'Heizung 11' exhaust (168 °C, 930 kW, 381 MWh/a)", heat_or_gas_saved_MWh=fuel, CO2_reduction_t=fuel * EF_GAS - rec * base["pump_aux_elec_share"] * EF_EL,
              annual_saving_EUR=net, CAPEX_EUR=capex, simple_payback_years=capex / net, status="Quantities reported (PfA); utilisation & costs SCENARIO",
              note=f"Only approx. 410 full-load hours -> per-kW CAPEX unattractive. Break-even CAPEX for 3-year payback = EUR {3 * (sav):,.0f} (before O&M); a compact economiser priced per boiler would differ"))
g = 420.0
E.append(dict(option="(ii) Reported new plant: approx. 420 MWh/a natural-gas saving (S35 p.9)", heat_or_gas_saved_MWh=g, CO2_reduction_t=g * EF_GAS,
              annual_saving_EUR=g * P_BAND, CAPEX_EUR=np.nan, simple_payback_years=np.nan, status="Saving reported (company estimate); price SCENARIO",
              note=f"Break-even CAPEX for 3-year payback = EUR {3 * g * P_BAND:,.0f}; for 5 years = EUR {5 * g * P_BAND:,.0f}"))
pd.DataFrame(E).to_csv(DATA / "caseE_bucher.csv", index=False)

# ---------------------------------------------------------- sensitivity (A) --
def run(**kw):
    p = dict(base, **kw)
    dT = p["dTmin_K"]
    q, *_ = pa.problem_table(s, dT)
    a, _ = pa.area_target(s, dT, p["U_kW_per_m2K"])
    return economics(cold_tot - q, p, a)
levers = [
    ("Gas price (EUR/MWh)", "gas_price", [40, 50, base["gas_price"], 80, 100]),
    ("HX installed cost (EUR/m2)", "hx_cost_eur_per_m2_installed", [1875, 2800, 3750, 5600, 7500]),
    ("Fixed CAPEX (EUR/kW)", "capex_fixed_eur_per_kw", [125, 190, 250, 375, 500]),
    ("Recovery effectiveness", "recovery_effectiveness", [0.5, 0.65, 0.8, 0.9, 1.0]),
    ("Operating hours (h/a)", "operating_hours", [4000, 5000, 6000, 7000, 8000]),
    ("dTmin (K)", "dTmin_K", [5, 10, 15, 20, 30]),
    ("Gas emission factor (t/MWh)", "ef_gas", [0.181, 0.201, 0.202]),
    ("Boiler efficiency", "boiler_efficiency", [0.80, 0.85, 0.90, 0.95]),
]
S = []
# supertargeting: total annualised cost vs dTmin (energy + capital)
ST = []
for d in [2, 4, 6, 8, 10, 12, 15, 20, 25, 30, 40]:
    q, qc_, *_ = pa.problem_table(s, d)
    a, _ = pa.area_target(s, d, base["U_kW_per_m2K"])
    r = economics(cold_tot - q, base, a)
    hot_util_cost = (cold_tot - r["recovered_kW"]) * base["operating_hours"] / 1000 / base["boiler_efficiency"] * base["gas_price"]
    ST.append(dict(dTmin_K=d, Qh_min_kW=q, area_target_m2=a, annualised_CAPEX_EUR=r["annualised_CAPEX_EUR"], residual_hot_utility_cost_EUR=hot_util_cost,
                   total_annualised_cost_EUR=r["annualised_CAPEX_EUR"] + hot_util_cost + r["OandM_EUR"]))
pd.DataFrame(ST).to_csv(DATA / "supertargeting_caseA.csv", index=False)
for name, key, vals in levers:
    for v in vals:
        r = run(**{key: v})
        S.append(dict(parameter=name, value=v, is_base=(v == base[key]), **{k: r[k] for k in ["HX_area_m2", "recovered_kW", "fuel_saved_MWh_Hi", "CO2_reduction_t", "net_annual_saving_EUR", "CAPEX_EUR", "simple_payback_years"]}))
sens = pd.DataFrame(S)
sens.to_csv(DATA / "sensitivity_caseA.csv", index=False)
# electricity-factor sensitivity for the auxiliary-electricity term / heat-pump comparison
ef_rows = [dict(year=y, elec_factor_t_per_MWh=g / 1000, CO2_reduction_t=run(ef_el=g / 1000)["CO2_reduction_t"]) for y, g in UBA_ELEC_CO2_G_PER_KWH.items()]
pd.DataFrame(ef_rows).to_csv(DATA / "sensitivity_caseA_elec_factor.csv", index=False)

out = pd.DataFrame(caseA_rows, columns=["case", "metric", "value"])
out.to_csv(DATA / "caseA_economics.csv", index=False)
params = pd.DataFrame([(k, v) for k, v in base.items()], columns=["parameter", "value"])
params.loc[len(params)] = ["gas_price_band_10k_100kGJ (Cases B, C, E)", P_BAND]
params.loc[len(params)] = ["gas_price_band_1k_10kGJ (Cases C, D)", P_SMALL]
params.to_csv(DATA / "scenario_parameters.csv", index=False)
print(out.round(2).to_string(index=False)); print(caseB.round(1).to_string(index=False))
print(pd.DataFrame(C).round(1).to_string(index=False)); print(sens.round(2).to_string(index=False))
