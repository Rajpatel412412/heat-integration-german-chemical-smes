"""
data_entry.py - the ONLY place where values transcribed from public sources live.

Rules followed (see master prompt §17):
* every value has a source_id + page/section; values are transcribed exactly as
  printed (German decimal/thousand separators converted to Python numbers);
* nothing is interpolated or estimated here - researcher-derived values are made
  in 01_build_dataset.py and labelled "Derived";
* where a later report revised an earlier value, the LATEST published value is the
  primary record and the superseded value is kept with flag 'superseded'.

Record tuple layout (R):
 (company, year, indicator, value, unit, boundary, data_type, source_id, page, quality, notes)
quality: A = primary, measured/invoice-based, boundary explicit
         B = primary but rounded, revised, or methodology partly unclear
         C = derived by researcher / third-party / weak boundary
"""

# ----------------------------------------------------------------------------
# SOURCE REGISTER (company, government and data sources)
# ----------------------------------------------------------------------------
SOURCES = [
 # id, title, publisher/author, publication date, url, access route / note, type
 ("S01", "Nachhaltigkeitsbericht 2016-2018 (GRI Standards, core option)", "Worlée-Chemie GmbH", "c. 2019 (report covers 2016-2018; date not printed)",
  "https://www.worlee.de/fileadmin/media/general/downloads/pdf/Chemie___Kosmetik/Downloads/Worlee_Nachhaltigkeitsbericht_2016-2018.pdf",
  "Live site has expired TLS certificate; retrieved from Internet Archive snapshot 20240627132407", "Company sustainability report"),
 ("S02", "Nachhaltigkeitsbericht 2018-2020 - Supplement Kennzahlen 2021", "Worlée-Chemie GmbH", "c. 2022 (not printed)",
  "https://www.worlee.de/fileadmin/media/general/downloads/pdf/Chemie___Kosmetik/Downloads/Supplement_Nachhaltigkeitsbericht_2018-2020_Kennzahlen_2021.pdf",
  "Internet Archive snapshot 20240520102202", "Company KPI supplement (GRI)"),
 ("S03", "Nachhaltigkeitsbericht 2018-2020 - Supplement Kennzahlen 2022", "Worlée-Chemie GmbH", "c. 2023 (not printed)",
  "https://www.worlee.de/fileadmin/media/general/downloads/pdf/Chemie___Kosmetik/Downloads/Supplement_Nachhaltigkeitsbericht_2018-2020_Kennzahlen_2022.pdf",
  "Internet Archive snapshot 20240612090734", "Company KPI supplement (GRI)"),
 ("S04", "Nachhaltigkeitsbericht 2021-2022 - Supplement Kennzahlen 2023", "Worlée-Chemie GmbH", "c. 2024 (not printed)",
  "https://www.worlee.de/fileadmin/media/general/downloads/pdf/Chemie___Kosmetik/Downloads/Supplement_Nachhaltigkeitsbericht_2020-2023_Kennzahlen_Deutsch.pdf",
  "Internet Archive snapshot 20241125061413", "Company KPI supplement (GRI)"),
 ("S05", "Nachhaltigkeitsbericht 2017", "Follmann Chemie GmbH", "2018",
  "http://www.follmann-chemie.de/fileadmin/PDF/FC_Nachhaltigkeitsbericht_2017.pdf", "Internet Archive snapshot 20190713161637", "Company sustainability report"),
 ("S06", "Nachhaltigkeitsbericht 2018", "Follmann Chemie GmbH", "2019",
  "http://www.follmann-chemie.de/fileadmin/PDF/FC_Nachhaltigkeitsbericht_2018.pdf", "Internet Archive snapshot 20191029145243", "Company sustainability report"),
 ("S07", "Nachhaltigkeitsbericht 2020", "Follmann Chemie GmbH", "2021",
  "http://www.follmann-chemie.de/fileadmin/PDF/FC_Nachhaltigkeitsbericht_2020.pdf", "Internet Archive snapshot 20220127233934", "Company sustainability report"),
 ("S08", "Nachhaltigkeitsbericht 2021", "Follmann Chemie GmbH", "2022",
  "https://www.follmann-chemie.de/fileadmin/PDF/FC_Nachhaltigkeitsbericht_2021_WEB.pdf", "Internet Archive snapshot 20230424202359", "Company sustainability report"),
 ("S09", "Nachhaltigkeitsbericht 2022 (Follmann Chemie Gruppe)", "Follmann Chemie GmbH", "2023",
  "https://www.follmann.com/fileadmin/Follmann/Nachhaltigkeit/fcg_nachhaltigkeitsbericht_2022.pdf", "Live download", "Company sustainability report"),
 ("S10", "DNK-Erklärung 2024 Follmann Chemie (GRI SRS indicator set)", "Follmann Chemie GmbH", "2025",
  "https://nachhaltigkeit.follmann-chemie.com/DNK_2024_Follmann%20Chemie%20DE-web.pdf", "Live download; GRI SRS-302-1/305-1/305-2 tables (PDF text layer repeats per page; tables first appear on PDF p.32)", "DNK declaration"),
 ("S11", "DNK-Erklärung Berichtsjahr 2025 Follmann Chemie", "Follmann Chemie GmbH / DNK database", "2026",
  "https://datenbank2.deutscher-nachhaltigkeitskodex.de/Profile/CompanyProfile/16779/de/2025/dnk", "DNK database, section 'Leistungsindikatoren (11-12)' and '(13)'", "DNK declaration"),
 ("S12", "Glues, dyes and fragrances - mtu Onsite Energy CHP plants supply energy for Follmann Chemie", "Rolls-Royce Power Systems (mtu Onsite Energy)", "2015-04-08",
  "https://mtu-solutions.com/eu/en/stories/power-generation/gas-generator-sets/glues-dyes-and-fragrances.html", "Vendor case study - technical values are vendor-reported", "Technical case study"),
 ("S13", "Veröffentlichung von Ergebnissen der Umweltinspektion - Follmann Chemie GmbH, Anlage zur Energieerzeugung (Energiestation in H 17)", "Bezirksregierung Detmold", "2016-01-27",
  "https://www.bezreg-detmold.nrw.de/system/files/media/document/file/5.53_Archiv%20UI%202016_Follmann%20Chemie_Jan_2016_bf.pdf", "Official environmental inspection report", "Government record"),
 ("S14", "DNK-Erklärung Berichtsjahr 2022", "Chemische Fabrik Dr. Weigert GmbH & Co. KG / DNK database", "2023",
  "https://datenbank2.deutscher-nachhaltigkeitskodex.de/Profile/CompanyProfile/14804/de/2022/dnk", "DNK database criteria 11-13 and GRI SRS-302-1/305-1/305-2", "DNK declaration"),
 ("S15", "DNK-Erklärung Berichtsjahr 2023", "Chemische Fabrik Dr. Weigert GmbH & Co. KG / DNK database", "2025-07-01 (per company news)",
  "https://datenbank2.deutscher-nachhaltigkeitskodex.de/Profile/CompanyProfile/14804/de/2023/dnk", "DNK database 'Allgemeine Informationen' and criteria 11-13", "DNK declaration"),
 ("S16", "Auf dem Weg zu mehr Nachhaltigkeit (DrW-1406-2026-D Nachhaltigkeitsbroschüre)", "Chemische Fabrik Dr. Weigert GmbH & Co. KG", "2026-08-14 (PDF metadata)",
  "https://www.drweigert.com/fileadmin/Downloads/Prospekte/Unternehmen/DE/DrW-1406-2026-D_Nachaltigkeitsbroschuere_.pdf", "Live download", "Company brochure"),
 ("S17", "New DNK report published (news, 01.07.2025)", "Chemische Fabrik Dr. Weigert GmbH & Co. KG", "2025-07-01",
  "https://www.drweigert.com/com/sustainability/detail/new-dnk-report-published", "Live web page", "Company web page"),
 ("S18", "STOCKMEIER Group Sustainability Report 2024/2025 (VSME Basic + Comprehensive Module)", "STOCKMEIER Holding SE", "2026",
  "https://assets.stockmeier.com/Stockmeier_Group/Documents/Responsibility/STOCKMEIER_Group_Sustainability_Report_2024_2025.pdf", "Appendix 1 KPI table, printed pp.40-44 = PDF pp.21-23; reporting period FY 1 Mar 2024 - 28 Feb 2025", "Group sustainability report"),
 ("S19", "Sustainability Report STOCKMEIER Group (EN, 20.12.2021)", "STOCKMEIER Holding", "2021-12-20",
  "https://assets.stockmeier.com/Stockmeier_Group/Documents/Responsibility/2021-12-20_Nachhaltigkeitsbericht_EN_03_vs_Web.pdf", "PDF p.7 mentions new CHP system for KAPP-CHEMIE", "Group sustainability report"),
 ("S20", "KAPP-CHEMIE company brochure 'Improve the best'", "KAPP-CHEMIE GmbH & Co. KG", "n.d.",
  "https://assets.stockmeier.com/companys/KAPP-CHEMIE/Brochures_Flyers/Company_brochure_KAPP-CHEMIE.pdf", "PDF p.3", "Company brochure"),
 ("S21", "Pulcra Chemicals - Unternehmen / About (Facts and figures)", "Fashion Chemicals GmbH & Co. KG (Pulcra Chemicals)", "accessed 2026-11-30",
  "https://www.pulcra-chemicals.com/unternehmen/?lang=en", "Web page section 'Facts and figures'", "Company web page"),
 ("S22", "Pulcra Chemicals - Sustainability", "Fashion Chemicals GmbH & Co. KG (Pulcra Chemicals)", "accessed 2026-11-30",
  "https://www.pulcra-chemicals.com/nachhaltigkeit/?lang=en", "RSPO paragraph names Fashion Chemicals GmbH & Co KG as holding company; ISO 50001 certificate listed", "Company web page"),
 ("S23", "Plattform für Abwärme - Datentabelle (Version 1.3, Stand 01.10.2026; CC BY 4.0)", "Bundesstelle für Energieeffizienz (BfEE) at BAFA", "2026-10-01",
  "https://www.bfee-online.de/SharedDocs/Downloads/BfEE/DE/Effizienzpolitik/pfa_datentabelle_excel.xlsx?__blob=publicationFile&v=29", "Sheet 'Abwärmepotentiale' (24,196 potentials, 209 TWh/a); rows cited by Excel row number", "Government dataset"),
 ("S24", "Energieeffizienzgesetz (EnEfG) § 17 Plattform für Abwärme", "Bundesministerium der Justiz / gesetze-im-internet.de", "2023 (as amended)",
  "https://www.gesetze-im-internet.de/enefg/__17.html", "Legal text", "Legislation"),
 ("S25", "Entwicklung der spezifischen Treibhausgas-Emissionen des deutschen Strommix in den Jahren 1990-2025 (Climate Change 16/2026)", "Icha, P. and Lauf, T. / Umweltbundesamt", "2026-03",
  "https://www.umweltbundesamt.de/system/files/medien/11850/publikationen/2026-03/16_2026_CC.pdf", "Table 1 (PDF p.11-12), Table 2 (PDF pp.14-16), Table 4 (PDF p.24)", "Government report"),
 ("S26", "Infoblatt KfW-Energieeffizienzprogramm - Produktionsanlagen/-prozesse: CO2-Faktoren (Bestellnr. 600 000 5200)", "KfW Bankengruppe", "2024-10-24",
  "https://www.kfw.de/PDF/Download-Center/F%C3%B6rderprogramme-(Inlandsf%C3%B6rderung)/PDF-Dokumente/6000005200_Infoblatt_CO2_Faktoren.pdf", "Table 'CO2-Faktoren für Energieträger', p.2 (factors refer to net calorific value)", "Government programme document"),
 ("S27", "Pressemitteilungen Erdgas- und Strompreise (Nr. 128/2024, 375/2024, 123/2025, 354/2025, 111/2026, 345/2026)", "Statistisches Bundesamt (Destatis)", "2024-03 to 2026-09",
  "https://www.destatis.de/DE/Presse/Pressemitteilungen/2025/09/PD25_354_61243.html", "Statistic 61243; non-household averages excl. VAT and recoverable taxes; other release URLs follow pattern PDyy_nnn_61243", "Official statistics"),
 ("S28", "Industrie verbraucht im Jahr 2025 wieder weniger Energie (Pressemitteilung Nr. 400/2026)", "Statistisches Bundesamt (Destatis)", "2026-11",
  "https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/11/PD26_400_435.html", "Chemical industry = 28.6% of industrial energy use 2025; 35.3% non-energy use", "Official statistics"),
 ("S29", "Commission Recommendation 2003/361/EC concerning the definition of micro, small and medium-sized enterprises", "European Commission, OJ L 124, 20.5.2003, p.36-41", "2003-05-06",
  "https://eur-lex.europa.eu/eli/reco/2003/361/oj", "Annex Art. 2-6 (thresholds; partner/linked enterprises)", "EU legislation"),
 ("S30", "Plattform für Abwärme (platform page)", "BfEE", "accessed 2026-11-30",
  "https://www.bfee-online.de/BfEE/DE/Effizienzpolitik/Plattform_fuer_Abwaerme/plattform_fuer_abwaerme_node.html", "Platform description, thresholds and data download", "Government web page"),
 ("S31", "Brennstoffemissionshandelsgesetz (BEHG) § 10 Veräußerung von Emissionszertifikaten", "gesetze-im-internet.de", "as amended",
  "https://www.gesetze-im-internet.de/behg/__10.html", "Fixed prices 2021-2025; auctions from 2026 (corridor 55-65 EUR)", "Legislation"),
 ("S32", "Nachhaltigkeitsbericht 2013 Follmann Chemie", "Follmann Chemie GmbH", "2014",
  "http://www.follmann.com/fileadmin/pdf/Nachhaltigkeitsbericht_2013_web.pdf", "Internet Archive snapshot 20150105170428; p.4 'Daten 2013'", "Company sustainability report"),
]

# ----------------------------------------------------------------------------
# COMPANY RECORDS
# ----------------------------------------------------------------------------
WB = "Worlée-Chemie GmbH: plants Lauenburg & Lübeck + Hamburg HQ (ChemieHandel, WorléeCosmetics); GRI 302-1 'within the organisation'"
R = []
def add(*t): R.append(t)

# ---- Worlée: energy (GRI 302-1) ------------------------------------------
w = {  # year: (fuel_nonren_kWh, fuel_ren_kWh, elec_kWh, purchased_heat_kWh, total_GJ, int_kWh_per_kg, src, page)
 2016: (23227933, 0, 8749063, 1210915, 119476, 0.587, "S01", "p.38"),
 2017: (23539729, 0, 9019395, 504128, 119028, 0.575, "S01", "p.38"),
 2018: (22191039, 0, 9356759, 1173, 113576, 0.605, "S02", "p.3 (also S01 p.38)"),
 2019: (21834088, 0, 9016825, 0, 111063, 0.654, "S03", "p.3 (also S02 p.3)"),
 2020: (20148585, 0, 8708503, 512090, 105729, 0.564, "S04", "p.2 (also S02, S03)"),
 2021: (18024579, 0, 8402366, 1837546, 101752, 0.537, "S04", "p.2 (revised; also S03)"),
 2022: (16675414, 0, 7978296, 1173163, 92976, 0.660, "S04", "p.2 (also S03)"),
 2023: (16017242, 0, 7325805, 917452, 87338, 0.728, "S04", "p.2"),
}
for y, (fu, fr, el, ht, tot, it, s, p) in w.items():
    add("Worlée-Chemie", y, "fuel_nonrenewable", fu, "kWh (Hi)", WB, "Reported", s, p, "A",
        "Fuels = natural gas + heating oil + LPG + company-car fuels + resin-solvent mixture (HLMG) burned in thermal oxidiser; natural gas NOT reported separately")
    add("Worlée-Chemie", y, "fuel_renewable", fr, "kWh (Hi)", WB, "Reported", s, p, "A", "")
    add("Worlée-Chemie", y, "electricity", el, "kWh", WB, "Reported", s, p, "A", "Predominantly renewable electricity since 2017 (small auxiliary connections grey power)")
    add("Worlée-Chemie", y, "purchased_heat", ht, "kWh", WB, "Reported", s, p, "A" if y != 2018 else "B",
        "Process heat bought from a biogas plant at Lauenburg" + ("; 2018 value printed as '1.173' kWh - consistent with reported total, but unusually low (biogas plant technical problems)" if y == 2018 else ""))
    add("Worlée-Chemie", y, "total_energy_reported", tot, "GJ", WB, "Reported", s, p, "A", "Reported total; equals fuels + electricity + purchased heat")
    add("Worlée-Chemie", y, "energy_intensity_reported", it, "kWh/kg product", WB, "Reported (company-calculated)", s, p, "A", "Total energy within organisation / production quantity")
# superseded first-publication values for 2021 (S02)
add("Worlée-Chemie", 2021, "fuel_nonrenewable", 18013155, "kWh (Hi)", WB, "Reported - superseded", "S02", "p.3", "B", "Revised to 18,024,579 in S03/S04")
add("Worlée-Chemie", 2021, "purchased_heat", 1387546, "kWh", WB, "Reported - superseded", "S02", "p.3", "B", "Revised to 1,837,546 in S03/S04")
add("Worlée-Chemie", 2021, "total_energy_reported", 101711, "GJ", WB, "Reported - superseded", "S02", "p.3", "B", "Revised to 101,752 GJ")

# ---- Worlée: GHG (GRI 305) -------------------------------------------------
g = {2016: (5063, 2868.00, 0.140, "S01", "p.40"), 2017: (5064, 41.04, 0.089, "S01", "p.40"),
     2018: (4753, 34.19, 0.092, "S02", "p.4"), 2019: (4818, 33.36, 0.103, "S03", "p.4"),
     2020: (4286, 36.60, 0.083, "S04", "p.3"), 2021: (3731, 17.65, 0.071, "S04", "p.3"),
     2022: (3834, 15.58, 0.098, "S04", "p.3"), 2023: (3909, 27.80, 0.118, "S04", "p.3")}
for y, (s1, s2, gi, s, p) in g.items():
    add("Worlée-Chemie", y, "scope1", s1, "t CO2e", WB, "Reported", s, p, "A", "All fuels incl. HLMG (factor of heavy fuel oil); UBA ZuV 2012 factors; not ETS-regulated")
    add("Worlée-Chemie", y, "scope2", s2, "t CO2e", WB, "Reported", s, p, "A", "Method (market/location) not stated; low values reflect green electricity since 2017")
    add("Worlée-Chemie", y, "ghg_intensity_reported", gi, "kg CO2e/kg product", WB, "Reported (company-calculated)", s, p, "A", "(Scope1+Scope2)/production")
add("Worlée-Chemie", 2023, "scope1_note", None, "-", WB, "Reported (qualitative)", "S04", "p.3", "A", "Slight increase in fuel emissions due to fuel switch to light heating oil following the Ukraine war")

# ---- Worlée: company size --------------------------------------------------
for y, n, s, p in [(2016, 279, "S01", "p.40"), (2017, 309, "S01", "p.40 (p.7 chart: 310)"), (2018, 334, "S01", "p.40"),
                   (2020, 311, "S04", "p.5"), (2021, 305, "S04", "p.5"), (2022, 297, "S04", "p.5"), (2023, 299, "S04", "p.5")]:
    add("Worlée-Chemie", y, "employees_headcount", n, "persons (31.12.)", "Worlée-Chemie GmbH (Lauenburg, Hamburg, Lübeck)", "Reported", s, p, "A", "")
for y, v in [(2016, 128), (2017, 138), (2018, 126)]:
    add("Worlée-Chemie", y, "turnover", v, "EUR million", "Worlée-Chemie GmbH", "Reported", "S01", "p.7 (bar chart 'Entwicklung Gesamtumsatz')", "B", "Read from labelled bar chart")
add("Worlée-Chemie", 2018, "energy_management", None, "-", WB, "Reported (qualitative)", "S01", "p.21", "A",
    "ISO 50001 energy management; ISO 14001 (2015 revision) since spring 2018; energy use reduced by insulation, heat recovery and efficient drives; thermal oxidiser cleans process exhaust AND produces process heat from residues")
add("Worlée-Chemie", 2017, "energy_project", None, "-", WB, "Reported (qualitative)", "S01", "p.23", "A",
    "Energy Scouts (apprentices) found nitrogen-network leaks at Lauenburg (ultrasound); Lübeck: energy metering system + LED lighting (>50% lighting electricity reduction)")

# ---- Worlée: waste heat register (actual site data, PfA) ------------------
WL = "Worlée-Chemie GmbH & Co. KG, Werk Lauenburg (21481 Lauenburg)"
for row, name, kwh, kw, t, rng, h, wk, avail, notes in [
    (23902, "6D30", 331351, 213, 188, ">=110 °C", 24, "Nein", "5 Tage 24 Std", "Regulation: NICHT_NACHRUESTBAR"),
    (23903, "6T30", 677437, 83, 131, ">=110 °C", 24, "Ja", "7 Tage 24 Std", "Regulation: NICHT_NACHRUESTBAR; 'Anlage wird in den nächsten Jahren ersetzt'"),
    (23904, "6L10CN04", 457448, 56, 90, "90 - 110 °C", 24, "Ja", "7 Tage 24 Std", "Heat recovery from a compressor; regulation NACHRUESTBAR; if own heat use takes 100% of max. load no capacity left for third parties")]:
    for ind, val, unit in [("wasteheat_annual", kwh, "kWh/a"), ("wasteheat_max_kw", kw, "kW"), ("wasteheat_avg_temp", t, "°C")]:
        add("Worlée-Chemie", 2026, ind + "|" + name, val, unit, WL, "Reported (statutory EnEfG §17 report)", "S23", f"Excel row {row}", "A",
            f"Temperature band {rng}; avg. daily availability {h} h; weekend {wk}; availability {avail}; {notes}")

# ---- Follmann: series A (sustainability reports; Minden site, purchased energy) ----
FB = "Follmann Chemie GmbH, production site Minden (energy purchased 'Bezug'; excl. company cars)"
fa = {2015: (19748, 212, 582, 4852, 25394, "S05", "p.25"), 2016: (19590, 240, 610, 4880, 25320, "S05", "p.25"),
      2017: (21377, 238, 659, 4628, 27086, "S05", "p.25"),
      2019: (21263, 214, 547, 5641, 27665, "S08", "p.23"), 2020: (18385, 146, 501, 6035, 25067, "S09", "p.23 (also S08)"),
      2021: (22500, 194, 579, 6089, 29362, "S09", "p.23 (also S08)"), 2022: (21118, 157, 507, 5122, 26905, "S09", "p.23")}
for y, (gas, oil, lpg, el, tot, s, p) in fa.items():
    for ind, v in [("natural_gas", gas), ("heating_oil_diesel", oil), ("lpg", lpg), ("electricity_purchased", el), ("total_energy_reported", tot)]:
        add("Follmann Chemie", y, ind, v, "MWh", FB, "Reported", s, p, "A",
            "Gas used in energy station (2 CHP + steam boilers + absorption chiller), RTO support firing and space heating" if ind == "natural_gas" else "")
for ind, v in [("natural_gas", 22.5), ("heating_oil_diesel", 0.2), ("lpg", 0.6), ("electricity_purchased", 4.6), ("total_energy_reported", 27.9)]:
    add("Follmann Chemie", 2018, ind, v, "GWh", FB, "Reported (rounded)", "S07", "p.25 (also S06 p.25)", "B", "2018 only published rounded to 0.1 GWh")
for y, v, s, p in [(2019, 3496, "S08", "p.23"), (2020, 2779, "S09", "p.23"), (2021, 3160, "S09", "p.23"), (2022, 3418, "S09", "p.23")]:
    add("Follmann Chemie", y, "electricity_chp_selfgen", v, "MWh", FB, "Reported", s, p, "A", "Own generation in two heat-led gas CHP units (fuel already in natural_gas)")
for y, v in [(2020, 21), (2021, 17), (2022, 22.1 + 62.4)]:
    add("Follmann Chemie", y, "electricity_pv_selfgen", v, "MWh", FB, "Reported", "S09", "p.23", "A", "2022 = PV H40 22.1 + PV Werk II 62.4")

# CO2 (series A)
fc = {2016: (3957, 65, 143, 2591, 6756, "S06", "p.22"), 2017: (4318, 64, 155, 2454, 6991, "S06", "p.22"),
      2018: (4454, 63, 146, 2466, 7220, "S07", "p.22 (also S06)"), 2019: (4323, 57, 128, 2722, 7230, "S08", "p.20 (also S07)"),
      2020: (3721, 38, 120, 2817, 6696, "S09", "p.20 (also S07, S08)"), 2021: (4581, 52, 136, 2276, 7045, "S09", "p.20"),
      2022: (4266, 42, 119, 0, 4427, "S09", "p.20")}
for y, (sg, so, sl, s2, st, s, p) in fc.items():
    add("Follmann Chemie", y, "scope1_natural_gas", sg, "t CO2", FB, "Reported", s, p, "A", "")
    add("Follmann Chemie", y, "scope1_oil_diesel", so, "t CO2", FB, "Reported", s, p, "A", "")
    add("Follmann Chemie", y, "scope1_lpg", sl, "t CO2", FB, "Reported", s, p, "A", "")
    add("Follmann Chemie", y, "scope2", s2, "t CO2", FB, "Reported", s, p, "A", "Purchased electricity; UBA grid-mix factor; 0 from 2022 (certified green electricity = market-based)")
    add("Follmann Chemie", y, "co2_total_reported", st, "t CO2", FB, "Reported", s, p, "A" if y != 2018 else "B",
        "Printed total 7,220 t exceeds sum of printed components (7,129 t) by 91 t - inconsistency in S06 and S07" if y == 2018 else "")
add("Follmann Chemie", 2021, "scope2", 2841, "t CO2", FB, "Reported - superseded", "S08", "p.20", "B", "Revised to 2,276 t in S09 (2,278 t in S10)")
add("Follmann Chemie", 2021, "co2_total_reported", 7610, "t CO2", FB, "Reported - superseded", "S08", "p.20", "B", "Revised to 7,045 t in S09")
for y, v, s, p, note in [(2015, 0.116, "S05", "p.25", "old KPI basis"), (2016, 0.114, "S05", "p.25", "old KPI basis"), (2017, 0.113, "S05", "p.25", "old KPI basis; KPI declared non-comparable from 2018 (new construction-chemicals plant)"),
                         (2018, 0.124, "S06", "p.25", ""), (2019, 0.128, "S08", "p.23", ""), (2020, 0.124, "S08", "p.23", "S07 and S09 print 0.123"),
                         (2021, 0.127, "S09", "p.23", ""), (2022, 0.079, "S09", "p.23", "Drop mainly due to green electricity (Scope 2 = 0)")]:
    add("Follmann Chemie", y, "co2_per_t_product_reported", v, "t CO2/t product", FB, "Reported (company-calculated)", s, p, "B", note)

# ---- Follmann: series B (DNK; Minden incl. company cars; CHP electricity shown separately) ----
FD = "Follmann Chemie GmbH, Minden site incl. German company vehicles (DNK GRI SRS-302-1); total excludes CHP electricity to avoid double counting"
fb = {2021: (32452, 9247, 6076, 3160, 17, -6, 22630, 10266, 12364, 194, 579, 2963, "S10"),
      2022: (29814, 8547, 5123, 3418, 30, -24, 20836, 10987, 9849, 157, 507, 3190, "S10"),
      2023: (27940, 8152, 4934, 3179, 106, -67, 18804, 10164, 8640, 147, 465, 3576, "S11"),
      2024: (28549, 8485, 5327, 3120, 100, -61, 18778, 10088, 8690, 158, 503, 3764, "S11"),
      2025: (28555, 8618, 5451, 3106, 112, -51, 19205, 10008, 9197, 112, 481, 3280, "S11")}
names = ["total_energy_reported", "electricity_total_use", "electricity_purchased", "electricity_chp_selfgen", "electricity_pv_selfgen",
         "electricity_fed_in", "natural_gas", "natural_gas_to_chp", "natural_gas_to_boilers_heating", "heating_oil_diesel", "lpg", "vehicle_fuels"]
for y, vals in fb.items():
    s = vals[-1]
    for ind, v in zip(names, vals[:-1]):
        add("Follmann Chemie", y, ind + "|DNK", v, "MWh", FD, "Reported", s, "GRI SRS-302-1 table" + (" (PDF p.32)" if s == "S10" else ""), "A",
            "Gas on gross calorific value (Brennwert, Hs) per S11 footnote" if ind.startswith("natural_gas") else
            ("Vehicle fuels partly overlap 'electricity purchased' (EV charging) per S11 footnote" if ind == "vehicle_fuels" else ""))
add("Follmann Chemie", 2023, "vehicle_fuels|DNK", 3563, "MWh", FD, "Reported - superseded", "S10", "GRI SRS-302-1 table", "B", "Revised to 3,576 in S11")
add("Follmann Chemie", 2024, "group_total_energy", 31012, "MWh", "Follmann group EU, CH, UK (Minden + Sealock UK + sales companies)", "Reported", "S11", "GRI SRS-302-1", "B", "S10 printed 30,973 MWh; first year of group-wide collection; higher uncertainty outside Minden")
add("Follmann Chemie", 2025, "group_total_energy", 31247, "MWh", "Follmann group EU, CH, UK", "Reported", "S11", "GRI SRS-302-1", "B", "")
fg = {2021: (5117, 4132, 52, 136, 797, 2278, None, "S10"), 2022: (4866, 3848, 42, 119, 857, 0, None, "S10"),
      2023: (4503, 3408, 39, 111, 945, 0, 1579, "S11"), 2024: (4575, 3417, 42, 120, 996, 0, 1587, "S11"),
      2025: (4667, 3497, 30, 115, 863, 0, 1593, "S11")}
for y, (s1, gas, oil, lpg, veh, s2m, s2l, s) in fg.items():
    for ind, v in [("scope1", s1), ("scope1_natural_gas", gas), ("scope1_oil_diesel", oil), ("scope1_lpg", lpg), ("scope1_vehicles", veh), ("scope2_market", s2m), ("scope2_location", s2l)]:
        if v is None: continue
        add("Follmann Chemie", y, ind + "|DNK", v, "t CO2e", FD, "Reported", s, "GRI SRS-305-1/305-2 table", "A",
            "Factors: BMWK 'Informationsblatt CO2-Faktoren' (status 20.05.2025)" if ind == "scope1" else "")
add("Follmann Chemie", 2025, "scope1_refrigerant_leaks|DNK", 162, "t CO2e", FD, "Reported", "S11", "GRI SRS-305-1", "B", "Column alignment in DNK web table: 2024 = 0, 2025 = 162")
add("Follmann Chemie", 2024, "group_scope12", 5093, "t CO2e", "Follmann group EU, CH, UK", "Reported", "S11", "GRI SRS-305", "B", "S10 printed 5,100")
add("Follmann Chemie", 2025, "group_scope12", 5172, "t CO2e", "Follmann group EU, CH, UK", "Reported", "S11", "GRI SRS-305", "B", "GHG intensity 23.1 t CO2e/EUR m")
add("Follmann Chemie", 2024, "energy_savings_measures", 224.6, "MWh/a (expected)", "Minden + Sealock", "Reported (company estimate)", "S10", "GRI SRS-302-4", "B",
    "Compressed air 53.1 (leaks 24.8, pressure 13.6, Sealock compressor 14.7); LED 48.9; plant modernisation 122.6 - all electricity")
add("Follmann Chemie", 2025, "energy_savings_measures", 340.8, "MWh/a (expected)", "Minden + Sealock", "Reported (company estimate)", "S11", "GRI SRS-302-4", "B",
    "Incl. replacement of gas heating by heat pump: 211.0 MWh gas; compressors 104.4; LED 8.3")
# Follmann company size
for y, ind, v, unit, s, p, q, note in [
    (2013, "turnover", 104, "EUR million", "S32", "p.4", "A", "Follmann Chemie (Minden) 'Daten 2013'"),
    (2013, "employees_headcount", 336, "persons", "S32", "p.4", "A", ""),
    (2013, "production_volume", 52400, "t", "S32", "p.4", "A", ""),
    (2017, "turnover", 200, "EUR million", "S05", "p.20", "B", "'Umsatzziel von 200 Mio. Euro ... erreicht' (group)"),
    (2017, "employees_headcount", 700, "persons (>)", "S05", "p.20", "B", ">700 group, c.500 Minden"),
    (2017, "production_volume", 60000, "t", "S05", "p.20", "B", "'Produktionsziel von 60.000 t erreicht'"),
    (2018, "turnover", 200, "EUR million", "S06", "p.17", "B", "group"), (2018, "employees_headcount", 780, "persons", "S06", "p.17", "A", "group; Minden 500"),
    (2020, "turnover", 200, "EUR million (>)", "S07", "p.17", "B", "group"), (2020, "employees_headcount", 800, "persons (>)", "S07", "p.17", "B", "group; Minden >500"),
    (2020, "production_volume", 60000, "t (>)", "S07", "p.17", "B", "group (Minden, Andover, Russia)"),
    (2021, "turnover", 220, "EUR million (>)", "S08", "p.15", "B", "group"), (2021, "employees_headcount", 900, "persons", "S08", "p.15", "B", "group; Minden >550"),
    (2022, "turnover", 250, "EUR million (>)", "S09", "p.15", "B", "group"), (2022, "employees_headcount", 900, "persons (>)", "S09", "p.15", "B", "group; Minden >500"),
    (2022, "production_volume", 60000, "t (>)", "S09", "p.15", "B", "group"),
    (2024, "turnover", 252.1, "EUR million", "S10", "general information (PDF p.1)", "A", "Follmann Chemie Gruppe"),
    (2024, "employees_headcount", 942, "persons (annual mean)", "S10", "general information (PDF p.1)", "A", "group")]:
    add("Follmann Chemie", y, ind, v, unit, "Follmann Chemie Gruppe" if "group" in note or y >= 2017 else "Follmann Chemie GmbH", "Reported", s, p, q, note)
add("Follmann Chemie", 2015, "process_description", None, "-", "Minden site", "Reported (vendor case study)", "S12", "web article", "B",
    "Energy station commissioned Dec 2014: CHP-1 357 kWel/529 kWth (288 kW engine jacket), eta 89.8%; CHP-2 240 kWel/370 kWth (220 kW jacket), eta 91.1%; "
    "5-pass steam boiler (2 passes CHP exhaust, 3 gas-fired) up to 3,500 kg/h; 1,000 kg/h standby boiler; old boiler 2,000 kg/h; peak steam demand 2,500 kg/h; "
    "peak electricity demand 1.8 MW; absorption chiller for cooling exothermic polymerisation reactors; heat & cold stores; batch polymerisation 5-8 h; "
    "steam users: polymerisation reactors (units 42-44, 47 adhesives) and container washing plant; site output 60,000 t (2014)")
add("Follmann Chemie", 2015, "permit_record", None, "-", "Minden, Heinrich-Follmann-Str. 1", "Reported (government)", "S13", "pp.1-2", "A",
    "Energy station permitted under §4 BImSchG (25.02.2014, Az. 700-53.0041/13/1.2.3.2); inspection 16.12.2015: no deficiencies")

# ---- Dr. Weigert (DNK) ------------------------------------------------------
DW = "Chemische Fabrik Dr. Weigert GmbH & Co. KG, Hamburg site (Germany); 'handelsrechtlicher Konsolidierungskreis'"
for y, ind, v, unit, s, p, q, note in [
    (2022, "diesel", 174407, "litre", "S14", "GRI SRS-302-1 a", "A", "Company states approx. 6,262.08 GJ; company cars may be used privately (no split)"),
    (2022, "electricity", 1799.09, "MWh", "S14", "GRI SRS-302-1 c.i", "A", "100% green electricity"),
    (2022, "natural_gas", 3146.95, "MWh", "S14", "GRI SRS-302-1 c.ii", "A", "'Heizenergieverbrauch ... (Erdgas)' - calorific basis not stated"),
    (2022, "total_energy_reported", 17805.71, "GJ", "S14", "GRI SRS-302-1 e", "B", "Stated as 'Ökostrom, Erdgas, Diesel' but numerically equals electricity + gas only (diesel ~6,262 GJ not included)"),
    (2022, "energy_reduction_vs_prev_year", 881, "GJ", "S14", "GRI SRS-302-4", "B", "2022 vs 2021"),
    (2022, "scope1", 1121.45, "t CO2e", "S14", "GRI SRS-305-1", "A", "Heating 612.50 + diesel 508.95; GLOBAL CLIMATE SCO2PES, ecoinvent"),
    (2022, "scope1_natural_gas", 612.50, "t CO2e", "S14", "GRI SRS-305-1", "A", ""),
    (2022, "scope1_diesel", 508.95, "t CO2e", "S14", "GRI SRS-305-1", "A", ""),
    (2022, "scope2_market", 0.0, "t CO2e", "S14", "GRI SRS-305-2", "A", "Green electricity, market-based"),
    (2022, "ghg_total_scope123", 28551.64, "t CO2e", "S14", "Criterion 13 / SRS-305", "A", "Scope 3.1 chemicals 16,266.01; plastics 5,450.92; 3.4 upstream truck 3,065.46; 3.9 downstream truck 1,474.11"),
    (2023, "diesel", 175900, "litre", "S15", "GRI SRS-302-1 a", "A", "approx. 6,296.22 GJ"),
    (2023, "electricity", 1672.62, "MWh", "S15", "GRI SRS-302-1 c.i", "A", "green electricity; company converts to approx. 6,022.8 GJ"),
    (2023, "natural_gas", 2633.53, "MWh", "S15", "GRI SRS-302-1 c.ii", "B", "Company states 'approx. 9,800.7 GJ' - inconsistent with 2,633.53 MWh x 3.6 = 9,480.7 GJ"),
    (2023, "total_energy_reported", 15823.5, "GJ", "S15", "GRI SRS-302-1 e", "B", "Electricity + gas only (excl. diesel); uses 9,800.7 GJ for gas"),
    (2023, "scope1", 1898.57, "t CO2e", "S15", "GRI SRS-305-1", "B", "+777 t vs 2022 although gas and diesel use fell - breakdown not published; treat with caution"),
    (2023, "scope2_market", 0.0, "t CO2e", "S15", "GRI SRS-305-2", "A", ""),
    (2023, "ghg_total_scope123", 26900.01, "t CO2e", "S15", "GRI SRS-305", "A", ""),
    (2023, "employees_band", None, "250-499 persons", "S15", "Allgemeine Informationen", "A", "DNK size band"),
    (2022, "target_electricity_intensity", 0.063, "MWh/t product (2022 baseline)", "S16", "p.7", "A", "Target 0.05 MWh/t by 2026"),
    (2022, "target_ghg_per_turnover", 274, "kg CO2e/TEUR turnover (Scope 1-3, 2022 baseline)", "S16", "p.7", "A", "Target 250 kg/TEUR by end 2026"),
    (2022, "target_water_intensity", 1.0, "m3/t product (>1, 2022 baseline)", "S16", "p.7", "B", "Target 0.8 m3/t by 2026"),
]:
    add("Dr. Weigert", y, ind, v, unit, DW, "Reported" if not ind.startswith("target") else "Reported target/baseline", s, p, q, note)
add("Dr. Weigert", 2026, "energy_project", None, "-", DW, "Reported (qualitative)", "S16", "p.8", "B",
    "Heat recovery integrated in laboratory ventilation exhaust: lab-wing electricity use cut by more than half (no MWh given); switch to 100% green electricity avoids approx. 720 t CO2/a")

# ---- KAPP-Chemie (STOCKMEIER VSME report, FY 2024/25) ----------------------
KB = "KAPP-Chemie (STOCKMEIER division/entity), Miehlen DE (+ USA entity listed); FY 1 Mar 2024 - 28 Feb 2025"
for ind, v, unit, note in [
    ("turnover", 38.529, "EUR million", "EUR 38,529,000"), ("employees_headcount", 87, "persons", "all 87 employed in Germany"),
    ("tonnage_handled_total", 24128, "t", "Sum of goods handled (warehouse 22,545 + direct 1,583) - NOT production volume"),
    ("electricity_renewable", 236, "MWh", ""), ("electricity_nonrenewable", 0, "MWh", ""), ("electricity", 236, "MWh", ""),
    ("natural_gas", 1314, "MWh", "calorific basis not stated"), ("lpg", 17, "MWh", ""), ("heating_oil_diesel", 0, "MWh", "oil 0; diesel stationary 0"),
    ("wood_pellets", 832, "MWh", "biomass"), ("vehicle_fuels", 366, "MWh", "diesel mobile 366; gasoline 0; biodiesel 0"),
    ("total_fuel", 2530, "MWh", ""), ("total_energy_reported", 2766, "MWh", "electricity + fuels"),
    ("energy_intensity_reported", 115, "kWh/t handled", "per tonnage handled, not per tonne produced"),
    ("scope1", 342, "t CO2e", ""), ("scope2_location", 74, "t CO2e", "location-based (although electricity reported 100% renewable)"),
    ("scope3", 13512, "t CO2e", "extrapolated from 2023-24 Scope 3 and 2024-25 tonnage"), ("water_withdrawal", 16506, "m3", "")]:
    add("KAPP-Chemie", 2024, ind, v, unit, KB, "Reported", "S18", "Appendix 1, printed pp.40-44 (PDF pp.21-23)", "A" if ind not in ("scope3",) else "B", note)
add("KAPP-Chemie", 2021, "energy_project", None, "-", "KAPP-CHEMIE, Miehlen", "Reported (qualitative)", "S19", "PDF p.7", "B", "'newly constructed combined heat and power system for KAPP-CHEMIE' - no capacity data")
add("KAPP-Chemie", 2024, "group_context", None, "-", "STOCKMEIER Group", "Reported", "S18", "PDF pp.3, 21", "A", "Group: 2,390 employees; turnover EUR 1,874,138,000; KAPP part of STOCKMEIER since 2007 (S20 p.3)")

# ---- Pulcra Chemicals ---------------------------------------------------------
PB = "Pulcra Chemicals GmbH, Geretsried (Isardamm 79-83); holding: Fashion Chemicals GmbH & Co. KG"
add("Pulcra Chemicals", 2026, "employees_headcount_group", 900, "persons (approx.)", "Pulcra Chemicals group worldwide (16 facilities)", "Reported", "S21", "Facts and figures", "B", "Approx. 190 employees at German HQ Geretsried")
add("Pulcra Chemicals", 2026, "employees_headcount_DE_site", 190, "persons (approx.)", PB, "Reported", "S21", "Facts and figures", "B", "")
PL = "Pulcra Chemicals GmbH, 82538 Geretsried"
for ind, val, unit in [("wasteheat_annual|Warmwasser 5 Abgänge", 1200000, "kWh/a"), ("wasteheat_max_kw|Warmwasser 5 Abgänge", 150, "kW"), ("wasteheat_avg_temp|Warmwasser 5 Abgänge", 150, "°C")]:
    add("Pulcra Chemicals", 2026, ind, val, unit, PL, "Reported (statutory EnEfG §17 report)", "S23", "Excel row 17784", "B",
        "Band >=110 °C; 6 h/day, no weekend; regulation of pressure/feed-in/temperature retrofittable; 'cooling water approx. 30,000 m3/a converted to 150 °C hot water at 5 outlets, approx. 6 h/day on 260 days' - "
        "NOTE: 150 kW x 6 h x 260 d = 234 MWh, inconsistent with 1,200 MWh/a reported")

# ============================================================================
# ADDENDUM (SME screening, 30.11.2026): replacement-case candidates
# ============================================================================
SOURCES += [
 ("S33", "Nachhaltigkeitsbericht nach VSME 2025 (Basis- und umfassendes Modul)", "Oemeta Chemische Werke GmbH", "2026-04",
  "https://www.oemeta.com/fileadmin/redakteure/bilder/5_The_Coolant_People/Nachhaltigkeit/VSME_DNK/VSME-Bericht_2025.pdf", "PDF p.6 (company data), p.10 (energy), p.11 (GHG), p.14 (employees)", "Company VSME report"),
 ("S34", "DNK-Erklärung Berichtsjahr 2024", "Oemeta Chemische Werke GmbH / DNK database", "2025",
  "https://datenbank2.deutscher-nachhaltigkeitskodex.de/Profile/CompanyProfile/16468/de/2024/dnk", "GRI SRS-302-1 table (2022-2024); SRS-305-1", "DNK declaration"),
 ("S35", "CSR-Bericht 2022 (structured along DNK criteria)", "Chemische Fabrik Karl Bucher GmbH", "2022-05",
  "https://www.cfkb.de/wp-content/uploads/2022/05/CSR-Bericht-2022.pdf", "p.2 (size), p.9-10 (energy measures), p.11 (energy chart), p.12 (waste heat, CO2 chart)", "Company CSR report"),
 ("S36", "Information der Öffentlichkeit (Störfall-Verordnung), 06/2026", "Chemische Fabrik Karl Bucher GmbH", "2026-06",
  "https://www.cfkb.de/wp-content/uploads/2026/06/Broschuere-Oeffentlichkeitsinformation-06-2026-ONLINE-final.pdf", "p.3 (more than 130 employees, single site)", "Company public-information brochure"),
]
OB = "Oemeta Chemische Werke GmbH, Uetersen (German parent only; foreign subsidiaries excluded)"
for y, el, rel, gas, oil, dsl, pet, tot in [(2023, 336, 245, 726, 0, 653, 164, 1062), (2024, 334, 232, 764, 2, 567, 36, 1100), (2025, 351, 242, 678, 5, 574, 40, 1035)]:
    for ind, v in [("electricity", el), ("electricity_renewable", rel), ("natural_gas", gas), ("heating_oil_diesel", oil), ("vehicle_fuels", dsl + pet), ("total_energy_reported", tot)]:
        add("Oemeta Chemische Werke", y, ind + "|VSME", v, "MWh", OB, "Reported", "S33", "PDF p.10 (printed p.9)", "A",
            "Total = electricity + gas + oil (vehicle fuels excluded); heat pumps since 2025 raised electricity, cut gas" if ind == "total_energy_reported" else
            ("Heating oil printed in kWh (0 / 2,000 / 5,000 kWh)" if ind == "heating_oil_diesel" else ("Diesel + petrol" if ind == "vehicle_fuels" else "")))
for y, el, heat, gas_m3, fuels, tot, gen in [(2022, 336, 735, 64728, 773, 1869, 103.5), (2023, 335, 680, 60312, 814, 1863, 102.047), (2024, 344, 538, 64038, 747, 1855, 194.113)]:
    for ind, v, u in [("electricity", el, "MWh"), ("heat_consumption", heat, "MWh"), ("natural_gas_volume", gas_m3, "m3"), ("vehicle_fuels", fuels, "MWh"), ("total_energy_reported", tot, "MWh"), ("electricity_selfgen_pv_chp", gen, "MWh")]:
        add("Oemeta Chemische Werke", y, ind + "|DNK", v, u, OB + "; DNK boundary incl. vehicle fuels", "Reported", "S34", "GRI SRS-302-1 table", "B",
            "DNK and VSME series differ (e.g. 2024 electricity 344 vs 334 MWh; DNK total incl. vehicle fuels) - do not splice without reconciliation" if ind == "total_energy_reported" else "")
for y, s1, s2 in [(2019, 408, 115), (2023, 338, 33), (2024, 348, 7), (2025, 295, 10)]:
    add("Oemeta Chemische Werke", y, "scope1", s1, "t CO2e", OB, "Reported", "S33", "PDF p.11", "A", "2019 = base year; target -5 %/a; Scope 1 target 0 t via renewable heat (heat pumps, PV, biogas)")
    add("Oemeta Chemische Werke", y, "scope2", s2, "t CO2e", OB, "Reported", "S33", "PDF p.11", "A", "")
add("Oemeta Chemische Werke", 2025, "turnover", 38.464622, "EUR million", OB, "Reported", "S33", "PDF p.6", "A", "EUR 38,464,622")
add("Oemeta Chemische Werke", 2025, "balance_sheet_total", 30.493102, "EUR million", OB, "Reported", "S33", "PDF p.6", "A", "EUR 30,493,102")
add("Oemeta Chemische Werke", 2025, "employees_fte", 124.9, "FTE", OB, "Reported", "S33", "PDF p.6; headcount 133 at year end (p.14)", "A", "")
add("Oemeta Chemische Werke", 2025, "process_description", None, "-", OB, "Reported (qualitative)", "S33", "PDF pp.10, 12", "A",
    "Gas condensing boiler (Erdgastherme), steam boiler, gas-fired CHP, PV; heat pumps since 2025; production exhaust air cleaned by electrostatic filter")
BB = "Chemische Fabrik Karl Bucher GmbH, single site Waldstetten (Günztal)"
add("Karl Bucher", 2021, "employees_headcount", 130, "persons (approx.)", BB, "Reported", "S35", "p.2", "A", ">130 in 2026 (S36 p.3)")
add("Karl Bucher", 2021, "turnover", 60, "EUR million (approx.)", BB, "Reported", "S35", "p.2", "A", "approx. 2,800 t material produced; 3,100 t sold")
for y, tot, gas, el in [(2019, 12.4, 7.0, 5.0), (2020, 12.2, 6.0, 5.4), (2021, 12.8, 6.9, 5.5)]:
    add("Karl Bucher", y, "total_energy_reported", tot, "GWh (chart reading)", BB, "Derived (read from bar chart)", "S35", "p.11 chart", "C", "Read from bar chart, approx. +/-0.3 GWh; exact values not published")
    add("Karl Bucher", y, "natural_gas", gas, "GWh (chart reading)", BB, "Derived (read from bar chart)", "S35", "p.11 chart", "C", "Read from bar chart, approx. +/-0.3 GWh")
    add("Karl Bucher", y, "electricity", el, "GWh (chart reading)", BB, "Derived (read from bar chart)", "S35", "p.11 chart", "C", "Read from bar chart; 100% renewable electricity since autumn 2020")
add("Karl Bucher", 2022, "energy_project", None, "-", BB, "Reported (qualitative)", "S35", "pp.9-12", "B",
    "Energy management since 2014 (10,159,722 kWh saved cumulatively); target 1.5 %/a efficiency gain; waste heat heats approx. 30 % of non-production heated area; new plant expected to save approx. 420,000 kWh natural gas/a; 5,449 t CO2 saved since 2018")
for y, tot, el, gas, oil in [(2019, 3300, 1780, 1410, 90), (2020, 3330, 1890, 1220, 200), (2021, 1530, 0, 1390, 120)]:
    add("Karl Bucher", y, "co2_total_reported", tot, "t CO2 (chart reading)", BB, "Derived (read from bar chart)", "S35", "p.12 chart", "C", "Read from bar chart, approx. +/-50 t; includes electricity")
    add("Karl Bucher", y, "scope2", el, "t CO2 (chart reading)", BB, "Derived (read from bar chart)", "S35", "p.12 chart", "C", "Electricity; 0 in 2021 after switch to 100% renewable power (autumn 2020)")
    add("Karl Bucher", y, "scope1_natural_gas", gas, "t CO2 (chart reading)", BB, "Derived (read from bar chart)", "S35", "p.12 chart", "C", "")
    add("Karl Bucher", y, "scope1_oil", oil, "t CO2 (chart reading)", BB, "Derived (read from bar chart)", "S35", "p.12 chart", "C", "Diesel CO2 negligible (<50 t)")
PB2 = "Chemische Fabrik Karl Bucher GmbH, 89361 Waldstetten"
for ind, val, unit in [("wasteheat_annual|Heizung 11", 381023, "kWh/a"), ("wasteheat_max_kw|Heizung 11", 930, "kW"), ("wasteheat_avg_temp|Heizung 11", 168, "°C")]:
    add("Karl Bucher", 2026, ind, val, unit, PB2, "Reported (statutory EnEfG §17 report)", "S23", "Excel row 3458", "A", "Exhaust gas of a heating boiler; avg. 11 h/day; availability 'Rest'; approx. 410 full-load hours")
