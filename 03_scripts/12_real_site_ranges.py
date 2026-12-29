"""
12_real_site_ranges.py - cost range, sizing variation and Monte Carlo simulation for the two real-site options
(supervisor feedback of 18.12.2026): Worlée source 6D30 (Case B) and the Karl Bucher boiler exhaust (Case E i).

Reported (PfA register): annual waste heat (MWh/a), peak load (kW), temperature.
Scenario assumptions (all varied here):
  installed cost per kW of recovery capacity  300 / 600 / 1,200 EUR/kW (base 600), plus 30 % engineering and contingency
  sizing of the recovery unit                  peak load (f = 1.0), 75 % of peak, 50 % of peak
  usable share of the registered heat          0.8 (Monte Carlo 0.6-0.9)
  gas price (10-100 TJ band)                   71.1 EUR/MWh (Monte Carlo 50-100)
Load profile (supervisor feedback, third review): the register gives only the annual heat and the peak load, not the
profile, so two profiles are evaluated:
  linear   load falls evenly from the peak to zero; a unit sized at f x peak captures 1 - (1 - f)^2 of the heat
           (f = 0.75 -> 93.75 %, f = 0.5 -> 75 %). Mean load = half the peak, i.e. twice the full-load hours of operation.
  onoff    the source runs either at the peak load or not at all; a unit sized at f x peak captures the share f.
           Pessimistic case: no load profile with the same peak and annual heat captures less at a given size.
For 6D30 the register states 24 h on five days a week (about 6,240 h/a). 331.351 MWh at 213 kW are 1,556 full-load
hours, i.e. 25 % of that time, whereas the linear curve implies about 3,111 h. A third profile ("peaky") therefore
spreads the heat of 6D30 over 6,240 h with load = peak x (1 - t/T)^m, m = T/FLH - 1; it is reported as a check only.
"""
import sys, pathlib, importlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from config import DATA, CHARTS, SCENARIO, compact
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    te = importlib.import_module("03_techno_economic")   # re-runs the base model silently (deterministic)

P_GAS, EF_GAS, EF_EL = te.P_BAND, te.EF_GAS, te.EF_EL
S = SCENARIO
i, n = S["interest_rate"], S["lifetime_years"]
ANN = sum(1 / (1 + i) ** t for t in range(1, n + 1))          # present-value factor of a 15-year annuity
SITES = {"Worlée 6D30": dict(mwh=331.351, kw=213.0, T=188),
         "Bucher boiler exhaust": dict(mwh=381.023, kw=930.0, T=168)}
COSTS = [300, 600, 1200]
SIZING = [(1.0, "peak load"), (0.75, "75 % of peak"), (0.5, "50 % of peak")]
PROFILES = ["linear", "onoff"]
T_OP = {"Worlée 6D30": 5 * 24 * 52}                          # h/a, register: 24 h on five days a week

def captured(f, profile="linear", m=None):
    """share of the annual heat captured by a unit sized at f x peak"""
    if profile == "linear": return 1 - (1 - f) ** 2
    if profile == "onoff": return f * 1.0
    return (m + 1) * f - m * f ** ((m + 1) / m)       # peaky: load = peak x (1 - t/T)^m

def evaluate(mwh, kw, cost, f, r=S["recovery_effectiveness"], gas=P_GAS, profile="linear", m=None):
    """returns capacity, fuel saved, CO2, CAPEX, net saving, payback, NPV (vectorised over numpy arrays)"""
    cap = f * r * kw                                   # kW of recovery capacity installed
    heat = r * mwh * captured(f, profile, m)           # MWh/a captured
    fuel = heat / S["boiler_efficiency"]
    aux = heat * S["pump_aux_elec_share"]
    capex = cap * cost * (1 + S["retrofit_allowance"])
    net = fuel * gas - aux * S["elec_price_eur_per_mwh"] - capex * S["maintenance_share_of_capex"]
    pb = np.where(net > 0, capex / np.where(net > 0, net, 1), np.inf)
    return dict(capacity_kW=cap, full_load_hours_of_unit=heat * 1000 / cap, fuel_saved_MWh=fuel, CO2_t=fuel * EF_GAS - aux * EF_EL,
                CAPEX_EUR=capex, net_saving_EUR=net, simple_payback_years=pb, NPV_EUR=-capex + net * ANN)

# ---------------------------------------------------------------- deterministic grid -----
G = []
for site, d in SITES.items():
    for prof in PROFILES + (["peaky"] if site in T_OP else []):
        m = T_OP[site] / (d["mwh"] * 1000 / d["kw"]) - 1 if prof == "peaky" else None
        for f, flabel in SIZING:
            for c in COSTS:
                G.append(dict(site=site, profile=prof, sizing=flabel, f=f, cost_EUR_per_kW=c, share_of_heat_captured=float(captured(f, prof, m)),
                              **{k: float(v) for k, v in evaluate(d["mwh"], d["kw"], c, f, profile=prof, m=m).items()}))
grid = pd.DataFrame(G)
grid.to_csv(DATA / "real_site_cost_sizing_grid.csv", index=False)

# ---------------------------------------------------------------- Monte Carlo -----
rng = np.random.default_rng(20261218)
N = 10_000
draws = dict(cost=rng.triangular(300, 600, 1200, N), f=rng.uniform(0.5, 1.0, N), r=rng.uniform(0.6, 0.9, N), gas=rng.triangular(50, P_GAS, 100, N))
M = []
q = lambda x, p: float(np.percentile(x, p))
for site, d in SITES.items():
    for prof in PROFILES + (["peaky"] if site in T_OP else []):          # same draws for every profile
        m = T_OP[site] / (d["mwh"] * 1000 / d["kw"]) - 1 if prof == "peaky" else None
        res = evaluate(d["mwh"], d["kw"], draws["cost"], draws["f"], draws["r"], draws["gas"], prof, m)
        pb = np.minimum(res["simple_payback_years"], 1e6)       # "never" (net saving <= 0) kept as a very large value
        row = dict(site=site, profile=prof, draws=N,
                   payback_P10=q(pb, 10), payback_P50=q(pb, 50), payback_P90=q(pb, 90),
                   share_payback_below_5_years=float((pb < 5).mean()), share_payback_below_10_years=float((pb < 10).mean()),
                   share_NPV_positive=float((res["NPV_EUR"] > 0).mean()),
                   NPV_P10=q(res["NPV_EUR"], 10), NPV_P50=q(res["NPV_EUR"], 50), NPV_P90=q(res["NPV_EUR"], 90),
                   CO2_P10=q(res["CO2_t"], 10), CO2_P50=q(res["CO2_t"], 50), CO2_P90=q(res["CO2_t"], 90))
        # break-even installed cost per kW for a 5-year payback (base values, sized for the peak and for half the peak)
        for f, lab in [(1.0, "peak"), (0.5, "half_peak")]:
            e = evaluate(d["mwh"], d["kw"], 1.0, f, profile=prof, m=m)      # CAPEX and O&M are linear in cost: solve capex = 5 x net
            gross = float(e["net_saving_EUR"] + e["CAPEX_EUR"] * S["maintenance_share_of_capex"])
            row[f"cost_for_5yr_payback_EUR_per_kW_{lab}"] = gross / (float(e["CAPEX_EUR"]) * (1 / 5 + S["maintenance_share_of_capex"]))
        M.append(row)
mc = pd.DataFrame(M)
for c in ["payback_P10", "payback_P50", "payback_P90"]:
    mc[c] = mc[c].where(mc[c] < 1e5, np.inf)              # inf = payback never reached
mc.to_csv(DATA / "real_site_monte_carlo.csv", index=False)

# ---------------------------------------------------------------- chart -----
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.titleweight": "bold", "axes.titlesize": 10, "legend.frameon": False, "axes.axisbelow": True})
COLC = {300: "#009E73", 600: "#0072B2", 1200: "#D55E00"}
fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
for ax, site in zip(axs, SITES):
    g = grid[(grid.site == site) & (grid.profile == "linear")]
    for j, (f, flabel) in enumerate(SIZING):
        for k, c in enumerate(COSTS):
            v = float(g[(g.f == f) & (g.cost_EUR_per_kW == c)].simple_payback_years.iloc[0])
            y = j + (k - 1) * 0.26
            ax.barh(y, min(v, 60), height=0.22, color=COLC[c], label=f"{c:,} EUR/kW" if j == 0 else None)
            ax.text(min(v, 60) + 0.6, y, f"{v:.1f}" if v < 60 else ("never" if not np.isfinite(v) or v > 1000 else f"{v:.0f}"), va="center", fontsize=6.5, color=MUTED, zorder=4, bbox=dict(fc="white", ec="none", pad=0.6))
    m, o = (mc[(mc.site == site) & (mc.profile == p)].iloc[0] for p in PROFILES)
    ax.axvspan(m.payback_P10, min(m.payback_P90, 60), color="#f2f1ee", zorder=0, lw=0)
    for v in (o.payback_P10, o.payback_P90):
        if v < 60: ax.axvline(v, color=MUTED, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.set_yticks(range(len(SIZING))); ax.set_yticklabels([s[1] for s in SIZING], fontsize=8); ax.invert_yaxis()
    ax.set_xlim(0, 68 if g.simple_payback_years.max() > 30 else 32); ax.grid(axis="y", visible=False)
    ax.set_xlabel("Simple payback (years)"); ax.set_title(f"{site} [Scenario]", loc="left", pad=16)
    rng_ = lambda x: f"{x.payback_P10:.1f}-" + (f"{x.payback_P90:.1f} years" if np.isfinite(x.payback_P90) else "never")
    ax.text(0.0, 1.02, f"Monte Carlo P10-P90: linear profile {rng_(m)}; on/off profile {rng_(o)}", transform=ax.transAxes, ha="left", va="bottom", fontsize=7, color=INK)
axs[0].legend(fontsize=7, loc="lower right", bbox_to_anchor=(1.0, 0.08))
name = "16_real_site_payback_ranges.png"
k = compact(fig, name, 0.9)
fig.text(0.01, 0.005, "Reported (PfA): annual waste heat and peak load. Scenario: installed cost per kW plus 30% engineering and contingency; usable share 0.8; gas 71.1 EUR/MWh; "
         "bars: linear load profile; with an on/off profile, every size has the payback of the peak-load bars. Monte Carlo P10-P90 (10,000 draws): shaded = linear, dashed lines = on/off. Bars above 60 years are cut at 60.",
         fontsize=6.5, color=MUTED, ha="left", va="bottom", wrap=True)
fig.tight_layout(rect=(0, 0.07 * k, 1, 1)); fig.savefig(CHARTS / name, dpi=200); plt.close(fig)

if __name__ == "__main__":
    pd.set_option("display.width", 220)
    print(grid[["site", "profile", "sizing", "cost_EUR_per_kW", "capacity_kW", "full_load_hours_of_unit", "fuel_saved_MWh", "CO2_t", "CAPEX_EUR", "net_saving_EUR", "simple_payback_years", "NPV_EUR"]].round(1).to_string(index=False))
    print(mc.T.to_string())
