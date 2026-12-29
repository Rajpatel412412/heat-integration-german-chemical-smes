"""11_review_additions.py - additional results requested in the thesis review (2026-12-01):
(1) Case A sensitivity to the realisation factor (share of the pinch target realised),
(2) net present value and discounted payback for Case A and the Worlée sources,
(3) Case A investment build-up. Uses the economics() function and parameters of 03_techno_economic.py unchanged."""
import importlib, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd, numpy as np
from config import DATA
te = importlib.import_module("03_techno_economic")   # re-runs the base model (deterministic, same outputs)
base, cold_tot, qh, areaA = te.base, te.cold_tot, te.qh, te.areaA

rows = []
for r in (0.4, 0.6, 0.8, 1.0):
    e = te.economics(cold_tot - qh, dict(base, recovery_effectiveness=r), areaA)
    rows.append(dict(realisation=r, recovered_kW=e["recovered_kW"], fuel_saved_MWh=e["fuel_saved_MWh_Hi"], CO2_reduction_t=e["CO2_reduction_t"],
                     CAPEX_EUR=e["CAPEX_EUR"], net_annual_saving_EUR=e["net_annual_saving_EUR"], simple_payback_years=e["simple_payback_years"]))
pd.DataFrame(rows).to_csv(DATA / "caseA_realisation_sensitivity.csv", index=False)

i, n = base["interest_rate"], base["lifetime_years"]
def npv(capex, cf): return -capex + sum(cf / (1 + i) ** t for t in range(1, n + 1))
def dpb(capex, cf):
    acc = -capex
    for t in range(1, n + 1):
        prev = acc; acc += cf / (1 + i) ** t
        if acc >= 0: return t - 1 + (-prev) / (cf / (1 + i) ** t)
    return np.nan
A = te.caseA
inv = [("Case A", A["CAPEX_EUR"], A["net_annual_saving_EUR"])]
B = pd.read_csv(DATA / "caseB_worlee_wasteheat_economics.csv")
inv += [(f"Case B {s}", c, v) for s, c, v in zip(B.source, B.CAPEX_EUR, B.net_saving_EUR)]
Eb = pd.read_csv(DATA / "caseE_bucher.csv").iloc[0]
inv += [("Case E (i) Bucher boiler exhaust", Eb.CAPEX_EUR, Eb.annual_saving_EUR)]
pd.DataFrame([dict(case=k, CAPEX_EUR=c, net_annual_saving_EUR=v, simple_payback_years=c / v, NPV_EUR=npv(c, v), discounted_payback_years=dpb(c, v),
                   interest_rate=i, lifetime_years=n) for k, c, v in inv]).to_csv(DATA / "npv_results.csv", index=False)

kw, area = A["recovered_kW"], A["HX_area_m2"]
pd.DataFrame([dict(item="Fixed cost per kW recovered", quantity=kw, unit="kW", rate=base["capex_fixed_eur_per_kw"], EUR=kw * base["capex_fixed_eur_per_kw"]),
              dict(item="Heat exchanger area (installed)", quantity=area, unit="m2", rate=base["hx_cost_eur_per_m2_installed"], EUR=area * base["hx_cost_eur_per_m2_installed"]),
              dict(item="Installed cost", quantity=np.nan, unit="", rate=np.nan, EUR=A["CAPEX_installed_EUR"]),
              dict(item="Engineering and contingency allowance", quantity=base["retrofit_allowance"], unit="share", rate=np.nan, EUR=A["CAPEX_EUR"] - A["CAPEX_installed_EUR"]),
              dict(item="Total", quantity=np.nan, unit="", rate=np.nan, EUR=A["CAPEX_EUR"])]).to_csv(DATA / "caseA_capex_buildup.csv", index=False)
print(pd.read_csv(DATA / "caseA_realisation_sensitivity.csv").round(2).to_string()); print(pd.read_csv(DATA / "npv_results.csv").round(2).to_string()); print(pd.read_csv(DATA / "caseA_capex_buildup.csv").round(1).to_string())
print("EF_el", te.EF_EL, "elec price", base["elec_price"], "aux share", base["pump_aux_elec_share"], "gas", base["gas_price"])
