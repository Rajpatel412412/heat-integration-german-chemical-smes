"""
05_build_workbook.py - builds German_Chemical_SME_Energy_Dataset_2015_2026.xlsx (13 sheets + SME Screening Addendum + Historical Data Recovery).

Conventions (legend on 'Company Overview'):
  blue font            = hard-coded input transcribed from a source or a scenario assumption
  black font           = formula
  green font           = formula linking to another sheet
  yellow fill          = key scenario assumption the user may change
  'Data quality' A/B/C = see Data Gaps and Limitations sheet
Recalculate with LibreOffice/Excel after building (openpyxl stores no cached values).
"""
import sys, pathlib, json, importlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd, numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.comments import Comment
from config import DATA, OUT, SCENARIO, UBA_ELEC_CO2_G_PER_KWH, EF_FUEL_T_PER_MWH_HI, DESTATIS_GAS_NONHH_CT, DESTATIS_GAS_10k_100kGJ_CT, DESTATIS_ELEC_NONHH_CT, BEHG_CO2_PRICE_EUR_T, HS_HI_RATIO_NATURAL_GAS
from data_entry import SOURCES
from recovery_entry import SOURCES_R
SOURCES = SOURCES + SOURCES_R  # register incl. sources added in the Historical Data Recovery task
pa = importlib.import_module("02_pinch_analysis")

FN = "Arial"
F = Font(name=FN, size=9); FB = Font(name=FN, size=9, bold=True)
FIN = Font(name=FN, size=9, color="0000FF"); FLINK = Font(name=FN, size=9, color="008000")
FH = Font(name=FN, size=9, bold=True, color="FFFFFF"); FT = Font(name=FN, size=13, bold=True); FN_ = Font(name=FN, size=8, italic=True, color="52514E")
HDR = PatternFill("solid", fgColor="1F3864"); YEL = PatternFill("solid", fgColor="FFFF00"); GRY = PatternFill("solid", fgColor="F2F2F2"); RED = PatternFill("solid", fgColor="FCE4D6")
WR = Alignment(wrap_text=True, vertical="top"); thin = Side(style="thin", color="BFBFBF")

long = pd.read_csv(DATA / "company_data_long.csv")
dv = pd.read_csv(DATA / "derived_values.csv")
panel = pd.read_csv(DATA / "annual_panel.csv")
src = pd.DataFrame(SOURCES, columns=["source_id", "title", "publisher", "pub_date", "url", "access_note", "source_type"])
SRC = src.set_index("source_id")

wb = Workbook()
def sheet(name, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = name
    ws.sheet_view.showGridLines = False
    return ws
def title(ws, text, sub=None):
    ws["A1"] = text; ws["A1"].font = FT
    if sub: ws["A2"] = sub; ws["A2"].font = FN_
def header(ws, row, cols, widths=None):
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=j, value=c); cell.font = FH; cell.fill = HDR; cell.alignment = Alignment(wrap_text=True, vertical="center")
    if widths:
        for j, w in enumerate(widths, 1): ws.column_dimensions[L(j)].width = w
    ws.freeze_panes = ws.cell(row=row + 1, column=1)
def put(ws, r, c, v, font=F, fmt=None, fill=None, wrap=False):
    cell = ws.cell(row=r, column=c, value=(None if (isinstance(v, float) and np.isnan(v)) else v))
    cell.font = font
    if fmt: cell.number_format = fmt
    if fill: cell.fill = fill
    if wrap: cell.alignment = WR
    return cell
META = ["Company", "Reporting year", "Indicator", "Data value", "Unit", "Reporting boundary", "Source title", "Source URL", "Publication date",
        "PDF page number or webpage section", "Data quality classification", "Data type", "Notes and assumptions"]
MW = [16, 9, 30, 13, 16, 40, 40, 40, 14, 22, 10, 22, 60]
def meta_row(ws, r, rec, extra=None):
    s = SRC.loc[rec["source_id"]] if rec["source_id"] in SRC.index else None
    vals = [rec["company"], int(rec["year"]), rec["indicator"], rec["value"], rec["unit"], rec["boundary"],
            s.title if s is not None else "", s.url if s is not None else "", s.pub_date if s is not None else "",
            f'{rec["source_id"]}: {rec["page"]}', rec["quality"], rec["data_type"], rec["notes"] if isinstance(rec["notes"], str) else ""]
    for j, v in enumerate(vals, 1):
        put(ws, r, j, v, font=FIN if j == 4 else F, fmt="#,##0.###" if j == 4 else None)
    return r

# =========================================================== 1 Company Overview
ws = sheet("Company Overview", first=True)
title(ws, "German chemical companies - energy, carbon and heat-integration dataset 2015-2026",
      "Research: Assessment of Energy Saving and Carbon Emission Reduction Opportunities in German Chemical SMEs Through Heat Integration (FOM Hochschule, M.Sc. Engineering & Management). Built 30.11.2026 from public sources only.")
legend = [("Legend", ""), ("Blue font", "Hard-coded input: value transcribed from a cited source, or a scenario assumption"), ("Black font", "Formula (same sheet)"),
          ("Green font", "Formula linking to another sheet"), ("Yellow fill", "Key scenario assumption - edit to test alternatives"),
          ("[Reported] / [Derived] / [Scenario]", "Reported = published value; Derived = researcher calculation from reported values; Scenario = assumption-based, NOT company data"),
          ("Data quality A/B/C", "A primary & boundary explicit; B primary but rounded/revised/partly unclear; C derived or weak boundary")]
for i, (a, b) in enumerate(legend):
    put(ws, 4 + i, 1, a, FB if i == 0 else F); put(ws, 4 + i, 2, b)
ws["A5"].font = FIN; ws["A7"].font = FLINK; ws["A8"].fill = YEL
r0 = 13
cols = ["Company", "Legal entity / site researched", "Activity (manufacturing?)", "Ownership / group context", "Size evidence", "EU SME status (see sheet 2)",
        "Earliest energy year", "Latest energy year", "Missing years in 2015-2025", "Reporting boundary & comparability", "Recommended role in study", "Key sources"]
header(ws, r0, cols, [18, 32, 30, 34, 34, 18, 10, 10, 18, 46, 36, 18])
ov = [
 ("Worlée-Chemie", "Worlée-Chemie GmbH (HQ Hamburg; plants Lauenburg & Lübeck; Lauenburg operated with Worlée-Chemie GmbH & Co. KG since mid-2017)",
  "Manufacturer of binders/resins (acrylic, alkyd, polyester), additives; raw-material trading; cosmetics ingredients", "Family company (founded 1851); trading + production",
  "299 employees (31.12.2023); 334 (2018); turnover EUR 126-138 m (2016-18)", "Not SME (headcount & turnover exceed)", 2016, 2023, "2015; 2024-2025 (no newer KPI supplement found)",
  "Company-level, 3 German sites; GRI 302-1; fuels incl. car fuels and solvent residues (HLMG); natural gas not separable; production not published (derivable from intensity)",
  "MID-SIZED COMPARATOR: longitudinal energy & carbon trend; actual waste-heat data (PfA) -> Case B", "S01-S04, S23"),
 ("Pulcra Chemicals", "Pulcra Chemicals GmbH, Geretsried", "Manufacturer of specialty chemicals for fibre, textile and leather industries", "Holding: Fashion Chemicals GmbH & Co. KG; group with 16 facilities",
  "approx. 900 employees worldwide, approx. 190 at Geretsried", "Not SME (linked group >250)", None, None, "All years - no public energy/GHG data found",
  "Only EnEfG waste-heat entry (1 potential) and qualitative certificates (ISO 50001, EcoVadis)", "APPENDIX: data-gap example only", "S21-S23"),
 ("Follmann Chemie", "Follmann Chemie GmbH, Minden production site (group parent of Follmann GmbH & Co. KG and Triflex GmbH & Co. KG)",
  "Manufacturer of printing inks, adhesives, microcapsules, coatings; construction chemicals (Triflex)", "Family-owned group; production also Andover (UK, Sealock)",
  "942 employees (group, 2024 avg); EUR 252.1 m (2024); >500 at Minden", "Not SME (headcount & turnover exceed)", 2015, 2025, "none (2018 rounded to 0.1 GWh)",
  "Minden site; two series: (A) sustainability reports 2015-2022 purchased energy excl. vehicles; (B) DNK 2021-2025 incl. vehicles and CHP detail; gas on Hs basis in DNK",
  "MID-SIZED COMPARATOR: longest series (11 years), separate natural gas, CHP/steam/absorption-chiller description", "S05-S13, S32"),
 ("Dr. Weigert", "Chemische Fabrik Dr. Weigert GmbH & Co. KG, Hamburg (production & R&D site)", "Manufacturer of cleaning & disinfection agents; dosing equipment",
  "Independent family company; 9 European sales subsidiaries", "250-499 employees (DNK size band, 2023)", "Not SME (headcount >=250)", 2022, 2023, "2015-2021, 2024-2025",
  "German company/Hamburg site; diesel excluded from company 'total'; Scope 1 2023 inconsistent with fuel data", "APPENDIX (not SME, short series)", "S14-S17"),
 ("KAPP-Chemie", "KAPP-CHEMIE GmbH & Co. KG, Miehlen (part of STOCKMEIER Group since 2007)", "Manufacturer of flexographic inks/glues for tissue, textile auxiliaries, toll manufacturing",
  "Linked enterprise of STOCKMEIER Holding SE (2,390 employees, EUR 1.87 bn)", "87 employees; EUR 38.5 m turnover (FY 2024/25)", "Not SME (linked to large group); SME-scale as stand-alone entity",
  2024, 2024, "2015-2023, 2025", "Entity-level VSME data, fiscal year Mar-Feb; tonnage = goods handled, not production", "SME-SCALE CASE (caveat: linked to STOCKMEIER); single fiscal year", "S18-S20"),
 ("Oemeta Chemische Werke", "Oemeta Chemische Werke GmbH, Uetersen (German parent; foreign subsidiaries not covered)", "Manufacturer of water-miscible metalworking fluids, cutting & grinding oils (NACE 20.59)",
  "Family-owned (4th generation); subsidiaries abroad (e.g. Poland, North America)", "124.9 FTE / 133 headcount; turnover EUR 38.46 m; balance sheet EUR 30.49 m (2025)", "SME (verified at entity level)",
  2022, 2025, "2015-2021 (Scope 1/2 only 2019)", "VSME 2023-2025 (electricity+gas+oil, vehicles excl.); DNK 2022-2024 uses another boundary (incl. vehicles) - not spliced",
  "CORE SME CASE: verified SME, steam boiler + gas CHP + PV + heat pumps (2025) -> Case D ex-post heat-pump evaluation", "S33-S34"),
 ("Karl Bucher", "Chemische Fabrik Karl Bucher GmbH, Waldstetten (single site)", "Manufacturer of organosilicon compounds, Grignards, fine chemicals (campaign/batch production)",
  "100% family-owned, single site", "approx. 130 employees; turnover approx. EUR 60 m (2021)", "SME status not verified (turnover > EUR 50 m; balance sheet not public)",
  2019, 2021, "2015-2018, 2022-2025", "Site; energy & CO2 only as bar charts (read off, quality C); waste heat heats approx. 30% of non-production area",
  "SME-SCALE CASE: batch chemistry similar to Case A; registered boiler-exhaust waste heat -> Case E", "S23, S35-S36"),
]
for i, row in enumerate(ov, r0 + 1):
    for j, v in enumerate(row, 1):
        put(ws, i, j, v, FIN if j in (7, 8) else F, wrap=True)
put(ws, r0 + len(ov) + 2, 1, "Case set after SME re-screening (30.11.2026): core SME = Oemeta; SME-scale = Karl Bucher, KAPP-Chemie; mid-sized comparators = Follmann, Worlée; appendix = Dr. Weigert, Pulcra. No single year is covered by all cases: Follmann overlaps with every case (Worlée 2016-23, Bucher 2019-21, Oemeta 2023-25, KAPP 2024). Analysis is within-case plus pairwise comparison with Follmann.", FB)
put(ws, r0 + len(ov) + 3, 1, "Period convention: 2015-2019 pre-COVID baseline; 2020-2022 COVID & energy-market disruption; 2023-2025 recent operating period; 2026 supplementary (waste-heat register status 01.10.2026, web pages accessed 30.11.2026).", F)

# =========================================================== 2 SME Eligibility
ws = sheet("SME Eligibility Assessment")
title(ws, "EU SME test - Commission Recommendation 2003/361/EC (S29)", "Medium-sized: staff headcount < 250 AND (turnover <= EUR 50 m OR balance-sheet total <= EUR 43 m). Data of linked enterprises (>50% control) are added in full; partner enterprises (25-50%) pro rata. Balance sheets were not found in public sources consulted (Unternehmensregister not accessed).")
put(ws, 4, 1, "Threshold headcount (<)", F); put(ws, 4, 2, 250, FIN); put(ws, 5, 1, "Threshold turnover (<=, EUR m)", F); put(ws, 5, 2, 50, FIN); put(ws, 6, 1, "Threshold balance sheet (<=, EUR m)", F); put(ws, 6, 2, 43, FIN)
hdr = ["Company", "Entity assessed", "Year of size data", "Entity headcount", "Entity turnover (EUR m)", "Linked/partner enterprises", "Group headcount used", "Group turnover used (EUR m)",
       "Balance sheet (EUR m)", "Headcount test", "Financial test", "SME result (formula)", "Evidence / source", "Researcher comment"]
header(ws, 8, hdr, [16, 30, 9, 11, 11, 34, 11, 11, 10, 12, 14, 26, 34, 50])
sme = [
 ("Worlée-Chemie", "Worlée-Chemie GmbH", 2023, 299, None, "Worlée group entities not assessed (not needed: entity alone exceeds)", 299, 126, None, "S04 p.5 (headcount 2023); S01 p.7 (turnover 2018: EUR 126 m)", "Exceeds on headcount alone; latest published turnover (2018) also > EUR 50 m."),
 ("Pulcra Chemicals", "Pulcra Chemicals GmbH", 2026, 190, None, "Holding Fashion Chemicals GmbH & Co. KG; 16 facilities worldwide", 900, None, None, "S21 (approx. 190 DE / approx. 900 group)", "Group headcount (linked) > 250 -> not SME, irrespective of turnover."),
 ("Follmann Chemie", "Follmann Chemie GmbH (group parent)", 2024, None, None, "Follmann GmbH & Co. KG, Triflex GmbH & Co. KG, Sealock Ltd, sales companies", 942, 252.1, None, "S10 general information", "Entity-level figures classified confidential by the company (S11); group clearly > thresholds."),
 ("Dr. Weigert", "Chemische Fabrik Dr. Weigert GmbH & Co. KG", 2023, 250, None, "9 sales subsidiaries (consolidated)", 250, None, None, "S15 (DNK size band 250-499); lower bound used", "Lower bound of band already reaches 250 -> fails headcount test. Derived turnover approx. EUR 104 m (indicative, see Production sheet)."),
 ("KAPP-Chemie", "KAPP-CHEMIE GmbH & Co. KG", 2024, 87, 38.529, "Linked: STOCKMEIER Group (part of group since 2007)", 2390, 1874.138, None, "S18 Appendix 1; S20 p.3", "Stand-alone entity would qualify as medium-sized, but linked-enterprise rule aggregates STOCKMEIER group -> not SME."),
 ("Oemeta Chemische Werke", "Oemeta Chemische Werke GmbH", 2025, 124.9, 38.464622, "Foreign subsidiaries (e.g. Oemeta Polska, Oemeta North America) - not aggregated in VSME report", 124.9, 38.464622, 30.493102, "S33 PDF p.6 (FTE = annual work units)", "Passes all tests at entity level. To confirm: add staff/turnover of >50%-owned foreign subsidiaries."),
 ("Karl Bucher", "Chemische Fabrik Karl Bucher GmbH", 2021, 130, 60, "None (100% family-owned, single site)", 130, 60, None, "S35 p.2; S36 p.3", "Headcount passes; turnover EUR 60 m fails; SME only if balance-sheet total <= EUR 43 m (Unternehmensregister)."),
]
for i, rw in enumerate(sme, 9):
    for j, v in enumerate(rw[:9], 1):
        put(ws, i, j, v, FIN if j in (3, 4, 5, 7, 8, 9) else F, fmt="#,##0.0##" if j in (5, 8, 9) else None, wrap=j in (2, 6))
    put(ws, i, 10, f'=IF(G{i}="","not verified",IF(G{i}<$B$4,"pass","fail"))')
    put(ws, i, 11, f'=IF(AND(H{i}="",I{i}=""),"not verified",IF(OR(AND(H{i}<>"",H{i}<=$B$5),AND(I{i}<>"",I{i}<=$B$6)),"pass",IF(I{i}="","turnover fails; balance sheet unknown","fail")))')
    put(ws, i, 12, f'=IF(J{i}="fail","Not SME",IF(AND(J{i}="pass",K{i}="pass"),"SME (verified)","SME status not verified"))', FB)
    put(ws, i, 13, rw[9], wrap=True); put(ws, i, 14, rw[10], wrap=True)
put(ws, 9 + len(sme) + 1, 1, "Result: none of the five original candidates is an SME. After re-screening (sheet 'SME Screening Addendum'), Oemeta is the core SME case (verified at entity level); Karl Bucher (unverified) and KAPP-Chemie (linked) are SME-scale cases; Follmann and Worlée are mid-sized comparators.", FB)

# =========================================================== 3 Historical Energy Data
ws = sheet("Historical Energy Data")
title(ws, "All transcribed energy records (long format) with standardised MWh [Reported unless stated]", "Superseded first-publication values are kept and flagged in 'Data type'. Column N converts to MWh by formula.")
header(ws, 4, META + ["Standardised value (MWh)"], MW + [14])
energy_inds = ("fuel", "electricity", "purchased_heat", "heat_consumption", "total_energy", "natural_gas", "heating_oil", "lpg", "wood", "vehicle", "diesel", "group_total_energy", "energy_savings")
e = long[long.indicator.str.startswith(energy_inds) & long.value.notna()].sort_values(["company", "indicator", "year"])
r = 5
HE_ROW = {}
for _, rec in e.iterrows():
    meta_row(ws, r, rec)
    u = rec["unit"]
    if u.startswith("kWh"): f = f"=D{r}/1000"
    elif u == "GJ": f = f"=D{r}/3.6"
    elif u.startswith("GWh"): f = f"=D{r}*1000"
    elif u.startswith("MWh"): f = f"=D{r}"
    elif u == "litre": f = ""
    else: f = ""
    put(ws, r, 14, f, fmt="#,##0.0")
    HE_ROW[(rec["company"], int(rec["year"]), rec["indicator"], rec["data_type"])] = r
    r += 1
ws.auto_filter.ref = f"A4:N{r - 1}"
def he(company, year, ind):
    return HE_ROW.get((company, year, ind, "Reported")) or HE_ROW.get((company, year, ind, "Reported (rounded)")) or HE_ROW.get((company, year, ind, "Derived (read from bar chart)"))

# =========================================================== 4 Electricity & Fuel Consumption
ws = sheet("Electricity & Fuel Consumption")
title(ws, "Annual panel - electricity vs. fuels (MWh), shares by formula", "Green = linked to 'Historical Energy Data'. Follmann 2023-2025 rows use the DNK series minus company vehicles to approximate the 2015-2022 boundary.")
hd = ["Company", "Reporting year", "Electricity purchased (MWh)", "Natural gas (MWh)", "Other fuels (MWh)", "Fuels total (MWh)", "Purchased heat (MWh)", "Total energy (MWh)",
      "Electricity share", "Fuel share", "Natural-gas share", "Renewable electricity (MWh)", "Renewable share of electricity", "Reporting boundary", "Source", "Data quality", "Notes"]
header(ws, 4, hd, [16, 9, 13, 13, 13, 13, 12, 13, 10, 10, 10, 13, 11, 40, 16, 8, 50])
EF_ROW = {}
r = 5
def link(comp, yr, ind):
    k = he(comp, yr, ind); return f"='Historical Energy Data'!N{k}" if k else None
for _, p in panel.iterrows():
    c, y = p.company, int(p.year)
    put(ws, r, 1, c); put(ws, r, 2, y)
    if c == "Worlée-Chemie":
        put(ws, r, 3, link(c, y, "electricity"), FLINK); put(ws, r, 4, "n/a - not reported separately")
        put(ws, r, 6, link(c, y, "fuel_nonrenewable"), FLINK); put(ws, r, 7, link(c, y, "purchased_heat"), FLINK)
        put(ws, r, 12, f"=C{r}" if y >= 2017 else None); src_s, q, note = "S01-S04", "A", "Fuels = gas+oil+LPG+car fuels+HLMG; renewable = 'predominantly' green power from 2017 (upper bound)"
        put(ws, r, 8, f"=C{r}+F{r}+G{r}")
    elif c == "Follmann Chemie" and y <= 2022:
        put(ws, r, 3, link(c, y, "electricity_purchased"), FLINK); put(ws, r, 4, link(c, y, "natural_gas"), FLINK)
        put(ws, r, 5, f"={link(c, y, 'heating_oil_diesel')[1:]}+{link(c, y, 'lpg')[1:]}", FLINK); put(ws, r, 6, f"=D{r}+E{r}"); put(ws, r, 7, 0, FIN)
        put(ws, r, 8, link(c, y, "total_energy_reported"), FLINK); put(ws, r, 12, f"=C{r}" if y >= 2022 else 0, F if y >= 2022 else FIN)
        src_s, q, note = "S05-S09", "A" if y != 2018 else "B", "Purchased energy, Minden; CHP self-generated electricity excluded (gas input counted)"
    elif c == "Follmann Chemie":
        put(ws, r, 3, link(c, y, "electricity_purchased|DNK"), FLINK); put(ws, r, 4, link(c, y, "natural_gas|DNK"), FLINK)
        put(ws, r, 5, f"={link(c, y, 'heating_oil_diesel|DNK')[1:]}+{link(c, y, 'lpg|DNK')[1:]}", FLINK); put(ws, r, 6, f"=D{r}+E{r}"); put(ws, r, 7, 0, FIN)
        put(ws, r, 8, f"={link(c, y, 'total_energy_reported|DNK')[1:]}-{link(c, y, 'vehicle_fuels|DNK')[1:]}", FLINK); put(ws, r, 12, f"=C{r}")
        src_s, q, note = "S10-S11", "B", "Spliced: DNK total minus vehicle fuels; gas on Hs basis; PV/fed-in included in total"
    elif c == "Dr. Weigert":
        put(ws, r, 3, link(c, y, "electricity"), FLINK); put(ws, r, 4, link(c, y, "natural_gas"), FLINK)
        gj = 6262.08 if y == 2022 else 6296.22
        put(ws, r, 5, f"={gj}/3.6", FIN); put(ws, r, 6, f"=D{r}+E{r}"); put(ws, r, 7, 0, FIN); put(ws, r, 8, f"=C{r}+F{r}"); put(ws, r, 12, f"=C{r}")
        src_s, q, note = "S14-S15", "B", "Other fuels = diesel (company-stated GJ/3.6); company total excludes diesel"
    elif c == "Oemeta Chemische Werke":
        put(ws, r, 3, link(c, y, "electricity|VSME"), FLINK); put(ws, r, 4, link(c, y, "natural_gas|VSME"), FLINK); put(ws, r, 5, link(c, y, "heating_oil_diesel|VSME"), FLINK)
        put(ws, r, 6, f"=D{r}+E{r}"); put(ws, r, 7, 0, FIN); put(ws, r, 8, link(c, y, "total_energy_reported|VSME"), FLINK); put(ws, r, 12, link(c, y, "electricity_renewable|VSME"), FLINK)
        src_s, q, note = "S33", "A", "VSME boundary: electricity + gas + oil; vehicle fuels (approx. 0.6-0.8 GWh) excluded; renewable = purchased green power (rest incl. own CHP/PV)"
    elif c == "Karl Bucher":
        put(ws, r, 3, link(c, y, "electricity"), FLINK); put(ws, r, 4, link(c, y, "natural_gas"), FLINK)
        put(ws, r, 8, link(c, y, "total_energy_reported"), FLINK); put(ws, r, 5, f"=H{r}-C{r}-D{r}"); put(ws, r, 6, f"=D{r}+E{r}"); put(ws, r, 7, 0, FIN)
        put(ws, r, 12, {2019: 0, 2020: f"=C{r}*2/12", 2021: f"=C{r}"}[y], FIN if y == 2019 else F)
        src_s, q, note = "S35", "C", "ALL VALUES READ FROM BAR CHART (approx. +/-0.3 GWh); other fuels = residual (heating oil, diesel); green power from autumn 2020 (2/12 assumed)"
    else:
        put(ws, r, 3, link(c, y, "electricity"), FLINK); put(ws, r, 4, link(c, y, "natural_gas"), FLINK)
        put(ws, r, 5, f"={link(c, y, 'lpg')[1:]}+{link(c, y, 'wood_pellets')[1:]}+{link(c, y, 'vehicle_fuels')[1:]}", FLINK); put(ws, r, 6, f"=D{r}+E{r}")
        put(ws, r, 7, 0, FIN); put(ws, r, 8, link(c, y, "total_energy_reported"), FLINK); put(ws, r, 12, f"=C{r}")
        src_s, q, note = "S18", "A", "Other fuels = LPG 17 + wood pellets 832 + vehicle fuels 366; FY Mar 2024-Feb 2025"
    put(ws, r, 9, f"=IFERROR(C{r}/H{r},\"\")", fmt="0.0%"); put(ws, r, 10, f"=IFERROR(F{r}/H{r},\"\")", fmt="0.0%")
    put(ws, r, 11, f"=IFERROR(D{r}/H{r},\"n/a\")", fmt="0.0%"); put(ws, r, 13, f"=IFERROR(L{r}/C{r},\"\")", fmt="0.0%")
    for j in (3, 4, 5, 6, 7, 8, 12): ws.cell(row=r, column=j).number_format = "#,##0"
    put(ws, r, 14, p.boundary, wrap=True); put(ws, r, 15, src_s); put(ws, r, 16, q); put(ws, r, 17, note, wrap=True)
    EF_ROW[(c, y)] = r; r += 1
r += 1
put(ws, r, 1, "Trend metrics by period (formula; within-company only)", FB); r += 1
for j, h in enumerate(["Company", "Metric", "Value", "Unit", "Formula basis"], 1):
    cc = ws.cell(row=r, column=j, value=h); cc.font = FH; cc.fill = HDR
r += 1
TR = []
def trend(comp, y0, y1, lab):
    a, b = EF_ROW[(comp, y0)], EF_ROW[(comp, y1)]
    TR.append((comp, f"Total energy change {y0}-{y1}", f"=H{b}/H{a}-1", "%", f"H{b}/H{a}-1"))
    TR.append((comp, f"CAGR total energy {y0}-{y1}", f"=(H{b}/H{a})^(1/({y1}-{y0}))-1", "%/a", "compound annual growth"))
trend("Worlée-Chemie", 2016, 2019, "pre"); trend("Worlée-Chemie", 2019, 2022, "covid"); trend("Worlée-Chemie", 2016, 2023, "all")
trend("Follmann Chemie", 2015, 2019, "pre"); trend("Follmann Chemie", 2019, 2022, "covid"); trend("Follmann Chemie", 2022, 2025, "recent"); trend("Follmann Chemie", 2015, 2025, "all")
for comp, lab in [("Worlée-Chemie", "Mean total energy 2016-2019 (pre-COVID)"), ("Follmann Chemie", "Mean total energy 2015-2019 (pre-COVID)")]:
    y0 = 2016 if comp.startswith("W") else 2015
    TR.append((comp, lab, f"=AVERAGE(H{EF_ROW[(comp, y0)]}:H{EF_ROW[(comp, 2019)]})", "MWh", "AVERAGE"))
    TR.append((comp, "Mean total energy 2020-2022 (COVID/energy crisis)", f"=AVERAGE(H{EF_ROW[(comp, 2020)]}:H{EF_ROW[(comp, 2022)]})", "MWh", "AVERAGE"))
TR.append(("Worlée-Chemie", "Mean total energy 2023 (recent; single year)", f"=H{EF_ROW[('Worlée-Chemie', 2023)]}", "MWh", "single value"))
TR.append(("Follmann Chemie", "Mean total energy 2023-2025 (recent)", f"=AVERAGE(H{EF_ROW[('Follmann Chemie', 2023)]}:H{EF_ROW[('Follmann Chemie', 2025)]})", "MWh", "AVERAGE (spliced series)"))
for t in TR:
    for j, v in enumerate(t, 1):
        put(ws, r, j, v, fmt=("0.0%" if t[3].startswith("%") else "#,##0") if j == 3 else None)
    r += 1

# =========================================================== 5 Production and Energy Intensity
ws = sheet("Production and Energy Intensity")
title(ws, "Production volume and energy intensity", "No candidate publishes an annual production series. Production below is DERIVED by formula from published intensity KPIs and must be cited as such.")
hd = ["Company", "Reporting year", "Energy / emissions basis", "Basis value", "Basis unit", "Published KPI", "KPI unit", "Derived production (t)", "Energy intensity (kWh/kg) [formula]",
      "Data type", "Source", "Data quality", "Notes"]
header(ws, 4, hd, [16, 9, 26, 12, 10, 10, 18, 14, 12, 24, 14, 8, 60])
r = 5
for y in range(2016, 2024):
    k = EF_ROW[("Worlée-Chemie", y)]
    kpi = long[(long.company == "Worlée-Chemie") & (long.year == y) & (long.indicator == "energy_intensity_reported")].value.iloc[0]
    vals = ["Worlée-Chemie", y, "Total energy (MWh)", f"='Electricity & Fuel Consumption'!H{k}", "MWh", kpi, "kWh/kg product", f"=D{r}*1000/F{r}/1000", f"=D{r}*1000/(H{r}*1000)",
            "Derived (production) / Reported (KPI)", "S01-S04", "C", "Production back-calculated; KPI printed to 3 decimals"]
    for j, v in enumerate(vals, 1): put(ws, r, j, v, FLINK if j == 4 else (FIN if j == 6 else F), fmt="#,##0.000" if j in (6, 9) else ("#,##0" if j in (4, 8) else None))
    r += 1
for y in [2018, 2019, 2020, 2021, 2022]:
    co2 = long[(long.company == "Follmann Chemie") & (long.year == y) & (long.indicator == "co2_total_reported") & (long.data_type == "Reported")].value.iloc[0]
    kpi = long[(long.company == "Follmann Chemie") & (long.year == y) & (long.indicator == "co2_per_t_product_reported")].value.iloc[0]
    k = EF_ROW[("Follmann Chemie", y)]
    vals = ["Follmann Chemie", y, "CO2 total (t), Scope 1+2", co2, "t CO2", kpi, "t CO2 per t product", f"=D{r}/F{r}", f"='Electricity & Fuel Consumption'!H{k}*1000/(H{r}*1000)",
            "Derived (production) / Reported (KPI)", "S06-S09", "C", "KPI basis changed in 2018 (new construction-chemicals plant); values differ from group '>60,000 t'"]
    for j, v in enumerate(vals, 1): put(ws, r, j, v, FIN if j in (4, 6) else (FLINK if j == 9 else F), fmt="#,##0.000" if j in (6, 9) else ("#,##0" if j in (4, 8) else None))
    r += 1
k = EF_ROW[("Dr. Weigert", 2022)]
vals = ["Dr. Weigert", 2022, "Electricity (MWh)", f"='Electricity & Fuel Consumption'!C{k}", "MWh", 0.063, "MWh electricity per t (2022 baseline)", f"=D{r}/F{r}",
        f"='Electricity & Fuel Consumption'!H{k}*1000/(H{r}*1000)", "Derived", "S14 + S16 p.7", "C", "Rounded KPI (+/-0.8%); indicative only"]
for j, v in enumerate(vals, 1): put(ws, r, j, v, FLINK if j in (4, 9) else (FIN if j == 6 else F), fmt="#,##0.000" if j in (6, 9) else ("#,##0" if j in (4, 8) else None))
r += 1
vals = ["KAPP-Chemie", 2024, "Total energy (MWh)", 2766, "MWh", 115, "kWh per t HANDLED (reported)", "n/a", "n/a", "Reported", "S18", "B", "Tonnage handled 24,128 t is not production; intensity not comparable"]
for j, v in enumerate(vals, 1): put(ws, r, j, v, FIN if j in (4, 6) else F)
r += 2
put(ws, r, 1, "Follmann published production figures: 52,400 t (2013, Follmann Chemie GmbH, S32 p.4); 60,000 t target reached 2017 (S05 p.20); >60,000 t group (2020, 2022; S07, S09). Dr. Weigert derived turnover 2022: approx. EUR 104 m (= 28,551.64 t CO2e / 0.274 t per TEUR; S14, S16) - indicative.", F)

# =========================================================== 6 Carbon Emissions
ws = sheet("Carbon Emissions")
title(ws, "GHG emissions - reported values, emission factors and recalculations", "Location-based Scope 2 is recalculated by formula = electricity x UBA grid factor of the same year (table at right).")
# factor table
put(ws, 4, 16, "UBA CO2 factor German electricity mix (g/kWh) - S25 Table 2", FB)
put(ws, 5, 16, "Year", FB); put(ws, 5, 17, "g CO2/kWh", FB); put(ws, 5, 18, "g CO2e/kWh incl. upstream", FB)
from config import UBA_ELEC_GHG_UPSTREAM_G_PER_KWH as UP
for i, (y, g) in enumerate(UBA_ELEC_CO2_G_PER_KWH.items(), 6):
    put(ws, i, 16, y); put(ws, i, 17, g, FIN); put(ws, i, 18, UP[y], FIN)
ws.cell(row=15, column=17).comment = Comment("2024 provisional, 2025 estimate (UBA).", "researcher")
put(ws, 18, 16, "Fuel factors (t CO2/MWh, Hi) - S26 KfW/BAFA", FB)
for i, (k, v) in enumerate(EF_FUEL_T_PER_MWH_HI.items(), 19):
    put(ws, i, 16, k); put(ws, i, 17, v, FIN)
put(ws, 26, 16, "UBA natural gas (g/kWh fuel), S25 Tab.4"); put(ws, 26, 17, 202, FIN)
put(ws, 27, 16, "Hs/Hi ratio natural gas (conversion convention)"); put(ws, 27, 17, HS_HI_RATIO_NATURAL_GAS, FIN)
put(ws, 29, 16, "BEHG CO2 price (EUR/t) - S31", FB)
for i, (y, v) in enumerate(BEHG_CO2_PRICE_EUR_T.items(), 30):
    put(ws, i, 16, y); put(ws, i, 17, v, FIN)
ws.cell(row=35, column=17).comment = Comment("2026: auction corridor 55-65 EUR/t; 60 = midpoint (assumption).", "researcher")
hd = ["Company", "Reporting year", "Scope 1 reported (t CO2e)", "Scope 2 reported (t CO2e)", "Scope 1+2 (t)", "Electricity purchased (MWh)", "UBA factor (g/kWh)",
      "Scope 2 location-based [Derived] (t)", "Fuels total (MWh)", "Implied Scope-1 factor = Scope 1 / fuels [Derived] (t/MWh)", "Scope 3 (t CO2e)", "Boundary / method", "Source", "Quality"]
header(ws, 4, hd, [16, 9, 12, 12, 11, 12, 10, 13, 12, 12, 12, 44, 12, 8])
r = 5
CE_ROW = {}
for _, p in panel.iterrows():
    c, y = p.company, int(p.year); k = EF_ROW[(c, y)]
    put(ws, r, 1, c); put(ws, r, 2, y)
    s1 = p.scope1_t; s2 = p.scope2_t
    put(ws, r, 3, None if np.isnan(s1) else round(float(s1), 2), FIN, "#,##0"); put(ws, r, 4, None if np.isnan(s2) else round(float(s2), 2), FIN, "#,##0.0")
    put(ws, r, 5, f'=IF(C{r}="","",C{r}+D{r})', fmt="#,##0")
    put(ws, r, 6, f"='Electricity & Fuel Consumption'!C{k}", FLINK, "#,##0")
    put(ws, r, 7, f"=IFERROR(INDEX($Q$6:$Q$16,MATCH(B{r},$P$6:$P$16,0)),\"\")")
    put(ws, r, 8, f'=IFERROR(F{r}*G{r}/1000,"")', fmt="#,##0")
    put(ws, r, 9, f"='Electricity & Fuel Consumption'!F{k}", FLINK, "#,##0")
    put(ws, r, 10, f'=IF(C{r}="","",IFERROR(C{r}/I{r},""))', fmt="0.000")
    note = {"Worlée-Chemie": "Company (3 sites); all fuels; ZuV 2012 factors; implied factor = mixed fuels", "Follmann Chemie": "Minden; Scope 1 = gas+oil+LPG (vehicles excluded); implied factor uses all Scope 1 / gas",
            "Dr. Weigert": "Hamburg; Scope 1 incl. diesel vehicles; GLOBAL CLIMATE/ecoinvent", "KAPP-Chemie": "Entity; Scope 2 reported location-based",
            "Oemeta Chemische Werke": "Uetersen; Scope 1 incl. vehicles (implied factor overstated); 2019 base 408/115 t (S33 p.11)", "Karl Bucher": "Read from bar chart (S35 p.12); Scope 1 = gas + oil"}[c]
    put(ws, r, 12, note, wrap=True); put(ws, r, 13, {"Worlée-Chemie": "S01-S04", "Follmann Chemie": "S06-S11", "Dr. Weigert": "S14-S15", "KAPP-Chemie": "S18", "Oemeta Chemische Werke": "S33", "Karl Bucher": "S35"}[c])
    put(ws, r, 14, "C" if c == "Karl Bucher" else ("A" if c != "Dr. Weigert" or y == 2022 else "B"))
    if c == "Dr. Weigert": put(ws, r, 11, 28551.64 - 1121.45 if y == 2022 else 26900.01 - 1898.57, FIN, "#,##0")
    if c == "KAPP-Chemie": put(ws, r, 11, 13512, FIN, "#,##0")
    CE_ROW[(c, y)] = r; r += 1
r += 1
put(ws, r, 1, "Follmann methodological break check (gas factor)", FB); r += 1
for j, h in enumerate(["Year", "Series", "Gas (MWh)", "Scope 1 gas (t)", "Implied factor (t/MWh)", "x Hs/Hi", "Comment"], 1):
    cc = ws.cell(row=r, column=j, value=h); cc.font = FH; cc.fill = HDR
r += 1
for y, ser, gas, sg in [(2021, "Report 2022 (S09)", 22500, 4581), (2021, "DNK (S10)", 22630, 4132), (2022, "Report 2022 (S09)", 21118, 4266), (2022, "DNK (S10)", 20836, 3848), (2025, "DNK (S11)", 19205, 3497)]:
    for j, v in enumerate([y, ser, gas, sg], 1): put(ws, r, j, v, FIN if j > 2 else F, "#,##0" if j > 2 else None)
    put(ws, r, 5, f"=D{r}/C{r}", fmt="0.000"); put(ws, r, 6, f"=E{r}*$Q$27", fmt="0.000")
    put(ws, r, 7, "approx. 0.20 = Hi-based factor applied (reports)" if "Report" in ser else "approx. 0.18 = Hs basis (Brennwert) -> same physical factor once converted")
    r += 1
put(ws, r + 1, 1, "Scope 3 in column K for Dr. Weigert = total Scope 1-3 minus Scope 1 (Scope 2 = 0). Worlée and Follmann do not publish Scope 3 in the sources used.", FN_)

# =========================================================== 7 Waste Heat & Recovery Projects
ws = sheet("Waste Heat & Recovery Projects")
title(ws, "Waste-heat sources and heat-recovery projects", "Part A: statutory EnEfG §17 entries (BfEE Plattform für Abwärme, S23) - ACTUAL site-reported data. Part B: qualitative/partly quantified projects from company publications.")
hd = ["Company", "Reporting year", "Waste-heat source (PfA name)", "Annual heat (kWh/a)", "Max. thermal capacity (kW)", "Avg. temperature (°C)", "Full-load hours [formula]", "Annual heat (MWh/a) [formula]",
      "Reporting boundary", "Source title", "Source URL", "Publication date", "Row / section", "Data quality", "Notes and assumptions"]
header(ws, 4, hd, [14, 8, 22, 12, 11, 10, 11, 11, 32, 30, 30, 12, 14, 8, 60])
r = 5
WH_ROW = {}
for c, nm, kwh, kw, t, row, q, note in [
    ("Worlée-Chemie", "6D30", 331351, 213, 188, 23902, "A", "Band >=110 °C; 24 h/day, no weekend; '5 Tage 24 Std'; regulation not retrofittable"),
    ("Worlée-Chemie", "6T30", 677437, 83, 131, 23903, "A", "Band >=110 °C; 7 d x 24 h; not retrofittable; 'plant to be replaced in coming years'"),
    ("Worlée-Chemie", "6L10CN04", 457448, 56, 90, 23904, "A", "Compressor heat recovery; 90-110 °C; 7 d x 24 h; retrofittable; no third-party capacity if used fully on site"),
    ("Pulcra Chemicals", "Warmwasser von 5 Abgängen", 1200000, 150, 150, 17784, "B", "6 h/day, 260 d/a, no weekend; cooling water approx. 30,000 m3/a turned into 150 °C hot water; INCONSISTENT: 150 kW x 1,560 h = 234 MWh, not 1,200 MWh")]:
    vals = [c, 2026, nm, kwh, kw, t, f"=D{r}/E{r}", f"=D{r}/1000", "Worlée-Chemie GmbH & Co. KG, Werk Lauenburg" if c.startswith("W") else "Pulcra Chemicals GmbH, Geretsried",
            SRC.loc["S23"].title, SRC.loc["S23"].url, SRC.loc["S23"].pub_date, f"S23 Excel row {row}", q, note]
    for j, v in enumerate(vals, 1): put(ws, r, j, v, FIN if j in (4, 5, 6) else F, fmt="#,##0" if j in (4, 5, 6, 7, 8) else None, wrap=j == 15)
    WH_ROW[nm] = r; r += 1
put(ws, r, 1, "Total Worlée Lauenburg (MWh/a)", FB); put(ws, r, 8, f"=SUM(H5:H7)", FB, "#,##0"); put(ws, r, 9, "vs. Worlée fuels 2023 (MWh):"); put(ws, r, 10, f"='Electricity & Fuel Consumption'!F{EF_ROW[('Worlée-Chemie', 2023)]}", FLINK, "#,##0")
put(ws, r, 11, f"=H{r}/J{r}", fmt="0.0%"); put(ws, r, 12, "share of 2023 fuel use"); WH_TOT = r
r += 2
put(ws, r, 1, "Part B - reported projects and process-level descriptions", FB); r += 1
hd2 = ["Company", "Year", "Project / equipment", "Quantified value", "Unit", "Technology", "Status", "", "Reporting boundary", "Source", "Page", "", "", "Quality", "Description (as reported)"]
for j, h in enumerate(hd2, 1):
    cc = ws.cell(row=r, column=j, value=h); cc.font = FH; cc.fill = HDR
r += 1
proj = [
 ("Follmann Chemie", 2014, "Energy station: 2 gas CHP + 5-pass steam boiler + absorption chiller + heat & cold storage", 3500, "kg/h steam (max)", "CHP exhaust-heat boiler; engine jacket heat to hot water; absorption cooling", "Operating since Dec 2014", "Minden", "S12; S13", "web; pp.1-2", "B",
  "CHP-1 357 kWel / 529 kWth (eta 89.8%); CHP-2 240 kWel / 370 kWth (eta 91.1%); 2 of 5 boiler passes fed by CHP exhaust; peak steam 2,500 kg/h; peak electricity 1.8 MW; absorption chiller cools exothermic polymerisation reactors; vendor claims -40% CO2"),
 ("Follmann Chemie", 2022, "Back-up oil-fired steam boiler added to energy station", None, "", "Security of supply", "Installed 2022", "Minden", "S09", "p.23", "A", "Pure back-up for gas outage; could cover full production steam demand"),
 ("Follmann Chemie", 2025, "Replacement of gas heating by heat pump", 211.0, "MWh/a gas (expected)", "Heat pump", "Implemented 2025", "Minden", "S11", "GRI SRS-302-4", "B", "Part of 340.8 MWh expected savings 2025"),
 ("Follmann Chemie", 2022, "Technology & knowledge centre with PV and heat pumps", None, "", "PV + heat pump", "Opened May 2022", "Minden", "S09", "p.23", "A", "Investment approx. EUR 15 m for the building complex (CHEManager 13.10.2020) - not an energy-only investment"),
 ("Worlée-Chemie", 2018, "Thermal oxidiser producing process heat from residues; insulation; heat recovery; efficient drives", None, "", "Thermal oxidation + heat recovery", "Operating", "Lauenburg/Lübeck", "S01", "p.21", "A", "No quantities published"),
 ("Worlée-Chemie", 2017, "Biogas plant supplies process heat to Lauenburg", 1837.546, "MWh (2021 peak)", "Purchased renewable process heat", "Operating; technical problems 2017-2019", "Lauenburg", "S01-S04", "p.38 / p.2-3", "A", "0 MWh in 2019, 1,838 MWh in 2021, 917 MWh in 2023"),
 ("Dr. Weigert", 2024, "Heat recovery in laboratory ventilation exhaust", None, "", "Air-to-air heat recovery", "Implemented", "Hamburg", "S16", "p.8", "B", "Lab-wing electricity use cut by more than half (no MWh)"),
 ("KAPP-Chemie", 2021, "New combined heat and power system", None, "", "CHP", "Newly constructed (c.2021)", "Miehlen", "S19", "PDF p.7", "B", "No capacity data; wood pellets 832 MWh in FY24/25 suggest biomass heat"),
 ("Pulcra Chemicals", 2023, "ISO 50001 energy management certificate (18.12.2023)", None, "", "Energy management", "Certified", "Geretsried", "S22", "certificates list", "B", "No energy data published"),
]
for pr in proj:
    vals = [pr[0], pr[1], pr[2], pr[3], pr[4], pr[5], pr[6], "", pr[7], pr[8], pr[9], "", "", pr[10], pr[11]]
    for j, v in enumerate(vals, 1): put(ws, r, j, v, FIN if j == 4 else F, wrap=j in (3, 6, 15))
    r += 1
put(ws, r + 1, 1, "Not in the waste-heat register (status 01.10.2026): Follmann Chemie (Minden), KAPP-Chemie (Miehlen), Dr. Weigert (Hamburg). Absence is not evidence of no waste heat (de-minimis thresholds, exemptions, non-compliance or naming).", FN_)

# =========================================================== 8 Process Stream Data
ws = sheet("Process Stream Data")
title(ws, "Process stream data - CASE A, ILLUSTRATIVE literature-based batch resin/adhesive plant  [Scenario - NOT company data]",
      "No candidate company publishes hot/cold stream data. All values below are researcher assumptions (time-average model, Kemp 2007). Duties by formula.")
for c in range(1, 12): ws.cell(row=2, column=c).fill = RED
hd = ["Stream", "Type", "Supply temperature Ts (°C)", "Target temperature Tt (°C)", "CP (kW/K)", "Heat duty (kW) [formula]", "Description", "Basis for assumption", "Data status"]
header(ws, 4, hd, [8, 7, 12, 12, 9, 12, 50, 55, 32])
s = pa.stream_df()
for i, rw in enumerate(s.itertuples(), 5):
    vals = [rw.stream, rw.type, rw.T_supply_C, rw.T_target_C, rw.CP_kW_per_K, f"=E{i}*ABS(C{i}-D{i})", rw.description, rw.basis, rw.data_status]
    for j, v in enumerate(vals, 1): put(ws, i, j, v, FIN if j in (3, 4, 5) else F, fmt="#,##0.0" if j in (5, 6) else None, wrap=j in (7, 8))
NS = len(s); SE = 4 + NS
put(ws, SE + 2, 1, "Total hot duty (kW)"); put(ws, SE + 2, 6, f'=SUMIF(B5:B{SE},"hot",F5:F{SE})', FB, "#,##0")
put(ws, SE + 3, 1, "Total cold duty (kW)"); put(ws, SE + 3, 6, f'=SUMIF(B5:B{SE},"cold",F5:F{SE})', FB, "#,##0")
put(ws, SE + 5, 1, "What real company data would be needed: P&IDs / heat & mass balances per batch, reactor jacket/coil temperatures, batch schedules (Gantt), steam & cooling-water metering by consumer, flue-gas temperatures & flows, compressor load profiles. None is published by the candidates.", FN_)

# =========================================================== 9 Pinch Analysis
ws = sheet("Pinch Analysis")
title(ws, "Pinch analysis - Problem Table Algorithm (Linnhoff & Hindmarsh 1983), formula-driven  [Scenario]", "Change ΔTmin in B4; shifted temperatures, interval table, cascade, utility targets and pinch update automatically.")
put(ws, 4, 1, "ΔTmin (K)", FB); put(ws, 4, 2, SCENARIO["dTmin_K"], FIN, fill=YEL)
ws["B4"].comment = Comment("Scenario assumption; typical 10-20 K for liquid streams (Kemp 2007).", "researcher")
hd = ["Stream", "Type", "Ts (°C)", "Tt (°C)", "CP (kW/K)", "Duty (kW)", "Ts shifted (°C)", "Tt shifted (°C)"]
header(ws, 6, hd, [10, 9, 9, 9, 9, 10, 11, 11])
ws.freeze_panes = None
for i in range(NS):
    rr, sr = 7 + i, 5 + i
    for j, col in enumerate("ABCDEF", 1): put(ws, rr, j, f"='Process Stream Data'!{col}{sr}", FLINK, "#,##0.0" if j > 2 else None)
    put(ws, rr, 7, f'=IF(B{rr}="hot",C{rr}-$B$4/2,C{rr}+$B$4/2)', fmt="0.0"); put(ws, rr, 8, f'=IF(B{rr}="hot",D{rr}-$B$4/2,D{rr}+$B$4/2)', fmt="0.0")
SL, SH = 7, 6 + NS
NI = 2 * NS - 1
I0 = SH + 4
for j, h in enumerate(["Interval k", "T high (shifted)", "T low (shifted)", "ΣCP hot (kW/K)", "ΣCP cold (kW/K)", "Surplus (+) / deficit (-) (kW)", "Cascade from 0 (kW)", "Feasible cascade (kW)", "Pinch flag (T low)"], 1):
    cc = ws.cell(row=I0 - 1, column=j, value=h); cc.font = FH; cc.fill = HDR; cc.alignment = Alignment(wrap_text=True)
rng = f"$G${SL}:$H${SH}"
for k in range(1, NI + 1):
    rr = I0 + k - 1
    put(ws, rr, 1, k); put(ws, rr, 2, f"=LARGE({rng},A{rr})", fmt="0.0"); put(ws, rr, 3, f"=LARGE({rng},A{rr}+1)", fmt="0.0")
    put(ws, rr, 4, f'=SUMPRODUCT(($B${SL}:$B${SH}="hot")*($G${SL}:$G${SH}>=B{rr})*($H${SL}:$H${SH}<=C{rr})*$E${SL}:$E${SH})', fmt="0.00")
    put(ws, rr, 5, f'=SUMPRODUCT(($B${SL}:$B${SH}="cold")*($H${SL}:$H${SH}>=B{rr})*($G${SL}:$G${SH}<=C{rr})*$E${SL}:$E${SH})', fmt="0.00")
    put(ws, rr, 6, f"=(D{rr}-E{rr})*(B{rr}-C{rr})", fmt="#,##0.0")
    put(ws, rr, 7, f"=F{rr}" if k == 1 else f"=G{rr - 1}+F{rr}", fmt="#,##0.0")
    put(ws, rr, 8, f"=G{rr}+$B${I0 + NI + 2}", fmt="#,##0.0")
    put(ws, rr, 9, f'=IF(AND(ABS(H{rr})<0.001,B{rr}>C{rr}),C{rr},"")', fmt="0.0")
IE = I0 + NI - 1
R = I0 + NI + 1
put(ws, R, 1, "RESULTS", FB)
res = [("Minimum hot utility Qh,min (kW)", f"=MAX(0,-MIN(0,MIN(G{I0}:G{IE})))"), ("Minimum cold utility Qc,min (kW)", f"=B{R + 1}+G{IE}"),
       ("Pinch, shifted temperature (°C)", f'=IF(COUNT(I{I0}:I{IE})=0,"threshold - no pinch",MAX(I{I0}:I{IE}))'),
       ("Pinch, hot-stream temperature (°C)", f'=IFERROR(B{R + 3}+$B$4/2,"")'), ("Pinch, cold-stream temperature (°C)", f'=IFERROR(B{R + 3}-$B$4/2,"")'),
       ("Total hot duty (kW)", f'=SUMIF(B{SL}:B{SH},"hot",F{SL}:F{SH})'), ("Total cold duty (kW)", f'=SUMIF(B{SL}:B{SH},"cold",F{SL}:F{SH})'),
       ("Maximum heat recovery (kW)", f"=B{R + 7}-B{R + 1}"), ("Hot-utility saving vs. no-recovery baseline", f"=B{R + 8}/B{R + 7}"),
       ("Energy-balance check (must be 0)", f"=(B{R + 2}-B{R + 1})-(B{R + 6}-B{R + 7})")]
for i, (a, f) in enumerate(res, 1):
    put(ws, R + i, 1, a); put(ws, R + i, 2, f, FB, "0.0%" if "saving" in a else "#,##0.0")
PIN = {"qh": f"'Pinch Analysis'!B{R + 1}", "qc": f"'Pinch Analysis'!B{R + 2}", "rec": f"'Pinch Analysis'!B{R + 8}", "cold": f"'Pinch Analysis'!B{R + 7}"}
ws.column_dimensions["A"].width = 38
put(ws, R + 12, 1, "Interpretation: above the pinch only the high-temperature resin heating (C5) needs external heat (thermal oil/steam); below the pinch there is a heat surplus that must go to cooling water or a heat pump. Batch timing means the time-average target requires heat storage or time-slice analysis (Kemp 2007, ch. 8). Composite curves: 04_outputs/charts/08_composite_curves_ILLUSTRATIVE.png", FN_)
dts = pd.read_csv(DATA / "pinch_dTmin_sensitivity.csv")
put(ws, R + 14, 1, "ΔTmin sweep (computed by 03_scripts/02_pinch_analysis.py)", FB)
for j, h in enumerate(dts.columns, 1):
    cc = ws.cell(row=R + 15, column=j, value=h); cc.font = FH; cc.fill = HDR
for i, rw in enumerate(dts.itertuples(index=False), R + 16):
    for j, v in enumerate(rw, 1): put(ws, i, j, float(v), FIN, "#,##0.0")

# =========================================================== 10 Techno-Economic Assessment
ws = sheet("Techno-Economic Assessment")
title(ws, "Techno-economic assessment  [Scenario unless stated]", "Annual energy cost saving = energy saved x energy price; Simple payback = CAPEX / annual net savings; CO2 reduction = energy saved x emission factor.")
header(ws, 4, ["Input", "Value", "Unit", "Status", "Source / justification"], [44, 14, 14, 18, 80])
ws.freeze_panes = None
inputs = [
 ("Gas price (national non-household average 2024-H1 to 2025-H2)", f"=AVERAGE({','.join(str(v) for v in [6.04, 6.35, 6.75, 6.18])})*10", "EUR/MWh", "Reported (Destatis) - averaged", "S27: 6.04 / 6.35 / 6.75 / 6.18 ct/kWh, excl. VAT & recoverable taxes; includes BEHG CO2 cost pass-through"),
 ("Gas price, band 10,000-100,000 GJ/a (2023-H2 to 2024-H2)", f"=AVERAGE(7.42,6.78,7.13)*10", "EUR/MWh", "Reported (Destatis) - averaged", "S27; band matches Worlée/Follmann fuel volume (approx. 60-70 TJ/a)"),
 ("Electricity price (non-household average 2024-H1 to 2025-H2)", "=AVERAGE(19.73,20.55,19.33,19.22)*10", "EUR/MWh", "Reported (Destatis) - averaged", "S27"),
 ("Natural gas emission factor", "='Carbon Emissions'!Q19", "t CO2/MWh (Hi)", "Reported (KfW/BAFA)", "S26"),
 ("Electricity emission factor 2024 (UBA, provisional)", "='Carbon Emissions'!Q15", "g CO2/kWh", "Reported (UBA)", "S25"),
 ("BEHG CO2 price 2025", "='Carbon Emissions'!Q34", "EUR/t", "Reported (law)", "S31 - informational: already embedded in gas price"),
 ("Boiler efficiency (Hi basis)", SCENARIO["boiler_efficiency"], "-", "Scenario", "Typical modern gas boiler; replace with measured value"),
 ("Operating hours", SCENARIO["operating_hours"], "h/a", "Scenario", "3-shift, 5-day batch operation"),
 ("Recovery effectiveness (share of pinch target realised)", SCENARIO["recovery_effectiveness"], "-", "Scenario", "Batch scheduling, storage and retrofit constraints"),
 ("Fixed CAPEX (piping, storage, controls)", SCENARIO["capex_fixed_eur_per_kw"], "EUR/kW recovered", "Scenario", "Replace with vendor quotations"),
 ("Installed heat-exchanger cost", SCENARIO["hx_cost_eur_per_m2_installed"], "EUR/m2", "Scenario", "Purchased approx. 1,500 EUR/m2 x installation factor 2.5 (assumption)"),
 ("All-in CAPEX for Case B (no stream data)", SCENARIO["capex_eur_per_kw_recovered"], "EUR/kW recovered", "Scenario", "Assumption"),
 ("Annual O&M as share of CAPEX", SCENARIO["maintenance_share_of_capex"], "-", "Scenario", "Assumption"),
 ("Auxiliary electricity per MWh heat recovered", SCENARIO["pump_aux_elec_share"], "MWh/MWh", "Scenario", "Pumps/fans; assumption"),
 ("Overall heat-transfer coefficient U", SCENARIO["U_kW_per_m2K"], "kW/m2K", "Scenario", "Used in area target (script)"),
 ("Interest rate", SCENARIO["interest_rate"], "-", "Scenario", "Annualisation"),
 ("Lifetime", SCENARIO["lifetime_years"], "years", "Scenario", "Annualisation"),
 ("Gas price, band 1,000-10,000 GJ/a (2024-H1 to 2025-H2)", "=AVERAGE(8.16,8.63,8.59,8.6)*10", "EUR/MWh", "Reported (Destatis) - averaged", "S27: PD24_375, PD25_123, PD25_354, PD26_111; matches Oemeta and KAPP gas volumes (2-5 TJ/a)"),
 ("Retrofit allowance for engineering and contingency", SCENARIO["retrofit_allowance"], "share of installed cost", "Scenario", "Added after supervisor review; cost-estimation method after Towler & Sinnott (2022)"),
]
for i, (a, v, u, st, so) in enumerate(inputs, 5):
    isf = isinstance(v, str) and v.startswith("='")
    put(ws, i, 1, a); c = put(ws, i, 2, v, FLINK if isf else (FIN if not (isinstance(v, str)) else F), "#,##0.00##")
    if st == "Scenario": c.fill = YEL
    put(ws, i, 3, u); put(ws, i, 4, st); put(ws, i, 5, so, wrap=True)
IN = {k: f"$B${5 + i}" for i, k in enumerate(["gas", "gasband", "el", "efg", "efe", "co2p", "eta", "hrs", "eff", "fix", "hx", "capkw", "om", "aux", "U", "i", "n", "gassmall", "allow"])}
r = 5 + len(inputs) + 1
put(ws, r, 1, "CASE A - illustrative plant (pinch targets from 'Pinch Analysis')", FB); r += 1
areaA, _ = pa.area_target(s, SCENARIO["dTmin_K"], SCENARIO["U_kW_per_m2K"])
A0 = r
rowsA = [
 ("Theoretical heat recovery target (kW)", f"={PIN['rec']}", "kW"),
 ("Area target at ΔTmin (m2) - computed by script for ΔTmin = Pinch!B4 = 10 K", round(areaA, 2), "m2"),
 ("Recovered heat realised (kW)", f"=B{A0}*{IN['eff']}", "kW"),
 ("Heat-exchanger area installed (m2)", f"=B{A0 + 1}*{IN['eff']}", "m2"),
 ("Heat recovered (MWh/a)", f"=B{A0 + 2}*{IN['hrs']}/1000", "MWh/a"),
 ("Fuel (gas) saved (MWh/a, Hi)", f"=B{A0 + 4}/{IN['eta']}", "MWh/a"),
 ("Auxiliary electricity (MWh/a)", f"=B{A0 + 4}*{IN['aux']}", "MWh/a"),
 ("CO2 reduction (t/a)", f"=B{A0 + 5}*{IN['efg']}-B{A0 + 6}*{IN['efe']}/1000", "t CO2/a"),
 ("Annual energy cost saving (EUR/a)", f"=B{A0 + 5}*{IN['gas']}-B{A0 + 6}*{IN['el']}", "EUR/a"),
 ("CAPEX incl. engineering and contingency (EUR)", f"=(B{A0 + 2}*{IN['fix']}+B{A0 + 3}*{IN['hx']})*(1+{IN['allow']})", "EUR"),
 ("Annual maintenance / O&M (EUR/a)", f"=B{A0 + 9}*{IN['om']}", "EUR/a"),
 ("Annual net savings (EUR/a)", f"=B{A0 + 8}-B{A0 + 10}", "EUR/a"),
 ("Simple payback (years)", f'=IF(B{A0 + 11}>0,B{A0 + 9}/B{A0 + 11},"n/a")', "years"),
 ("Annualised CAPEX (CRF) (EUR/a)", f"=B{A0 + 9}*{IN['i']}*(1+{IN['i']})^{IN['n']}/((1+{IN['i']})^{IN['n']}-1)", "EUR/a"),
 ("Embedded CO2-price component of gas saving (info, EUR/a)", f"=B{A0 + 5}*{IN['efg']}*{IN['co2p']}", "EUR/a"),
]
for i, (a, f, u) in enumerate(rowsA):
    put(ws, A0 + i, 1, a); put(ws, A0 + i, 2, f, FLINK if "Pinch" in str(f) else (FIN if not isinstance(f, str) else F), "#,##0.00" if "payback" in a else "#,##0"); put(ws, A0 + i, 3, u)
TE_A = {"pb": f"B{A0 + 12}", "rec": A0, "area": A0 + 1}
r = A0 + len(rowsA) + 1
put(ws, r, 1, "CASE B - Worlée Lauenburg reported waste-heat sources (quantities ACTUAL; utilisation & costs SCENARIO)", FB); r += 1
hb = ["Source", "Reported heat (MWh/a)", "Reported max. kW", "Avg. T (°C)", "Usable heat (MWh/a)", "Gas saved (MWh/a)", "CO2 reduction gas basis (t/a)", "CO2 reduction oil basis (t/a)",
      "Cost saving (EUR/a)", "CAPEX (EUR)", "Net saving (EUR/a)", "Simple payback (a)", "Register status (S23)"]
CB_STATUS = {"6D30": "Available: unused, 5 d x 24 h", "6T30": "Not counted: plant to be replaced", "6L10CN04": "Not counted: already used on site"}
for j, h in enumerate(hb, 1):
    cc = ws.cell(row=r, column=j, value=h); cc.font = FH; cc.fill = HDR; cc.alignment = Alignment(wrap_text=True)
for j in range(6, 13): ws.column_dimensions[L(j)].width = 13
r += 1; B0 = r
for nm in ["6D30", "6T30", "6L10CN04"]:
    w = WH_ROW[nm]
    vals = [nm, f"='Waste Heat & Recovery Projects'!H{w}", f"='Waste Heat & Recovery Projects'!E{w}", f"='Waste Heat & Recovery Projects'!F{w}",
            f"=B{r}*{IN['eff']}", f"=E{r}/{IN['eta']}", f"=F{r}*{IN['efg']}-E{r}*{IN['aux']}*{IN['efe']}/1000", f"=F{r}*'Carbon Emissions'!$Q$21-E{r}*{IN['aux']}*{IN['efe']}/1000",
            f"=F{r}*{IN['gasband']}-E{r}*{IN['aux']}*{IN['el']}", f"=C{r}*{IN['eff']}*{IN['capkw']}*(1+{IN['allow']})", f"=I{r}-J{r}*{IN['om']}", f'=IF(K{r}>0,J{r}/K{r},"n/a")',
            CB_STATUS[nm]]
    for j, v in enumerate(vals, 1): put(ws, r, j, v, FLINK if (isinstance(v, str) and "!" in v) else F, "0.0" if j == 12 else "#,##0")
    r += 1
put(ws, r, 1, "Total (gross register potential)", FB)
for j in range(2, 12):
    if j == 4: continue
    put(ws, r, j, f"=SUM({L(j)}{B0}:{L(j)}{r - 1})", FB, "#,##0")
put(ws, r, 12, f"=J{r}/K{r}", FB, "0.0"); TE_B = r
r += 1
put(ws, r, 1, "Available today (6D30 only)", FB)
for j in range(2, 13):
    if j == 4: continue
    put(ws, r, j, f"={L(j)}{B0}", FB, "0.0" if j == 12 else "#,##0")
r += 1
put(ws, r, 1, "Case B assumes an on-site heat sink at least ΔTmin below each source temperature is available whenever the source runs (not verified). Register notes (S23): 6T30 is scheduled for replacement and 6L10CN04 is already used on site, so only 6D30 (approx. 1,556 full-load hours) is counted as available today.", FN_)
r += 2
put(ws, r, 1, "CASE C - rebuilt case set: hypothetical saving shares on ACTUAL reported gas/fuel baselines, Destatis band prices", FB); r += 1
hc = ["Company", "Role", "Baseline year", "Baseline (MWh)", "Calorific basis", "Baseline Hi (MWh)", "Annual gas (TJ)", "Gas price used (EUR/MWh)", "Saving share",
      "Fuel saved (MWh/a)", "CO2 reduction (t/a)", "Cost saving (EUR/a)", "Max. CAPEX for 3-yr payback (EUR)", "Status"]
for j, h in enumerate(hc, 1):
    cc = ws.cell(row=r, column=j, value=h); cc.font = FH; cc.fill = HDR; cc.alignment = Alignment(wrap_text=True)
r += 1
from config import CASE_ROLES
for comp, yr, colx, basis in [("Oemeta Chemische Werke", 2025, "D", "Hi (assumed)"), ("Karl Bucher", 2021, "D", "Hi (assumed; chart reading)"), ("KAPP-Chemie", 2024, "D", "Hi (assumed)"),
                              ("Follmann Chemie", 2025, "D", "Hs"), ("Worlée-Chemie", 2023, "F", "Hi")]:
    k = EF_ROW[(comp, yr)]
    for pct in (0.05, 0.10, 0.15):
        vals = [comp, CASE_ROLES[comp], yr, f"='Electricity & Fuel Consumption'!{colx}{k}", basis, f"=IF(E{r}=\"Hs\",D{r}/'Carbon Emissions'!$Q$27,D{r})", f"=F{r}*3.6/1000",
                f"=IF(G{r}<10,{IN['gassmall']},{IN['gasband']})", pct, f"=F{r}*I{r}", f"=J{r}*{IN['efg']}", f"=J{r}*H{r}", f"=3*L{r}",
                "Scenario on actual baseline" + (" (quality C baseline)" if comp == "Karl Bucher" else "")]
        for j, v in enumerate(vals, 1):
            put(ws, r, j, v, FLINK if j == 4 else (FIN if j == 9 else F), "0%" if j == 9 else ("0.0" if j == 7 else "#,##0"))
        ws.cell(row=r, column=9).fill = YEL
        r += 1
r += 1
put(ws, r, 1, "CASE D - Oemeta: ex-post evaluation of heat pumps installed 2025 (REPORTED energy change 2024 -> 2025; derived CO2/cost)", FB); r += 1
OE = {y: EF_ROW[("Oemeta Chemische Werke", y)] for y in (2024, 2025)}
D0 = r
rowsD = [("Natural gas 2024 (MWh)", f"='Electricity & Fuel Consumption'!D{OE[2024]}"), ("Natural gas 2025 (MWh)", f"='Electricity & Fuel Consumption'!D{OE[2025]}"),
         ("Change in natural gas (MWh)", f"=B{D0 + 1}-B{D0}"), ("Electricity 2024 (MWh)", f"='Electricity & Fuel Consumption'!C{OE[2024]}"),
         ("Electricity 2025 (MWh)", f"='Electricity & Fuel Consumption'!C{OE[2025]}"), ("Change in electricity (MWh)", f"=B{D0 + 4}-B{D0 + 3}"),
         ("Apparent heat displaced per MWh extra electricity (NOT a COP)", f"=-B{D0 + 2}*{IN['eta']}/B{D0 + 5}"),
         ("CO2 change from gas (t)", f"=B{D0 + 2}*{IN['efg']}"), ("CO2 change from electricity, location-based 2025 (t)", f"=B{D0 + 5}*'Carbon Emissions'!Q16/1000"),
         ("Net CO2 change, location-based (t)", f"=B{D0 + 7}+B{D0 + 8}"), ("Net CO2 change, market-based (green power) (t)", f"=B{D0 + 7}"),
         ("Reported Scope 1 change 2024 -> 2025 (t, incl. vehicles)", -53), ("Energy cost change (EUR/a)", f"=B{D0 + 2}*{IN['gassmall']}+B{D0 + 5}*{IN['el']}")]
for i, (a, f) in enumerate(rowsD):
    put(ws, D0 + i, 1, a); put(ws, D0 + i, 2, f, FLINK if "!" in str(f) else (FIN if not isinstance(f, str) else F), "0.00" if "NOT a COP" in a else "#,##0.0")
r = D0 + len(rowsD)
put(ws, r, 1, "Caveat: year-on-year difference, not weather- or production-corrected; heat-pump capacity, COP and CAPEX not published (S33 p.10).", FN_); r += 2
put(ws, r, 1, "CASE E - Karl Bucher: registered boiler-exhaust waste heat (PfA row 3458, ACTUAL) and reported gas-saving project (S35 p.9)", FB); r += 1
E0 = r
rowsE = [("Reported waste heat 'Heizung 11' (MWh/a)", 381.023), ("Max. thermal capacity (kW)", 930), ("Average temperature (°C)", 168),
         ("Full-load hours", f"=B{E0}*1000/B{E0 + 1}"), ("Usable heat (MWh/a)", f"=B{E0}*{IN['eff']}"), ("Gas saved (MWh/a)", f"=B{E0 + 4}/{IN['eta']}"),
         ("CO2 reduction (t/a)", f"=B{E0 + 5}*{IN['efg']}-B{E0 + 4}*{IN['aux']}*{IN['efe']}/1000"), ("Gross cost saving (EUR/a)", f"=B{E0 + 5}*{IN['gasband']}-B{E0 + 4}*{IN['aux']}*{IN['el']}"),
         ("CAPEX at all-in EUR/kW incl. engineering and contingency (EUR)", f"=B{E0 + 1}*{IN['eff']}*{IN['capkw']}*(1+{IN['allow']})"), ("Net saving (EUR/a)", f"=B{E0 + 7}-B{E0 + 8}*{IN['om']}"),
         ("Simple payback (years)", f'=IF(B{E0 + 9}>0,B{E0 + 8}/B{E0 + 9},"n/a")'), ("Break-even CAPEX for 3-year payback (EUR)", f"=3*B{E0 + 7}"),
         ("Reported project gas saving (MWh/a, company estimate)", 420), ("CO2 reduction of reported project (t/a)", f"=B{E0 + 12}*{IN['efg']}"),
         ("Cost saving of reported project (EUR/a)", f"=B{E0 + 12}*{IN['gasband']}"), ("Break-even CAPEX, 3-year payback (EUR)", f"=3*B{E0 + 14}"), ("Break-even CAPEX, 5-year payback (EUR)", f"=5*B{E0 + 14}")]
for i, (a, f) in enumerate(rowsE):
    put(ws, E0 + i, 1, a); put(ws, E0 + i, 2, f, FIN if not isinstance(f, str) else F, "0.0" if "payback (years)" in a else "#,##0")
r = E0 + len(rowsE)
put(ws, r, 1, "Low full-load hours (approx. 410 h/a) make per-kW CAPEX uneconomic; a boiler-integrated economiser priced per unit could differ. Quantities reported; utilisation, prices and costs are SCENARIO.", FN_)

# =========================================================== 11 Sensitivity Analysis
ws = sheet("Sensitivity Analysis")
title(ws, "Sensitivity analysis - Case A (one-at-a-time)  [Scenario]", "Each row overrides ONE parameter; all others reference the base inputs on 'Techno-Economic Assessment'. Payback, CO2 and savings are live formulas.")
TE = "'Techno-Economic Assessment'!"
hs = ["Parameter varied", "Value", "Gas price (EUR/MWh)", "Fixed CAPEX (EUR/kW)", "HX cost (EUR/m2)", "Operating hours (h/a)", "Boiler efficiency", "Recovery effectiveness",
      "Gas EF (t/MWh)", "Recovery target (kW)", "Area target (m2)", "Recovered (kW)", "Gas saved (MWh/a)", "CO2 reduction (t/a)", "Net saving (EUR/a)", "CAPEX (EUR)", "Simple payback (a)"]
header(ws, 4, hs, [26, 9] + [11] * 15)
base_refs = {"gas": TE + IN["gas"], "fix": TE + IN["fix"], "hx": TE + IN["hx"], "hrs": TE + IN["hrs"], "eta": TE + IN["eta"], "eff": TE + IN["eff"], "efg": TE + IN["efg"],
             "rec": f"{TE}$B${TE_A['rec']}", "area": f"{TE}$B${TE_A['area']}"}
order = ["gas", "fix", "hx", "hrs", "eta", "eff", "efg", "rec", "area"]
sweep = [("Base case", None, None)] + [("Gas price (EUR/MWh)", "gas", v) for v in [40, 50, 80, 100]] + [("Fixed CAPEX (EUR/kW)", "fix", v) for v in [125, 190, 375, 500]] + \
        [("HX installed cost (EUR/m2)", "hx", v) for v in [1875, 2800, 5600, 7500]] + [("Operating hours (h/a)", "hrs", v) for v in [4000, 5000, 7000, 8000]] + \
        [("Boiler efficiency", "eta", v) for v in [0.80, 0.85, 0.95]] + [("Recovery effectiveness", "eff", v) for v in [0.5, 0.65, 0.9, 1.0]] + \
        [("Gas emission factor (t/MWh)", "efg", v) for v in [0.181, 0.202]]
dts = pd.read_csv(DATA / "pinch_dTmin_sensitivity.csv").set_index("dTmin_K")
for d in [5, 15, 20, 30]:
    a, _ = pa.area_target(s, d, SCENARIO["U_kW_per_m2K"])
    sweep.append((f"ΔTmin = {d} K (target & area from script)", "dt", (float(dts.loc[d, "heat_recovery_kW"]), round(a, 2))))
r = 5
for lab, key, v in sweep:
    put(ws, r, 1, lab)
    if key == "dt": put(ws, r, 2, lab.split("=")[1].split("K")[0].strip() + " K")
    elif v is not None: put(ws, r, 2, v, FIN, fill=YEL)
    for j, k in enumerate(order, 3):
        if key == k: put(ws, r, j, f"=B{r}")
        elif key == "dt" and k in ("rec", "area"): put(ws, r, j, v[0] if k == "rec" else v[1], FIN)
        else: put(ws, r, j, "=" + base_refs[k], FLINK)
        ws.cell(row=r, column=j).number_format = "#,##0.00#"
    put(ws, r, 12, f"=J{r}*H{r}", fmt="#,##0")
    put(ws, r, 13, f"=L{r}*F{r}/1000/G{r}", fmt="#,##0")
    put(ws, r, 14, f"=M{r}*I{r}-L{r}*F{r}/1000*{TE}{IN['aux']}*{TE}{IN['efe']}/1000", fmt="#,##0")
    put(ws, r, 16, f"=(L{r}*D{r}+K{r}*H{r}*E{r})*(1+{TE}{IN['allow']})", fmt="#,##0")
    put(ws, r, 15, f"=M{r}*C{r}-L{r}*F{r}/1000*{TE}{IN['aux']}*{TE}{IN['el']}-P{r}*{TE}{IN['om']}", fmt="#,##0")
    put(ws, r, 17, f'=IF(O{r}>0,P{r}/O{r},"n/a")', FB, "0.00")
    r += 1
r += 1
put(ws, r, 1, "Emission-factor sensitivity of CO2 result (UBA grid factor for auxiliary electricity, 2015-2025) and supertargeting results are in 02_data/sensitivity_caseA_elec_factor.csv and supertargeting_caseA.csv; chart 11.", FN_)
st = pd.read_csv(DATA / "supertargeting_caseA.csv")
r += 2; put(ws, r, 1, "Supertargeting (computed by 03_techno_economic.py)", FB); r += 1
for j, h in enumerate(st.columns, 1):
    cc = ws.cell(row=r, column=j, value=h); cc.font = FH; cc.fill = HDR; cc.alignment = Alignment(wrap_text=True)
for rw in st.itertuples(index=False):
    r += 1
    for j, v in enumerate(rw, 1): put(ws, r, j, float(v), FIN, "#,##0")

# =========================================================== 12 Data Gaps and Limitations
ws = sheet("Data Gaps and Limitations")
title(ws, "Data gaps, quality issues and limitations")
header(ws, 3, ["Company / topic", "Gap or issue", "Consequence for the study", "Severity", "Mitigation"], [20, 60, 55, 9, 55])
gaps = [
 ("All candidates", "None is an SME under 2003/361/EC (headcount and/or linked-enterprise rule)", "Original 'SME' framing of the research question is not met by the case set", "High", "Reframe to Mittelstand/SME-scale sites or substitute verified SMEs (screening list below)"),
 ("All candidates", "No hot/cold process-stream data (temperatures, CP, schedules) published", "Company-specific pinch analysis impossible from public data", "High", "Literature-based illustrative case (Case A); qualitative process mapping; request primary data in a later phase"),
 ("All candidates", "No public CAPEX for heat-recovery projects", "Techno-economics rely on scenario cost assumptions", "High", "Break-even CAPEX & sensitivity; replace with quotations"),
 ("Worlée-Chemie", "Natural gas not separated from oil, LPG, car fuels and solvent residues; no report after Supplement 2023 found; live website certificate expired", "Gas-specific factors and prices approximate; series ends 2023", "Medium", "Use fuel total; oil-factor sensitivity; Internet Archive copies cited"),
 ("Worlée-Chemie", "2021 values revised between supplements (fuel, purchased heat, total)", "Latest revision used; superseded kept", "Low", "Flag 'superseded'"),
 ("Worlée-Chemie", "Production not published (back-calculated from intensity)", "Derived production has +/-0.1% rounding error", "Low", "Label Derived"),
 ("Follmann Chemie", "Two reporting series (reports vs DNK): different boundaries (vehicles), gas calorific basis (Hi-factor applied vs Hs), Scope 2 2021 revised 2,841 -> 2,276 t", "Splice 2022/2023 introduces break of approx. 1% (gas) and method change in Scope 1 factor", "Medium", "Spliced series minus vehicles; implied-factor check on Carbon Emissions sheet"),
 ("Follmann Chemie", "2018 CO2 total printed as 7,220 t but components sum to 7,129 t (S06, S07)", "91 t (1.3%) unexplained difference", "Low", "Components used in panel; flagged quality B"),
 ("Follmann Chemie", "2018 energy published only in GWh (0.1 precision); CO2/t KPI not comparable before/after 2018", "Lower precision for 2018; intensity series broken", "Low", "Quality B; split series in chart"),
 ("Follmann Chemie", "Not found in waste-heat register despite > 2.5 GWh/a", "No quantified waste-heat data", "Medium", "Use vendor case study (S12) for qualitative stream mapping"),
 ("Dr. Weigert", "Only 2022-2023; company total excludes diesel although labelled as including it; gas GJ conversion 2023 wrong (9,800.7 vs 9,480.7 GJ); Scope 1 2023 +69% despite lower fuel use", "Low reliability for trends; harmonised total computed", "Medium", "Quality B; recompute totals; note inconsistencies"),
 ("KAPP-Chemie", "Single fiscal year (Mar 2024-Feb 2025); tonnage = goods handled; Scope 2 location-based while electricity 100% renewable", "No trend analysis; intensity not comparable", "Medium", "Use as SME-scale benchmark only"),
 ("Oemeta Chemische Werke", "Only 2022-2025 energy (2019 base for GHG); DNK (incl. vehicles) and VSME (excl. vehicles) boundaries differ (2024 electricity 344 vs 334 MWh); foreign subsidiaries not aggregated for SME test; not in waste-heat register (< 2.5 GWh)", "Short series; SME status verified for German entity only", "Medium", "Use VSME 2023-2025 as primary; keep DNK as separate series; check subsidiaries"),
 ("Karl Bucher", "Energy and CO2 only as bar charts (2019-2021); turnover EUR 60 m > threshold, balance sheet not public; no report after CSR 2022 found", "Quality C values (approx. +/-0.3 GWh); SME status open", "Medium", "Ask company for underlying numbers in a later primary phase; retrieve balance sheet from Unternehmensregister"),
 ("Pulcra Chemicals", "No public energy/GHG figures; waste-heat entry internally inconsistent (150 kW x 1,560 h = 234 MWh vs 1,200 MWh reported)", "Excluded from quantitative analysis", "High", "Data-gap example; statutory data quality limits"),
 ("Method", "Annual energy totals are not process-stream data", "Pinch results cannot be attributed to any company", "High", "Strict separation Reported / Derived / Scenario"),
 ("Method", "Different boundaries (site vs company vs entity), fiscal vs calendar years, market- vs location-based Scope 2", "No ranking; comparisons only within company or as indexed trends", "High", "Location-based Scope 2 recalculated for comparability"),
 ("Method", "Batch processes: time-average pinch overstates recoverable heat without storage", "Case A savings are an upper bound", "Medium", "80% realisation factor; recommend time-slice model"),
 ("Method", "Energy prices are national averages; company contracts unknown", "Savings uncertain +/-50%", "Medium", "Sensitivity 40-100 EUR/MWh"),
 ("Sources", "Some primary PDFs retrieved from the Internet Archive (expired certificate / removed files)", "Archive snapshot dates cited", "Low", "Keep local copies (01_sources/raw_downloads)"),
 ("Literature", "'Agrawal et al. (2023)' could not be identified in Crossref", "Cannot be cited until full details are provided", "Medium", "Ask supervisor/proposal for the exact reference"),
]
for i, g in enumerate(gaps, 4):
    for j, v in enumerate(g, 1): put(ws, i, j, v, wrap=True)
r = 4 + len(gaps) + 1
put(ws, r, 1, "Data quality classification", FB); r += 1
for a, b in [("A", "Primary source, measured/invoice-based value, explicit boundary"), ("B", "Primary but rounded, revised, partly inconsistent or method unclear"), ("C", "Researcher-derived, third-party or weak boundary"), ("Scenario", "Assumption for illustration - not data")]:
    put(ws, r, 1, a, FB); put(ws, r, 2, b); r += 1
r += 1
put(ws, r, 1, "Screening pool for replacement cases (SME status NOT verified)", FB); r += 1
put(ws, r, 1, "02_data/pfa_chemical_name_entries.csv lists all 230 waste-heat potentials of firms with 'chemi' in their name (BfEE PfA v1.3). Each entry gives site, temperature, kW, kWh/a and availability - i.e. the closest public proxy to process-level data. Recommended next step: filter for single-site manufacturers, then verify headcount/turnover/ownership in the Unternehmensregister before inclusion.", F, wrap=True)
ws.row_dimensions[r].height = 45

# =========================================================== 13 Source Register
ws = sheet("Source Register")
title(ws, "Source register - company, government, data and academic sources (Harvard style in report)")
header(ws, 3, ["ID", "Title", "Author / publisher", "Publication date", "URL / DOI", "Access note / pages used", "Type", "Verification"], [6, 60, 34, 16, 60, 50, 20, 30])
r = 4
for rw in SOURCES:
    for j, v in enumerate(list(rw) + ["Downloaded & read (local copy)"], 1): put(ws, r, j, v, wrap=j in (2, 6))
    r += 1
refs = json.load(open(DATA / "verified_references.json"))
keep = ["linnhoff1983", "fernandezlinnhoff", "townsend1983", "klemes2013", "klemes2018", "kemp_deakin1989", "papapetrou2018", "forman2016", "brueckner2015", "jouhara2018",
        "schlosser2020", "arpagaus2018", "kosmadakis2019", "atkins2010", "fleiter2012", "trianni2013", "thollander2009", "brunke2014", "bunse2011"]
for i, k in enumerate(keep, 1):
    h = refs[k]["hits"][0]
    note = "Crossref top hit - matches intended work"
    if k == "kemp_deakin1989":
        h = dict(h, title="Pinch Analysis and Process Integration (2nd edn), ch. 'Batch and time-dependent processes' (book: Kemp, I.C., 2007, Butterworth-Heinemann)")
        note = "Chapter DOI verified in Crossref; Kemp & Deakin (1989) original not indexed - cite Kemp (2007)"
    put(ws, r, 1, f"L{i:02d}"); put(ws, r, 2, h["title"], wrap=True); put(ws, r, 3, h["authors"], wrap=True); put(ws, r, 4, h["year"])
    put(ws, r, 5, f"https://doi.org/{h['doi']}"); put(ws, r, 6, f"{h['container']} {h.get('volume') or ''}({h.get('issue') or ''}) {h.get('pages') or ''}", wrap=True)
    put(ws, r, 7, "Peer-reviewed article" if h.get("type") == "journal-article" else (h.get("type") or "")); put(ws, r, 8, note, wrap=True); r += 1
for t, a, y, u, ty, note in [("Case Study Research and Applications: Design and Methods (6th edn)", "Yin, R.K. / SAGE", 2018, "ISBN 978-1-5063-3616-9", "Book", "Not in Crossref; verify ISBN before submission"),
                             ("Chemical Process Design and Integration (2nd edn)", "Smith, R. / Wiley", 2016, "ISBN 978-1-119-99013-0", "Book", "Not verified via Crossref; verify ISBN before submission"),
                             ("Agrawal et al. (2023) - as listed in proposal", "unknown", 2023, "-", "UNVERIFIED", "No matching record found in Crossref (energy/heat-integration filters). Do not cite until details are confirmed.")]:
    put(ws, r, 1, f"L{i + 1:02d}"); put(ws, r, 2, t, wrap=True); put(ws, r, 3, a); put(ws, r, 4, y); put(ws, r, 5, u); put(ws, r, 7, ty); put(ws, r, 8, note, wrap=True)
    if ty == "UNVERIFIED":
        for j in range(1, 9): ws.cell(row=r, column=j).fill = RED
    r += 1; i += 1

# =========================================================== 14 SME Screening Addendum
ws = sheet("SME Screening Addendum")
title(ws, "Addendum - screening of replacement SME cases (30.11.2026)",
      "Pool 1: all 39 firms with 'chemi' in their name in the BfEE waste-heat register (v1.3). Pool 2: chemical manufacturers among 1,596 DNK reporters. EU test as on sheet 2. Balance sheets (Unternehmensregister) were not accessible -> most results 'not verified'.")
scr = pd.read_csv(DATA / "sme_screening.csv")
cols = ["company", "pool", "chemical_manufacturer", "headcount_evidence", "financial_evidence", "ownership_linkage", "eu_sme_result", "case_suitability_score_0_8",
        "public_energy_ghg_data", "pfa_entries", "pfa_waste_heat_MWh_a", "pfa_temp_range_C", "pfa_rows", "site", "evidence_url", "notes"]
header(ws, 4, ["Company", "Pool", "Chemical manufacturer?", "Headcount evidence", "Turnover / balance-sheet evidence", "Ownership / linked enterprises", "EU SME result",
               "Case suitability (0-8)", "Public energy / GHG data", "PfA entries", "PfA waste heat (MWh/a)", "PfA temperatures (°C)", "PfA Excel rows", "Site", "Evidence URL", "Notes"],
       [30, 10, 18, 26, 28, 30, 24, 10, 40, 8, 11, 10, 14, 16, 40, 50])
for i, rw in enumerate(scr[cols].itertuples(index=False), 5):
    for j, v in enumerate(rw, 1):
        c = put(ws, i, j, None if (isinstance(v, float) and np.isnan(v)) else v, FIN if j in (10, 11) else F, "#,##0" if j == 11 else None, wrap=j in (3, 4, 5, 6, 9, 16))
        if j == 7 and str(v).startswith("SME - verified"): c.fill = PatternFill("solid", fgColor="E2EFDA")
        if j == 7 and str(v).startswith("SME status not"): c.fill = PatternFill("solid", fgColor="FFF2CC")
n = 5 + len(scr)
put(ws, n + 1, 1, "Score = 3 (verified SME) or 1 (headcount < 250 evidenced) + 2 (public energy/GHG data) + 2 (quantified PfA waste heat) + 1 (chemical manufacturer). Directory headcounts (aggregators) are weak evidence; 'public knowledge' linkages were not re-checked.", FN_)
put(ws, n + 2, 1, "Counts by result:", FB)
for k, res in enumerate(["SME - verified at entity level", "SME status not verified", "Not SME", "Not SME (linked to large group - public knowledge, not re-checked)", "Excluded - not a chemical manufacturer"]):
    put(ws, n + 3 + k, 1, res); put(ws, n + 3 + k, 2, f'=COUNTIF($G$5:$G${n - 1},A{n + 3 + k})')

# =========================================================== 15 Historical Data Recovery
ws = sheet("Historical Data Recovery")
title(ws, "Historical energy & carbon data recovery 2015-2026 (search and extraction 30.11.2026)",
      "Recovered records are kept SEPARATE from the original records (sheet 'Raw Company Data' unchanged). Matrix codes: V verified direct | D derived/calculated | E estimated from chart | "
      "G group level only (not allocated) | N not publicly disclosed / not located after systematic search | C conflicting official values. Details: 05_reports/Historical_Data_Recovery_Report.md, Data_Conflicts_and_Reconciliation.md, Source_Verification_Log.md")
av = pd.read_csv(DATA / "company_year_data_availability.csv")
rec = pd.read_csv(DATA / "historical_data_recovery.csv")
FILL = {"V": "E2EFDA", "D": "DDEBF7", "E": "FFF2CC", "G": "EDEDED", "C": "F8CBAD", "N": None}
yrs = list(range(2015, 2027)); comps = list(dict.fromkeys(av.company))
r = 4
for g, lab in [("energy", "Total energy"), ("scope1", "Scope 1"), ("scope2", "Scope 2"), ("production", "Production volume")]:
    put(ws, r, 1, f"A. Availability - {lab}", FB); r += 1
    header(ws, r, ["Company"] + [str(y) for y in yrs] + ["V", "D", "E", "G", "C", "N", "Usable 2015-2025 (V+D+E)"])
    r0 = r + 1
    for c in comps:
        r += 1; put(ws, r, 1, c)
        for j, y in enumerate(yrs, 2):
            code = av[(av.company == c) & (av.year == y)][f"{g}_status"].iloc[0]
            cell = put(ws, r, j, code, FIN); cell.alignment = Alignment(horizontal="center")
            if FILL[code]: cell.fill = PatternFill("solid", fgColor=FILL[code])
        last = L(1 + len(yrs))
        for k, code in enumerate(["V", "D", "E", "G", "C", "N"]):
            put(ws, r, 2 + len(yrs) + k, f'=COUNTIF(B{r}:{last}{r},"{code}")')
        put(ws, r, 2 + len(yrs) + 6, f'=COUNTIF(B{r}:L{r},"V")+COUNTIF(B{r}:L{r},"D")+COUNTIF(B{r}:L{r},"E")')
    r += 1; put(ws, r, 1, "Total", FB)
    for k in range(7):
        col = L(2 + len(yrs) + k); put(ws, r, 2 + len(yrs) + k, f"=SUM({col}{r0}:{col}{r - 1})", FB)
    r += 2
put(ws, r, 1, "Cell notes (period type, boundary, conflicts)", FB); r += 1
header(ws, r, ["Company", "Year", "Period type", "Note"])
for rw in av[av.notes.notna()].itertuples():
    r += 1; put(ws, r, 1, rw.company); put(ws, r, 2, rw.year); put(ws, r, 3, rw.period_type); put(ws, r, 4, rw.notes)
r += 2
put(ws, r, 1, f"B. Recovered observations ({len(rec)} records; quality A direct / B calculated / C chart-estimated / D scenario)", FB); r += 1
rcols = list(rec.columns)
header(ws, r, rcols)
for rw in rec.itertuples(index=False):
    r += 1
    for j, v in enumerate(rw, 1):
        c = put(ws, r, j, v, FIN if rcols[j - 1] in ("original_value", "standardised_value") else F, "#,##0.###" if rcols[j - 1] in ("original_value", "standardised_value") and isinstance(v, (int, float)) else None)
        if rcols[j - 1] == "status_vs_existing" and v in ("conflicts with existing", "restatement of existing"): c.fill = PatternFill("solid", fgColor="F8CBAD")
        if rcols[j - 1] == "status_vs_existing" and v == "boundary differs from existing": c.fill = PatternFill("solid", fgColor="FFF2CC")
for j, w in enumerate([24] + [7] * 12 + [5] * 6 + [12], 1):
    ws.column_dimensions[L(j)].width = w
ws.column_dimensions["A"].width = 26; ws.column_dimensions["D"].width = 12
ws.freeze_panes = "B4"

# =========================================================== 16 Balanced Panel (Option A)
ws = sheet("Balanced Panel (Option A)")
title(ws, "Balanced core panel - Option A: Oemeta (verified SME) + Follmann (comparator), 2023-2025",
      "Inclusion rule: all panel variables reported on one consistent basis for every year. 2022 excluded (Oemeta 2022 only on DNK basis incl. vehicles; GHG 2022 not published). "
      "Energy = stationary final energy excl. vehicle fuels; Scope 1 incl. vehicles; Scope 2 not compared (Oemeta basis not stated). Blue = reported input, black = formula.")
bp = pd.read_csv(DATA / "balanced_panel_optionA.csv")
OE_, FO_ = "Oemeta Chemische Werke", "Follmann Chemie"
def bv(c, y, v): return float(bp[(bp.company == c) & (bp.year == y) & (bp.variable == v)].value.iloc[0])
header(ws, 4, ["Variable", "Unit", "Oemeta 2023", "Oemeta 2024", "Oemeta 2025", "Follmann 2023", "Follmann 2024", "Follmann 2025", "Basis / source"], [44, 14, 12, 12, 12, 13, 13, 13, 70])
inputs = [("Stationary energy, excl. vehicles", "MWh", "stationary_energy_excl_vehicles", "Oemeta VSME total (S33 p.10); Follmann DNK total minus vehicle fuels (S11) - Follmann value is a subtraction of two reported values"),
          ("Natural gas", "MWh", "natural_gas", "S33 p.10; S11 GRI SRS-302-1"),
          ("Electricity", "MWh", "electricity", "Oemeta total use incl. own PV/CHP; Follmann purchased"),
          ("Heating oil", "MWh", "heating_oil", ""),
          ("LPG", "MWh", "lpg", "Follmann only (Oemeta: none reported)"),
          ("Vehicle fuels (outside energy boundary)", "MWh", "vehicle_fuels", ""),
          ("Scope 1 incl. vehicles", "t CO2e", "scope1_incl_vehicles", "S33 p.11; S11. Follmann 2025 incl. 162 t refrigerant leaks (first reported 2025)")]
cols = [(OE_, 2023), (OE_, 2024), (OE_, 2025), (FO_, 2023), (FO_, 2024), (FO_, 2025)]
for i, (lab, u, v, note) in enumerate(inputs, 5):
    put(ws, i, 1, lab); put(ws, i, 2, u); put(ws, i, 9, note, wrap=True)
    for j, (c, y) in enumerate(cols, 3):
        x = 0.0 if (v == "lpg" and c == OE_) else bv(c, y, v)
        put(ws, i, j, x, FIN, "#,##0")
r = 5 + len(inputs) + 1
put(ws, r, 1, "Derived indicators (formulas)", FB); r += 1
der = [("Energy index (2023 = 100)", "index", lambda L_, b: f"={L_}5/{b}5*100", "0.0"),
       ("Scope 1 index (2023 = 100)", "index", lambda L_, b: f"={L_}11/{b}11*100", "0.0"),
       ("Natural gas share of stationary energy", "%", lambda L_, b: f"={L_}6/{L_}5", "0.0%"),
       ("Scope 1 per MWh fuel incl. vehicles", "t CO2e/MWh", lambda L_, b: f"={L_}11/({L_}6+{L_}8+{L_}9+{L_}10)", "0.000"),
       ("Change in stationary energy vs 2023", "%", lambda L_, b: f"={L_}5/{b}5-1", "0.0%"),
       ("Change in Scope 1 vs 2023", "%", lambda L_, b: f"={L_}11/{b}11-1", "0.0%")]
for k, (lab, u, f, fmt) in enumerate(der):
    put(ws, r + k, 1, lab); put(ws, r + k, 2, u)
    for j in range(3, 9):
        base = "C" if j <= 5 else "F"
        put(ws, r + k, j, f(L(j), base), F, fmt)
r += len(der) + 1
for t in ["Oemeta 2024 Scope 1 per MWh fuel is implausibly high (vehicle fuels 603 MWh in VSME vs 747 MWh in DNK) - see Data_Conflicts_and_Reconciliation.md C2.",
          "Two cases x three years: descriptive comparison only, no statistical inference. Absolute levels differ by about 13-23x, so compare indices and shares.",
          "Supporting layers (not balanced): Follmann 2015-2025 and Worlee 2015-2023 within-case series; Pulcra and Dr. Weigert 2022-2025 with one gap each; KAPP and Karl Bucher snapshots."]:
    put(ws, r, 1, t, FN_); r += 1
ws.freeze_panes = "C5"

# =========================================================== Real-Site Ranges (supervisor review 18.12.2026)
ws = sheet("Real-Site Ranges")
title(ws, "Real-site options: installed cost x sizing grid and Monte Carlo summary  [Scenario]",
      "Reported (PfA): annual heat and peak load. Load profile: linear, a unit sized for f x peak captures 1-(1-f)^2 of the heat; on/off (pessimistic case), it captures the share f. Edit the yellow cells; grid formulas are live. Monte Carlo values are computed by 12_real_site_ranges.py.")
TE = "'Techno-Economic Assessment'!"
put(ws, 4, 1, "Site", FB); put(ws, 4, 2, "Annual heat (MWh/a)", FB); put(ws, 4, 3, "Peak load (kW)", FB)
put(ws, 5, 1, "Worlée 6D30 (PfA, S23)"); put(ws, 5, 2, 331.351, FIN); put(ws, 5, 3, 213, FIN)
put(ws, 6, 1, "Bucher boiler exhaust (PfA)"); put(ws, 6, 2, 381.023, FIN); put(ws, 6, 3, 930, FIN)
hs = ["Site", "Load profile / sizing", "f (share of peak)", "Installed cost (EUR/kW)", "Capacity (kW)", "Heat captured (MWh/a)", "Fuel saved (MWh/a)", "CO2 reduction (t/a)",
      "CAPEX incl. allowance (EUR)", "Net saving (EUR/a)", "Simple payback (a)"]
header(ws, 8, hs, [28, 21, 10, 12, 11, 12, 12, 12, 14, 13, 12])
r = 9
for srow, sname in [(5, "Worlée 6D30"), (6, "Bucher boiler exhaust")]:
    for prof, f, flab in [(p, *x) for p in ("linear", "on/off") for x in ((1.0, "peak load"), (0.75, "75 % of peak"), (0.5, "50 % of peak"))]:
        for c in (300, 600, 1200):
            put(ws, r, 1, sname); put(ws, r, 2, f"{prof}: {flab}"); put(ws, r, 3, f, FIN, "0.00", YEL); put(ws, r, 4, c, FIN, "#,##0", YEL)
            put(ws, r, 5, f"=C{r}*{TE}{IN['eff']}*$C${srow}", fmt="#,##0.0")
            put(ws, r, 6, f"={TE}{IN['eff']}*$B${srow}*" + (f"(1-(1-C{r})^2)" if prof == "linear" else f"C{r}"), fmt="#,##0.0")
            put(ws, r, 7, f"=F{r}/{TE}{IN['eta']}", fmt="#,##0.0")
            put(ws, r, 8, f"=G{r}*{TE}{IN['efg']}-F{r}*{TE}{IN['aux']}*{TE}{IN['efe']}/1000", fmt="#,##0.0")
            put(ws, r, 9, f"=E{r}*D{r}*(1+{TE}{IN['allow']})", fmt="#,##0")
            put(ws, r, 10, f"=G{r}*{TE}{IN['gasband']}-F{r}*{TE}{IN['aux']}*{TE}{IN['el']}-I{r}*{TE}{IN['om']}", fmt="#,##0")
            put(ws, r, 11, f'=IF(J{r}>0,I{r}/J{r},"never")', FB, "0.0")
            r += 1
r += 1
put(ws, r, 1, "Monte Carlo summary (10,000 draws; cost triangular 300/600/1,200 EUR/kW; f uniform 0.5-1.0; usable share uniform 0.6-0.9; gas triangular 50/71.1/100 EUR/MWh) - values from 02_data/real_site_monte_carlo.csv", FB); r += 1
mc = pd.read_csv(DATA / "real_site_monte_carlo.csv")
mc.insert(0, "option", mc.site + ", " + mc.profile + " profile"); mc = mc.drop(columns=["site", "profile"]).set_index("option").T
for j, h in enumerate(["Metric"] + list(mc.columns), 1):
    cc = ws.cell(row=r, column=j, value=h); cc.font = FH; cc.fill = HDR
for idx, rw in mc.iterrows():
    r += 1; put(ws, r, 1, idx)
    for j, v in enumerate(rw, 2):
        v = float(v); put(ws, r, j, v if np.isfinite(v) else "not reached", FIN, "#,##0.00")
ws.freeze_panes = "A9"

for wsx in wb.worksheets:
    for row in wsx.iter_rows():
        for c in row:
            if c.font is None or c.font.name != FN:
                c.font = Font(name=FN, size=c.font.size if c.font and c.font.size else 9, bold=c.font.bold if c.font else False, color=c.font.color if c.font else None)
out = OUT / "German_Chemical_SME_Energy_Dataset_2015_2026.xlsx"
wb.save(out)
print("saved", out)
