"""
07_sme_screening.py - screens replacement cases for the SME focus.

Pool 1: all 39 distinct firms with 'chemi' in their name in the BfEE Plattform für Abwärme (v1.3, 01.10.2026).
Pool 2: chemical manufacturers among the 1,596 organisations in the DNK database (old platform, accessed 30.11.2026).

EU test (2003/361/EC): headcount < 250 AND (turnover <= EUR 50 m OR balance sheet <= EUR 43 m), linked enterprises aggregated.
Evidence was collected from public web sources (company reports, DNK, VSME, company web pages, trade directories).
Balance sheets in the Unternehmensregister/Bundesanzeiger were NOT accessed (CAPTCHA-protected), so most firms
cannot be fully verified. Directory headcounts (aggregators) are flagged as weak evidence.

Output: 02_data/sme_screening.csv (one row per firm) and printed shortlist.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
from config import DATA

pfa = pd.read_csv(DATA / "pfa_chemical_companies_unique.csv")
pfa_map = {r["Firmenname"]: r for _, r in pfa.iterrows()}

# category codes
NOT = "Not SME"
NOTK = "Not SME (linked to large group - public knowledge, not re-checked)"
EXCL = "Excluded - not a chemical manufacturer"
VER = "SME - verified at entity level"
NV = "SME status not verified"

# firm: (pool, manufacturer?, headcount evidence, turnover/balance evidence, ownership/linkage, result, evidence sources, public energy/GHG data, notes)
E = {
 "Wacker Chemie AG": ("PfA", "yes", "", "", "Listed large group", NOTK, "", "Annual/sustainability reports (large company)", ""),
 "Nouryon Chemicals GmbH": ("PfA", "yes", "", "", "Nouryon group", NOTK, "", "", ""),
 "Johnson Matthey Chemicals GmbH": ("PfA", "yes", "", "", "Johnson Matthey plc", NOTK, "", "", ""),
 "Kao Chemicals GmbH": ("PfA", "yes", "", "", "Kao Corporation", NOTK, "", "", ""),
 "Mitsubishi Chemical Advanced Materials Composites GmbH": ("PfA", "yes", "", "", "Mitsubishi Chemical group", NOTK, "", "", ""),
 "Sigma-Aldrich Chemie GmbH": ("PfA", "yes", "", "", "Merck KGaA", NOTK, "", "", ""),
 "Sigma-Aldrich Biochemie GmbH": ("PfA", "yes", "", "", "Merck KGaA", NOTK, "", "", ""),
 "Sun Chemical Colors & Effects GmbH": ("PfA", "yes", "", "", "Sun Chemical / DIC group", NOTK, "", "", ""),
 "Sun Chemical Pigment GmbH": ("PfA", "yes", "", "", "Sun Chemical / DIC group", NOTK, "", "", ""),
 "Continental ContiTech Techno-Chemie GmbH": ("PfA", "yes", "", "", "Continental AG", NOTK, "", "", ""),
 "Stahl Chemicals Germany GmbH": ("PfA", "yes", "", "", "Stahl Holdings", NOTK, "", "", ""),
 "Emery Oleochemicals GmbH": ("PfA", "yes", "", "", "Emery Oleochemicals group", NOTK, "", "Group sustainability report exists", ""),
 "Siegfried PharmaChemikalien Minden GmbH": ("PfA", "yes", "", "", "Siegfried Holding AG", NOTK, "", "", ""),
 "H&R Chemisch Pharmazeutische Spezialitäten GmbH": ("PfA", "yes", "", "", "H&R KGaA", NOTK, "", "", ""),
 "Chemische Fabrik Budenheim KG": ("PfA", "yes", "", "", "Oetker group", NOTK, "", "", ""),
 "Fa. Kömmerling Chemische Fabrik GmbH": ("PfA", "yes", "", "", "H.B. Fuller (via Royal Adhesives)", NOTK, "", "", "Ownership from public knowledge; verify"),
 "ASK Chemicals GmbH": ("PfA", "yes", "approx. 2,000 worldwide (company careers page)", "", "Rhone Group portfolio (2014)", NOT, "https://www.ask-chemicals.com/career/your-new-employer", "", ""),
 "TIB Chemicals AG": ("PfA + DNK", "yes", "521 worldwide / 376 Mannheim (DNK 2025)", "EUR 301 m (2025)", "Family-owned AG", NOT, "https://datenbank2.deutscher-nachhaltigkeitskodex.de/Profile/CompanyProfile/17043/de/2025/dnk", "DNK 2023-2025 incl. site energy (steam 65.4 GWh, gas 30.3 GWh Mannheim 2025) and Scope 1 by site", "Rich data but large; useful as mid-sized benchmark"),
 "Indulor Chemie GmbH & Co KG Produktionsgesellschaft Bitterfeld": ("PfA", "yes", "approx. 370 group / 160 Bitterfeld (job listing)", "", "Indulor family group (linked)", NOT, "https://www.aubi-plus.de/unternehmen/indulor-chemie-gmbh-cokg-bitterfeld/", "", ""),
 "MÜNZING Chemie GmbH": ("PfA", "yes", "approx. 600 worldwide (Wirtschaftsforum portrait, undated)", "approx. EUR 260 m", "Family group", NOT, "https://www.wirtschaftsforum.de/portraits/muenzing-chemie-gmbh/chemieprodukten-den-letzten-schliff-geben", "", ""),
 "CU Chemie Uetikon GmbH": ("PfA", "yes", "110-230 (directories, conflicting)", "", "Novacap (2015) / SEQENS group", NOT, "https://www.chemanager-online.com/en/news/cu-chemie-uetikon-sold-to-novacap", "", "Linked to large pharma-chemicals group"),
 "RheinPerChemie GmbH": ("PfA", "yes", "", "", "PeroxyChem (per Evonik site brochure 2022) - large group", NOT, "https://www.evonik.com/content/dam/evonik/documents/Rheinfelden_Stöfallbroschüre_2022_Screenfin.pdf.coredownload.pdf", "", ""),
 "DHC Solvent Chemie GmbH": ("PfA", "yes", "", "", "Subsidiary of BP (per directories)", NOT, "https://chemxplore.com/companies/dhc-solvent-chemie", "", "Ownership from secondary directories; verify"),
 "Chemitas GmbH": ("PfA", "service", "", "", "H.C. Starck group (former H.C. Starck Logistics)", EXCL, "https://pitchbook.com/profiles/company/212695-84", "", "Chemical-industry service provider"),
 "ChemiLytics GmbH & Co. KG": ("PfA", "no (laboratory)", "", "", "H.C. Starck GmbH is general partner", EXCL, "https://www.chemilytics.com/en/legal-information/", "", "Analytical laboratory"),
 "LabKom Biochemische Dienstleistungen GmbH": ("PfA", "no (laboratory)", "", "", "", EXCL, "", "", "Laboratory services"),
 "Chemische Fabrik Wocklum Gebr. Hertin GmbH & Co.KG": ("PfA", "no (trader)", "", "", "", EXCL, "https://www.iml.fraunhofer.de/content/dam/iml/de/abteilungen/b2/supply-chain-engineering/referenzen/Referenz-Produktionslogistik-Wocklum-2022-Fraunhohfer-IML.pdf", "", "Described as one of Germany's leading chemical traders"),
 "Cassella-Chemiepark Frankfurt GmbH": ("PfA", "no (site operator)", "", "", "Not checked", EXCL, "", "", "Chemical-park infrastructure operator"),
 "Pulcra Chemicals GmbH": ("PfA", "yes", "approx. 190 DE / 900 group", "", "Fashion Chemicals GmbH & Co. KG", NOT, "https://www.pulcra-chemicals.com/unternehmen/?lang=en", "none", "Original candidate"),
 "Worlée-Chemie GmbH & Co. KG": ("PfA", "yes", "299 (2023)", "EUR 126 m (2018)", "Worlée family", NOT, "S04", "GRI 2016-2023", "Original candidate"),
 "Synthopol Chemie Dr. rer. pol. Koch. GmbH & Co. KG": ("PfA", "yes (synthetic resins)", "approx. 190 (company profile via chemeurope)", "turnover > EUR 120-130 m; balance sheet not public", "Family-owned, independent", NV, "https://www.chemeurope.com/en/companies/1039062/synthopol-chemie-dr-rer-pol-koch-gmbh-co-kg.html",
     "none found", "Passes headcount, fails turnover; SME only if balance sheet <= EUR 43 m. Resin producer like Worlée; large high-T waste heat (178 °C/5.8 MW; 280 °C/2.2 MW)"),
 "Chemische Fabrik Karl Bucher GmbH": ("PfA", "yes (organosilicon, Grignards, fine chemicals)", "approx. 130 (CSR 2022 p.2); >130 (2026 public-info brochure)", "EUR 60 m turnover 2021 (CSR 2022 p.2); balance sheet not public", "100% family-owned, single site", NV,
     "https://www.cfkb.de/wp-content/uploads/2022/05/CSR-Bericht-2022.pdf", "CSR 2022 (DNK structure): energy 2019-2021 as chart only; waste heat heats approx. 30% of non-production heated area; gas-saving project approx. 420 MWh/a",
     "Passes headcount, fails turnover; SME only if balance sheet <= EUR 43 m. Campaign (batch) production; energy approx. 12-13 GWh/a (chart reading)"),
 "GLACONCHEMIE GmbH": ("PfA", "yes (glycerine refining/distillation)", "approx. 50 (older company brochure)", "not found", "Main shareholder Kanzler Verfahrenstechnik GmbH (KVT group, 101-500 staff per job portals)", NV,
     "https://www.chemeurope.com/en/companies/19716/glaconchemie-gmbh.html", "none found", "Linked-enterprise aggregation with KVT decides status. Distillation: 80% of condenser heat already recovered (PfA row 8222)"),
 "Dr. Franz Köhler Chemie GmbH": ("PfA", "yes (pharmaceuticals, NACE 21)", "76 (directory, undated)", "not found", "Family-owned (Köhler family)", NV,
     "https://pharmaboardroom.com/interviews/interview-with-gernot-k-hler-ceo-and-owner-dr-f-k-hler-chemie/", "none found", "Pharma rather than chemicals; waste heat = refrigeration condensers 30 °C with measured load hours"),
 "CBW Chemie GmbH Bitterfeld-Wolfen": ("PfA", "yes (custom synthesis, dyes)", "not found", "not found", "Privately owned (privatised 1997)", NV, "https://www.chemie.de/firmen/24375/cbw-chemie-gmbh.html", "none found", ""),
 "Carbosulf Chemische Werke GmbH": ("PfA", "yes (carbon disulphide)", "not found", "not found", "Not found (registered Bremen HRB 1797; Amsterdam address in LEI)", NV, "https://lei.bloomberg.com/leis/view/254900DZ1YYZP1EVRD96", "none found",
     "Very detailed PfA data (10 sources incl. 4/30 bar exhaust steam, oxidiser flue gas 298 °C, reactor furnaces 210 °C)"),
 "Chromsystems Instruments & Chemicals GmbH": ("PfA", "partly (diagnostic reagents & instruments)", "51-200 (directories)", "not found", "Not found", NV, "https://www.bionity.com/en/companies/1038389/chromsystems-instruments-chemicals-gmbh.html", "none found", "Borderline chemical activity"),
 "ROMIRA Gesellschaft für Vertrieb & Verarbeitung von Chemieprodukten mbH": ("PfA", "yes (plastics compounding, NACE 20.16/22)", "not found", "not found", "ROWA GROUP Holding GmbH", NV, "https://www.pressebox.com/pressrelease/rowa-group-holding-gmbh/romira-gmbh-keimfreie-kunststoff-oberflchen/boxid/278186", "none found", "Group aggregation needed"),
 "Chemische Fabrik Brühl Mare GmbH": ("PfA", "yes (per name/PfA)", "not found", "not found", "Not found", NV, "", "none found", "No public profile found"),
 # Pool 2 - DNK database
 "Oemeta Chemische Werke GmbH": ("DNK + VSME", "yes (metalworking fluids, NACE 20.59)", "124.9 FTE; 133 headcount end-2025 (VSME 2025 pp.5, 13)", "turnover EUR 38.46 m; balance sheet EUR 30.49 m (VSME 2025 p.5)", "Family-owned (4th generation); foreign subsidiaries (e.g. Poland, North America) not included in report", VER,
     "https://www.oemeta.com/fileadmin/redakteure/bilder/5_The_Coolant_People/Nachhaltigkeit/VSME_DNK/VSME-Bericht_2025.pdf", "DNK 2023-2024 + VSME 2025: energy 2022-2025, Scope 1/2 2019, 2023-2025, steam boiler, gas CHP, PV, heat pumps since 2025",
     "Best verified SME case. Small energy use (approx. 1.0-1.1 GWh excl. vehicles) - below EnEfG register threshold. Subsidiary aggregation still to be checked"),
 "Charlotte Meentzen Kräutervital Kosmetik GmbH": ("DNK", "yes (cosmetics, NACE 20.42)", "< 250 (DNK band)", "not found", "Family business", NV, "https://datenbank2.deutscher-nachhaltigkeitskodex.de/Profile/CompanyProfile/14038/de/2020/dnk", "DNK 2019-2020: electricity 283 MWh, heating 301 MWh, diesel 35,910 l, Scope 1 approx. 154 t (2020)", "Very small energy use; limited heat-integration relevance"),
 "Carl Bechem GmbH": ("DNK", "yes (lubricants)", "250-499 (DNK band)", "", "Family-owned", NOT, "https://datenbank2.deutscher-nachhaltigkeitskodex.de/Profile/CompanyProfile/14867/de/2024/dnk", "DNK 2022-2024: 16.7 GWh (2024), gas 7.59 GWh, oil 3.9 GWh; 0.66 kWh/kg; Scope 1 3,899 t (2021) -> 2,066 t (2024)", "Good mid-sized benchmark (like Worlée)"),
 "Customized Chemical Solutions Group": ("DNK", "yes (private-label cleaning/care chemicals)", "250-499 (DNK band)", "", "Group, 3 German sites", NOT, "https://datenbank2.deutscher-nachhaltigkeitskodex.de/Profile/CompanyProfile/16201/de/2024/dnk", "DNK 2022-2024: 6.43 GWh (2024) incl. gas 2.48, oil 1.21, district heat 0.74 GWh; compressor waste-heat projects", ""),
 "BODY PRODUCTS RELAX Pharma und Kosmetik GmbH": ("DNK", "no (mainly medical products import/distribution)", "65 (DNK 2022)", "", "Family-owned", EXCL, "https://datenbank2.deutscher-nachhaltigkeitskodex.de/Profile/CompanyProfile/16096/de/2022/dnk", "No site energy data", ""),
}
rows = []
for firm, (pool, manu, hc, fin, own, res, url, data, notes) in E.items():
    p = pfa_map.get(firm)
    rows.append(dict(company=firm, pool=pool, chemical_manufacturer=manu, headcount_evidence=hc, financial_evidence=fin, ownership_linkage=own,
                     eu_sme_result=res, evidence_url=url, public_energy_ghg_data=data,
                     pfa_entries=(int(p["n"]) if p is not None else 0), pfa_waste_heat_MWh_a=(round(float(p["MWh"]), 1) if p is not None else None),
                     pfa_temp_range_C=(f"{p['Tmin']:.0f}-{p['Tmax']:.0f}" if p is not None else ""), pfa_rows=(p["rows"] if p is not None else ""),
                     site=(p["sites"] if p is not None else ""), notes=notes))
df = pd.DataFrame(rows)
missing = set(pfa.Firmenname) - set(df.company)
assert not missing, missing
# suitability score for replacement cases (only for non-excluded, non-'Not SME')
def score(r):
    if r.eu_sme_result not in (VER, NV): return None
    s = 3 if r.eu_sme_result == VER else (1 if ("Passes headcount" in r.notes or "< 250" in r.headcount_evidence or r.headcount_evidence[:2].isdigit() or "approx." in r.headcount_evidence) else 0)
    s += 2 if r.public_energy_ghg_data and r.public_energy_ghg_data != "none found" else 0
    s += 2 if r.pfa_entries > 0 else 0
    s += 1 if str(r.chemical_manufacturer).startswith("yes") else 0
    return s
df["case_suitability_score_0_8"] = df.apply(score, axis=1)
order = {VER: 0, NV: 1, NOT: 2, NOTK: 3, EXCL: 4}
df = df.sort_values(["eu_sme_result", "case_suitability_score_0_8"], key=lambda c: c.map(order) if c.name == "eu_sme_result" else -c.fillna(-1)).reset_index(drop=True)
df.to_csv(DATA / "sme_screening.csv", index=False)
print(df.eu_sme_result.value_counts().to_string())
print(df[df.case_suitability_score_0_8.notna()][["company", "eu_sme_result", "case_suitability_score_0_8", "pfa_waste_heat_MWh_a", "pfa_temp_range_C"]].to_string(index=False))
