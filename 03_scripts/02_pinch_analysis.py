"""
02_pinch_analysis.py - Problem Table Algorithm (Linnhoff & Hindmarsh 1983; Kemp 2007),
composite curves, grand composite curve and dTmin sensitivity.

IMPORTANT - DATA STATUS
No candidate company publishes hot/cold process-stream data (supply/target
temperatures and heat-capacity flowrates). A company-specific pinch analysis is
therefore NOT possible from public data. This script applies the method to
CASE A, a LITERATURE-BASED, ILLUSTRATIVE batch resin/adhesive plant whose stream
table is a researcher ASSUMPTION (time-average model, Kemp 2007 ch.8). Equipment
types and some temperature levels are informed by public descriptions (mtu/
Follmann 2015 case study; Worlée report 2016-18 p.21; Worlée EnEfG waste-heat
entries), but the numbers are NOT measured company data.

Outputs: 02_data/pinch_streams_caseA.csv, pinch_results_caseA.csv,
         pinch_dTmin_sensitivity.csv, pinch_cascade_caseA.csv
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import numpy as np
from config import DATA, SCENARIO

# ------------------------------------------------------------------ streams --
# name, type, T_supply (°C), T_target (°C), CP (kW/K), description, basis
STREAMS = [
 ("H1", "hot", 85, 70, 20.0, "Polymerisation reactor jacket cooling (exothermic reaction, time-averaged)",
  "Assumption; exothermic batch polymerisation with cooling demand described in S12"),
 ("H2", "hot", 80, 30, 6.0, "Batch product cool-down before filling", "Assumption; generic batch practice (Kemp 2007)"),
 ("H3", "hot", 190, 100, 2.5, "Clean flue gas downstream of thermal oxidiser (RTO/TNV)",
  "Assumption; oxidisers described in S01 p.21 and S09 p.20; 188 °C level cf. Worlée EnEfG entry 6D30"),
 ("H4", "hot", 90, 60, 1.9, "Air-compressor oil/after-cooler heat", "Assumption; cf. Worlée EnEfG entry 6L10CN04 (90 °C, 56 kW)"),
 ("H5", "hot", 82, 80, 75.0, "Solvent (IPA) distillate condenser (approx. isothermal condensation)",
  "Assumption; atmospheric IPA distillation described in S01 p.21"),
 ("H6", "hot", 160, 90, 1.7, "Steam-boiler flue gas (economiser potential)", "Assumption; gas-fired boiler"),
 ("H7", "hot", 220, 120, 2.4, "Cooling of alkyd/polyester resin melt after esterification (before thinning)",
  "Assumption; polyester/alkyd resin production (S01 p.7)"),
 ("C1", "cold", 15, 80, 5.0, "Make-up of aqueous preparatory solution (water/PVA) to reactor start temperature",
  "Assumption; process step described in S12"),
 ("C2", "cold", 20, 60, 3.0, "Pre-heating of monomer pre-emulsion feed", "Assumption"),
 ("C3", "cold", 12, 70, 3.0, "Hot water for container/IBC washing plant", "Assumption; washing plant described in S12"),
 ("C4", "cold", 50, 70, 6.0, "Space-heating / building hot-water loop (annual average)", "Assumption"),
 ("C5", "cold", 150, 235, 4.0, "Alkyd/polyester resin reactor heat-up (thermal-oil service)", "Assumption; polyester/alkyd resins (S01 p.7)"),
 ("C6", "cold", 15, 105, 1.2, "Boiler feed-water pre-heating", "Assumption"),
]

def stream_df():
    s = pd.DataFrame(STREAMS, columns=["stream", "type", "T_supply_C", "T_target_C", "CP_kW_per_K", "description", "basis"])
    s["duty_kW"] = s.CP_kW_per_K * (s.T_supply_C - s.T_target_C).abs()
    s["data_status"] = "ILLUSTRATIVE ASSUMPTION - not company data"
    return s

def problem_table(s, dTmin):
    """Return (Qh_min, Qc_min, pinch_hot_C, pinch_cold_C, cascade DataFrame)."""
    s = s.copy()
    s["Ts_shift"] = np.where(s.type == "hot", s.T_supply_C - dTmin / 2, s.T_supply_C + dTmin / 2)
    s["Tt_shift"] = np.where(s.type == "hot", s.T_target_C - dTmin / 2, s.T_target_C + dTmin / 2)
    bounds = sorted(set(s.Ts_shift) | set(s.Tt_shift), reverse=True)
    rows, cum = [], 0.0
    for hi, lo in zip(bounds[:-1], bounds[1:]):
        hot = s[(s.type == "hot") & (s.Ts_shift >= hi) & (s.Tt_shift <= lo)].CP_kW_per_K.sum()
        cold = s[(s.type == "cold") & (s.Tt_shift >= hi) & (s.Ts_shift <= lo)].CP_kW_per_K.sum()
        surplus = (hot - cold) * (hi - lo)
        cum += surplus
        rows.append(dict(T_high_shift=hi, T_low_shift=lo, sumCP_hot=hot, sumCP_cold=cold, surplus_kW=surplus, cascade_kW=cum))
    c = pd.DataFrame(rows)
    qh = max(0.0, -min(0.0, c.cascade_kW.min()))
    c["feasible_cascade_kW"] = c.cascade_kW + qh
    qc = qh + c.cascade_kW.iloc[-1]
    # pinch = boundary where feasible cascade is zero (take highest-temperature one)
    zero = c[np.isclose(c.feasible_cascade_kW, 0, atol=1e-6)]
    pinch_shift = zero.T_low_shift.iloc[0] if len(zero) else np.nan
    return qh, qc, pinch_shift + dTmin / 2, pinch_shift - dTmin / 2, c, bounds

def composite(s, kind):
    """Temperature-enthalpy points of hot or cold composite curve (real temperatures)."""
    sub = s[s.type == kind]
    T = sorted(set(sub.T_supply_C) | set(sub.T_target_C))
    H = [0.0]
    for lo, hi in zip(T[:-1], T[1:]):
        cp = sub[(sub[["T_supply_C", "T_target_C"]].min(axis=1) <= lo) & (sub[["T_supply_C", "T_target_C"]].max(axis=1) >= hi)].CP_kW_per_K.sum()
        H.append(H[-1] + cp * (hi - lo))
    return np.array(T), np.array(H)

def area_target(s, dTmin, U=0.5):
    """Simplified 'vertical heat transfer' area target (Townsend & Linnhoff 1984; Kemp 2007 ch.4)
    for the process-to-process recovery region only, uniform U (kW/m2K, SCENARIO).
    Returns (area_m2, recovered_kW)."""
    qh, qc, *_ = problem_table(s, dTmin)
    Th, Hh = composite(s, "hot")
    Tc, Hc = composite(s, "cold")
    Hc = Hc + qc                     # cold composite starts at H = Qc,min
    h0, h1 = qc, min(Hh[-1], Hc[-1])
    pts = sorted({h0, h1} | {h for h in Hh if h0 < h < h1} | {h for h in Hc if h0 < h < h1})
    def interp(h, H, T, side):
        # composite curves may contain vertical steps (temperature ranges without any stream);
        # take the left limit at the end of an interval and the right limit at its start
        i = np.searchsorted(H, h, side=side)
        i = min(max(i, 1), len(H) - 1)
        return T[i - 1] + (T[i] - T[i - 1]) * (h - H[i - 1]) / (H[i] - H[i - 1]) if H[i] > H[i - 1] else (T[i] if side == "right" else T[i - 1])
    th = lambda h, side: interp(h, np.asarray(Hh, float), np.asarray(Th, float), side)
    tc = lambda h, side: interp(h, np.asarray(Hc, float), np.asarray(Tc, float), side)
    A = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        d1, d2 = th(a, "right") - tc(a, "right"), th(b, "left") - tc(b, "left")
        d1, d2 = max(d1, 1e-6), max(d2, 1e-6)
        lmtd = d1 if abs(d1 - d2) < 1e-9 else (d1 - d2) / np.log(d1 / d2)
        A += (b - a) / (U * lmtd)
    return A, h1 - h0

if __name__ == "__main__":
    s = stream_df()
    s.to_csv(DATA / "pinch_streams_caseA.csv", index=False)
    dT = SCENARIO["dTmin_K"]
    qh, qc, ph, pc, casc, _ = problem_table(s, dT)
    casc.to_csv(DATA / "pinch_cascade_caseA.csv", index=False)
    hot_tot, cold_tot = s[s.type == "hot"].duty_kW.sum(), s[s.type == "cold"].duty_kW.sum()
    res = pd.DataFrame([
        ("dTmin", dT, "K", "Scenario assumption"),
        ("Total hot-stream duty (heat available)", hot_tot, "kW", "Calculated"),
        ("Total cold-stream duty (heat required)", cold_tot, "kW", "Calculated"),
        ("Baseline hot utility (no heat recovery assumed)", cold_tot, "kW", "Scenario baseline"),
        ("Baseline cold utility (no heat recovery assumed)", hot_tot, "kW", "Scenario baseline"),
        ("Minimum hot utility Qh,min", qh, "kW", "Calculated (PTA)"),
        ("Minimum cold utility Qc,min", qc, "kW", "Calculated (PTA)"),
        ("Maximum heat recovery", cold_tot - qh, "kW", "Calculated (PTA)"),
        ("Hot-utility saving vs baseline", (cold_tot - qh) / cold_tot, "fraction", "Calculated"),
        ("Pinch temperature, hot side", ph, "°C", "Calculated (PTA)"),
        ("Pinch temperature, cold side", pc, "°C", "Calculated (PTA)"),
        ("Energy balance check (Qc - Qh) - (hot - cold)", (qc - qh) - (hot_tot - cold_tot), "kW", "Must be 0"),
    ], columns=["result", "value", "unit", "status"])
    res.to_csv(DATA / "pinch_results_caseA.csv", index=False)
    sens = []
    for d in [2, 5, 10, 15, 20, 25, 30, 40]:
        a, b, p1, p2, *_ = problem_table(s, d)
        sens.append(dict(dTmin_K=d, Qh_min_kW=a, Qc_min_kW=b, heat_recovery_kW=cold_tot - a, pinch_hot_C=p1, pinch_cold_C=p2))
    pd.DataFrame(sens).to_csv(DATA / "pinch_dTmin_sensitivity.csv", index=False)
    print(s[["stream", "type", "T_supply_C", "T_target_C", "CP_kW_per_K", "duty_kW"]].to_string(index=False))
    print(res.to_string(index=False)); print(pd.DataFrame(sens).round(1).to_string(index=False))
