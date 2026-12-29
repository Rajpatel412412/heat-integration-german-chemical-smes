"""
recovery_entry.py - observations recovered in the Historical Data Recovery task (30.11.2026).

Kept SEPARATE from data_entry.py: original extracted records are not overwritten.
Quality classes (recovery task scheme):
  A = directly reported numerical value
  B = calculated from directly reported values
  C = estimated from a chart / approximate graphical reading
  D = researcher-defined scenario assumption (none recorded here)
'status' = relation to the existing dataset:
  new | confirms existing | conflicts with existing | restatement of existing | boundary differs from existing
'mgroup' = availability-matrix group (energy, scope1, scope2, production, other) ; 'mstat' = matrix status (V, D, E, G, C)
"""
EXTRACTED = "2026-11-30"
WB = "https://web.archive.org/web/{ts}id_/{url}"

SOURCES_R = [
 # NB: no S44 - the DNK 2024 declaration downloaded from oemeta.com is the same document as existing S34 (DNK database); recovered 2024 GHG values cite S34
 # id, title, publisher, publication date, url (official), access route, type
 ("S37", "Nachhaltigkeitsbericht 2013-2015", "Worlée-Chemie GmbH", "2016 (not printed; report covers 2013-2015)",
  "https://www.worlee.de/fileadmin/media/general/downloads/pdf/Chemie___Kosmetik/Downloads/WORLEE_NHB_2013-2015_DE.pdf",
  "Official file; live host has expired TLS certificate -> Internet Archive snapshot 20250126155442", "Company sustainability report"),
 ("S38", "Nachhaltigkeitsbericht 2016-2018 - Supplement Kennzahlen 2019", "Worlée-Chemie GmbH", "c. 2020 (not printed)",
  "https://www.worlee.de/fileadmin/media/general/downloads/pdf/Chemie___Kosmetik/Downloads/Supplement_Nachhaltigkeitsbericht_2016-2018_Kennzahlen_2019.pdf",
  "Internet Archive snapshot 20210124130403", "Company KPI supplement (GRI)"),
 ("S39", "Nachhaltigkeitsbericht 2018-2020 (main report)", "Worlée-Chemie GmbH", "c. 2021",
  "https://www.worlee.de/fileadmin/media/general/downloads/pdf/Chemie___Kosmetik/Downloads/Nachhaltigkeitsbericht_Worlee_2018-2020DE.pdf",
  "Internet Archive snapshot 20240630130520", "Company sustainability report"),
 ("S40", "Nachhaltigkeitsbericht 2021-2023 (main report)", "Worlée-Chemie GmbH", "c. 2023",
  "https://www.worlee.de/fileadmin/media/general/downloads/pdf/Chemie___Kosmetik/Downloads/Nachhaltigkeitsbericht_Worl%C3%A9e-Chemie_2021-2023.pdf",
  "Internet Archive snapshot 20240610230223", "Company sustainability report"),
 ("S41", "Nachhaltigkeitsbericht 2019", "Follmann Chemie GmbH", "2020-06",
  "https://www.follmann.com/sites/default/files/2020-06/Nachhaltigkeitsbericht_2019_FINAL_DE.pdf",
  "Removed from official site; Internet Archive snapshot 20240630023056", "Company sustainability report"),
 ("S42", "Nachhaltigkeitsbericht DNK 2023 Follmann Chemie Gruppe", "Follmann Chemie GmbH", "2024",
  "https://nachhaltigkeit.follmann-chemie.com/Nachhaltigkeitsbericht_DNK_2023_Follmann_Chemie_Gruppe.pdf",
  "Official file (archived copy 20250408181711 used; PDF text layer repeats on every page - cite by section)", "DNK declaration"),
 ("S43", "DNK-Erklärung 2023 Oemeta Chemische Werke GmbH", "Oemeta Chemische Werke GmbH", "2024-04-11",
  "https://www.oemeta.com/fileadmin/redakteure/bilder/5_The_Coolant_People/Nachhaltigkeit/VSME_DNK/20240411_DNK_2023_Oemeta_Chemische_Werke_GmbH.pdf",
  "Live official download (text layer repeats; cite by GRI indicator)", "DNK declaration"),
 ("S45", "Company Carbon Footprint (web page)", "Oemeta Chemische Werke GmbH", "accessed 2026-11-30",
  "https://www.oemeta.com/nachhaltigkeit-ueberblick/company-carbon-footprint", "Live official web page", "Company web page"),
 ("S46", "Frühzeitige Öffentlichkeitsbeteiligung - Modernisierung (Anlage SA)", "Chemische Fabrik Karl Bucher GmbH", "2021-04",
  "https://www.cfkb.de/wp-content/uploads/2021/04/Fr%C3%BChzeitige-%C3%96ffentlichkeitsbeteiligung-Modernisierung-SA.pdf", "Live official download", "Company public-consultation notice"),
 ("S47", "Nachhaltigkeitsbericht 2025 (VSME, konsolidiert)", "Chemische Fabrik Dr. Weigert GmbH & Co. KG / DNK platform", "2026-10-15 (PDF); announced 2026-11-16",
  "https://www.deutscher-nachhaltigkeitskodex.de/vsme-reports/0066bc7b-643d-4e99-b460-a274819c941d", "Linked from official company news page (S48); DNK plausibility-checked", "VSME report"),
 ("S48", "Unser erster konsolidierter Nachhaltigkeitsbericht ist veröffentlicht! (news, 16.11.2026)", "Chemische Fabrik Dr. Weigert GmbH & Co. KG", "2026-11-16",
  "https://www.drweigert.com/de/nachhaltigkeit/detailansicht/unser-erster-konsolidierter-nachhaltigkeitsbericht-ist-veroeffentlicht", "Live official web page", "Company web page"),
 ("S49", "Pulcra Chemicals GmbH Sustainability Report 2022 (GRI)", "Pulcra Chemicals GmbH", "2024-03-01 (PDF creation date)",
  "https://www.pulcra-chemicals.com/wp-content/uploads/Pulcra-Chemicals-GmbH-Sustainability-Report-2022.pdf", "Live official download (not linked from current site navigation)", "Company sustainability report"),
 ("S50", "Sustainability Statement 2025 (according to CSRD/ESRS)", "Pulcra Chemicals GmbH", "2026-08-06 (PDF); uploaded 2026-08-07",
  "https://www.pulcra-chemicals.com/wp-content/uploads/Pulcra-2025-Sustainability-report.pdf", "Live official download (found via site media library, not linked from navigation)", "Company sustainability statement"),
 ("S51", "Sustainability Update 2022 (financial year 1 Mar 2022 - 28 Feb 2023)", "STOCKMEIER Holding", "2023",
  "https://assets.stockmeier.com/Stockmeier_Group/Documents/Responsibility/Nachhaltigkeitsbericht_2022_Update_EN_RZ.pdf", "Live official download; GROUP-LEVEL only", "Group sustainability report"),
 ("S52", "Information der Öffentlichkeit 06/2025", "Chemische Fabrik Karl Bucher GmbH", "2025-08",
  "https://www.cfkb.de/wp-content/uploads/2025/08/Broschuere-Oeffentlichkeitsinformation-06-2025-ONLINE.pdf", "Live official download", "Company public-information brochure"),
]

R = []
def add(company, year, period, variable, value, unit, std, std_unit, boundary, sid, page, quality, status, mgroup, mstat, notes=""):
    R.append(dict(company=company, reporting_year=year, period_type=period, variable=variable, original_value=value, original_unit=unit,
                  standardised_value=std, standardised_unit=std_unit, reporting_boundary=boundary, source_id=sid, page_or_section=page,
                  extraction_date=EXTRACTED, quality=quality, status=status, mgroup=mgroup, mstat=mstat, notes=notes))

# ------------------------------------------------------------------ Worlée-Chemie
WB_ = "Worlée-Chemie GmbH, company-wide (Hamburg HQ + Lauenburg & Lübeck plants)"
for y, el, gas, oil, dh, lpg, hlmg, tot in [(2013, 8360, 16116, 1665, 1404, 20, 5984, 33549), (2014, 8377, 16328, 1105, 1186, 15, 4972, 31983), (2015, 8513, 17135, 1203, 1138, 39, 4389, 32417)]:
    ctx = "" if y == 2015 else "Outside primary window (context year). "
    for var, v in [("electricity", el), ("natural_gas", gas), ("heating_oil", oil), ("purchased_heat_district", dh), ("lpg", lpg), ("resin_solvent_mixture_HLMG", hlmg), ("total_energy", tot)]:
        add("Worlée-Chemie", y, "calendar", var, v, "MWh", v, "MWh", WB_, "S37", "PDF p.47 'Unternehmensweiter Energieverbrauch in MWh'", "A", "new",
            "energy" if var in ("total_energy",) else "other", "V" if var == "total_energy" else "",
            ctx + ("District heat on net calorific basis (substituted); HLMG on heavy-fuel-oil calorific value. Company-car fuels NOT listed (included from 2016 GRI series)" if var == "total_energy" else ""))
for y, s1, s2 in [(2013, 5404.92, 921.61), (2014, 5014.30, 19.52), (2015, 5047.76, 15.09)]:
    add("Worlée-Chemie", y, "calendar", "scope1", s1, "t CO2", s1, "t CO2e", WB_, "S37", "PDF p.50 'Treibhausgasemissionen'", "A", "new", "scope1", "V",
        "Fuels only; ZuV 2012 + MRG 2007/589/EG factors")
    add("Worlée-Chemie", y, "calendar", "scope2", s2, "t CO2", s2, "t CO2e", WB_, "S37", "PDF p.50", "A", "new", "scope2", "V",
        "Green (hydro) electricity already in 2014-2015 (4,554 t CO2 avoided, p.51); see conflict log re 2016 value 2,868 t")
for y, ei, hi, s1i, s2i in [(2013, 0.173, 0.522, 0.112, 0.019), (2014, 0.168, 0.473, 0.100, 0.000), (2015, 0.161, 0.453, 0.096, 0.000)]:
    add("Worlée-Chemie", y, "calendar", "electricity_intensity", ei, "MWh/t product", ei, "MWh/t", WB_, "S37", "PDF p.48", "A", "new", "other", "")
    add("Worlée-Chemie", y, "calendar", "heat_intensity", hi, "MWh/t product", hi, "MWh/t", WB_, "S37", "PDF p.48", "A", "new", "other", "")
    add("Worlée-Chemie", y, "calendar", "scope1_intensity", s1i, "t CO2/t product", s1i, "t/t", WB_, "S37", "PDF p.51", "A", "new", "other", "")
for y, el, ei in [(2013, 8360, 0.173), (2014, 8377, 0.168), (2015, 8513, 0.161)]:
    add("Worlée-Chemie", y, "calendar", "production_derived", round(el / ei), "t", round(el / ei), "t", WB_, "S37", "PDF pp.47-48 (electricity / electricity intensity)", "B", "new", "production", "D",
        "Derived; cross-check 2015 via Scope 1 / Scope 1 intensity = 52,581 t and via heat intensity = 52,768 t (rounded KPIs)")
for y, v in [(2013, 112.9), (2014, 118.8), (2015, 122.3)]:
    add("Worlée-Chemie", y, "calendar", "turnover", v, "EUR million", v, "EUR m", "Worlée-Chemie GmbH", "S37", "PDF p.10", "A", "new", "other", "")
for y, v in [(2013, 251), (2014, 265), (2015, 269)]:
    add("Worlée-Chemie", y, "calendar", "employees", v, "persons", v, "persons", "Worlée-Chemie GmbH", "S37", "PDF p.32", "A", "new", "other", "", "p.10 also states 'approx. 300' incl. branches")
add("Worlée-Chemie", 2015, "calendar", "heat_recovery_description", None, "-", None, "", WB_, "S37", "PDF p.48", "A", "new", "other", "",
    "Waste heat of continuously running plants (e.g. air compressors) heats a warming chamber and a tank farm; heat recovery from production is 'not directly possible' because of batch operation; thermal oxidiser (TNV) is the main efficiency instrument; process heat bought from biogas CHP")
for var, v, u in [("fuel_nonrenewable", 21834088, "kWh"), ("electricity", 9016825, "kWh"), ("total_energy", 111063, "GJ"), ("scope1", 4818, "t"), ("scope2", 33.36, "t")]:
    add("Worlée-Chemie", 2019, "calendar", var, v, u, (v / 1000 if u == "kWh" else (v / 3.6 if u == "GJ" else v)), "MWh" if u in ("kWh", "GJ") else "t CO2e", WB_, "S38", "PDF p.3-4", "A",
        "confirms existing", "other", "", "First publication of 2019 values; identical to S03/S04")
add("Worlée-Chemie", 2020, "calendar", "heat_recovery_description", None, "-", None, "", WB_, "S39", "PDF p.26", "A", "new", "other", "",
    "Implemented: biogas-CHP process heat, insulation, thermal-oil network optimisation, compressed-air & nitrogen optimisation, green electricity, heat recovery from compressors and ventilation, renewal of a steam generator with steam storage. Planned: cooling-water optimisation, large PV")
add("Worlée-Chemie", 2023, "calendar", "heat_recovery_description", None, "-", None, "", WB_, "S40", "PDF p.23", "A", "new", "other", "",
    "Climate-neutrality measures (Scope 1+2 by 2030): rebuild of cooling-water supply (Lauenburg), production waste heat via heat pump for space and tank-farm heating, large PV, acquisition of neighbouring biogas plant (electricity, later biogas as fuel). Full electrification 'technically feasible' but blocked by grid capacity and power prices")

# ------------------------------------------------------------------ Follmann Chemie
FM = "Follmann Chemie GmbH, Minden site (purchased energy: electricity, gas, diesel, LPG)"
for y, v in [(2017, 26.9), (2018, 27.9), (2019, 27.8)]:
    add("Follmann Chemie", y, "calendar", "total_energy_purchased", v, "GWh", v * 1000, "MWh", FM, "S41", "PDF p.25", "A", "confirms existing", "energy", "V", "Rounded to 0.1 GWh")
for y, v in [(2017, 6991), (2018, 7220), (2019, 7230)]:
    add("Follmann Chemie", y, "calendar", "co2_total_scope12", v, "t CO2", v, "t CO2e", FM, "S41", "PDF p.22", "A", "confirms existing", "other", "")
add("Follmann Chemie", 2023, "calendar", "total_energy_purchased", 24.3, "GWh", 24300, "MWh", FM, "S42", "Kriterium 12 'Energiemanagement'", "A", "confirms existing", "energy", "V",
    "Confirms spliced series value 24,364 MWh (DNK 2025 total minus vehicles)")
add("Follmann Chemie", 2022, "calendar", "total_energy_purchased", 26.9, "GWh", 26900, "MWh", FM, "S42", "Kriterium 12", "A", "confirms existing", "energy", "V", "Matches 26,905 MWh (S09)")
for var, v in [("scope1_natural_gas", 3407), ("scope1_lpg", 111), ("scope1_oil_diesel", 39)]:
    add("Follmann Chemie", 2023, "calendar", var, v, "t CO2", v, "t CO2e", FM, "S42", "PDF p.31 (Kriterium 13)", "A", "confirms existing", "scope1", "V", "DNK 2025 prints gas 3,408 t (1 t rounding)")
for y, k, kc in [(2019, 0.128, 0.130), (2020, 0.124, 0.128), (2021, 0.127, 0.125), (2022, 0.072, 0.080), (2023, 0.070, 0.080)]:
    st = "restatement of existing" if y == 2022 else ("new" if y == 2023 else "confirms existing")
    add("Follmann Chemie", y, "calendar", "co2_per_t_product", k, "t CO2/t product", k, "t/t", FM, "S42", "PDF p.31 'Globale Kennzahl CO2-Äquivalent'", "A", st,
        "other", "",
        "2022 printed as 0.079 in S09 (2022 report) - restated to 0.072 without explanation" if y == 2022 else f"climate-adjusted {kc}")
add("Follmann Chemie", 2023, "calendar", "production_derived", round(3557 / 0.070), "t", round(3557 / 0.070), "t", FM, "S42 + S11", "Scope 1 excl. vehicles 2023 (3,557 t) / 0.070 t/t", "B", "new", "production", "D",
    "Assumes KPI uses Minden Scope 1 excl. vehicles (Scope 2 = 0); basis not stated by company")
for var, v in [("turnover_group", 250), ("turnover_follmann_sealock", 110), ("turnover_triflex", 140)]:
    add("Follmann Chemie", 2023, "calendar", var, v, "EUR million", v, "EUR m", "Follmann Chemie Gruppe", "S42", "Allgemeine Informationen", "A", "new", "other", "", "Group: >900 employees")

# ------------------------------------------------------------------ Oemeta
OE = "Oemeta Chemische Werke GmbH, Uetersen (German entity only; subsidiaries excluded)"
for var, v, u, std, su, nt in [("electricity", 376, "MWh", 376, "MWh", "renewable share 0 % (2021)"), ("electricity_selfgen_pv_chp", 92800, "kWh", 92.8, "MWh", ""),
                              ("heat_consumption", 817, "MWh", 817, "MWh", "'Wärmeverbrauch' - basis (gas-fired heat) not defined"), ("natural_gas_volume", 71860, "m3", None, "", "No calorific value given - not converted"),
                              ("vehicle_fuels", "k.A.", "MWh", None, "", "Not disclosed for 2021"), ("total_energy", "k.A.", "MWh", None, "", "Not disclosed for 2021")]:
    add("Oemeta Chemische Werke", 2021, "calendar", var, v, u, std, su, OE, "S43", "GRI SRS-302-1 table (2021-2023)", "A", "new",
        "other", "", nt + ("; total energy for 2021 not disclosed -> energy status N (electricity only)" if var == "electricity" else ""))
for var, v in [("electricity", 336), ("heat_consumption", 735), ("total_energy_incl_vehicles", 1869)]:
    add("Oemeta Chemische Werke", 2022, "calendar", var, v, "MWh", v, "MWh", OE, "S43", "GRI SRS-302-1", "A", "confirms existing", "other", "", "Identical in DNK 2024 (S34)")
for y, s1, s2, s3, src, st1, st2, st3, ex in [(2023, 343.5, 33.5, 333.3, "S43", "conflicts with existing", "confirms existing", "confirms existing", "VSME 2025 (S33): 338 / 33 / 334 t"),
                                            (2024, 310, 42.1, 466, "S34", "conflicts with existing", "conflicts with existing", "conflicts with existing", "VSME 2025 (S33): 348 / 7 / 379 t")]:
    add("Oemeta Chemische Werke", y, "calendar", "scope1", s1, "t CO2", s1, "t CO2e", OE, src, "GRI SRS-305-1", "A", st1, "scope1", "C", f"{ex}; base 2019 implied 408.3 t")
    add("Oemeta Chemische Werke", y, "calendar", "scope2", s2, "t CO2", s2, "t CO2e", OE, src, "GRI SRS-305-2", "A", st2, "scope2", "C" if y == 2024 else "V", ex)
    add("Oemeta Chemische Werke", y, "calendar", "scope3_excl_raw_materials", s3, "t CO2", s3, "t CO2e", OE, src, "GRI SRS-305-3", "A", st3, "other", "", ex + "; base 2019 = 550 t")
add("Oemeta Chemische Werke", 2025, "calendar", "ccf_scope123_excl_raw_materials", 706, "t CO2", 706, "t CO2e", OE, "S45", "web page 'Oemetas CCF 2025'", "A", "confirms existing", "other", "",
    "-367 t / -34.2 % vs 2019; VSME 2025 prints 707 t")
add("Oemeta Chemische Werke", 2025, "calendar", "heat_measures_description", None, "-", None, "", OE, "S45", "web page 'Auswahl bisheriger Maßnahmen'", "A", "new", "other", "",
    "Heat pumps heat the raw-material tank farm; air-conditioning units used in heat-pump mode instead of gas heating; PV 99.96 kWp; green electricity; LED; e-mobility")

# ------------------------------------------------------------------ KAPP-Chemie (group level only)
KG = "STOCKMEIER Group (all companies) - NOT KAPP-specific"
for fy, v in [("FY2020 (1 Mar 2020 - 28 Feb 2021)", 36621865), ("FY2021 (1 Mar 2021 - 28 Feb 2022)", 40023031), ("FY2022 (1 Mar 2022 - 28 Feb 2023)", 39818033)]:
    y = int(fy[2:6])
    add("KAPP-Chemie", y, "financial (Mar-Feb)", "group_total_energy_STOCKMEIER", v, "kWh", v / 1000, "MWh", KG, "S51", "PDF p.22 (GRI 302 KPI table)", "A", "new", "energy", "G",
        f"{fy}. Group-level only; never allocated to KAPP. KAPP-specific values exist only for FY 2024/25 (S18)")

# ------------------------------------------------------------------ Karl Bucher
KB = "Chemische Fabrik Karl Bucher GmbH, single site Waldstetten"
add("Karl Bucher", 2021, "calendar", "project_gas_saving_expected", 420000, "kWh/a (approx.)", 420, "MWh/a", KB, "S46", "PDF p.1", "A", "confirms existing", "other", "",
    "Official public-consultation notice for plant modernisation ('ca. 420.000 kWh Erdgas ... zu erwarten'); heat supply via existing heat generators and media")
add("Karl Bucher", 2021, "calendar", "material_produced", 2800, "t (approx., 'rund')", 2800, "t", KB, "S35", "p.2", "A", "new", "production", "V",
    "'rund 2800 to Material ... erzeugt' (2021); sales 3,100 t; raw materials purchased 6,800 t (p.10)")
add("Karl Bucher", 2021, "calendar", "energy_intensity_derived", round(12800 / 2800, 2), "MWh/t", round(12800 / 2800, 2), "MWh/t", KB, "S35", "p.2 & p.11 chart", "C", "new", "other", "",
    "Chart-read energy (12.8 GWh, quality C) / approx. 2,800 t - inherits chart uncertainty")
add("Karl Bucher", 2025, "calendar", "employees", ">130", "persons", 130, "persons (lower bound)", KB, "S52", "PDF p.3", "A", "new", "other", "", "")

# ------------------------------------------------------------------ Dr. Weigert
DH = "Chemische Fabrik Dr. Weigert GmbH & Co. KG - Hamburg production site only"
DG = "Dr. Weigert group, CONSOLIDATED (German parent + 10 sales subsidiaries)"
for var, v in [("total_energy", 4014), ("electricity", 1650), ("fuels", 2364)]:
    add("Dr. Weigert", 2025, "calendar", var, v, "MWh", v, "MWh", DH, "S47", "PDF p.30 (B3, VSME Abs. 29)", "A", "new", "energy" if var == "total_energy" else "other", "V" if var == "total_energy" else "",
        "Energy boundary = Hamburg site only ('Tochtergesellschaften derzeit nicht berücksichtigt'); electricity 100 % green; fuels = natural gas + diesel")
for var, v, mg in [("scope1", 4341.47, "scope1"), ("scope2_location", 801.44, "scope2"), ("scope2_market", 223.94, "other"), ("scope3", 35437.3, "other"), ("scope123_market", 40002.71, "other")]:
    add("Dr. Weigert", 2025, "calendar", var, v, "t CO2e", v, "t CO2e", DG, "S47", "PDF p.31 (B3, VSME Abs. 30/50)", "A", "boundary differs from existing", mg, "G" if mg != "other" else "",
        "CONSOLIDATED group - not comparable with German-entity Scope 1 of 2022 (1,121 t) and 2023 (1,899 t); Scope 1 (4,341 t) far exceeds what 2,364 MWh Hamburg fuels can emit (approx. 0.5 kt) -> boundary mismatch between energy and GHG")
add("Dr. Weigert", 2025, "calendar", "ccf_germany", 35880.971, "t CO2", 35880.971, "t CO2e", "Dr. Weigert Germany (Hamburg parent)", "S47", "PDF p.31", "A", "new", "other", "", "")
add("Dr. Weigert", 2024, "calendar", "ccf_germany", 37971.174, "t CO2", 37971.174, "t CO2e", "Dr. Weigert Germany (Hamburg parent)", "S47", "PDF p.31", "A", "new", "other", "", "Only 2024 figure found; no 2024 energy disclosure located")
add("Dr. Weigert", 2024, "calendar", "ccf_group", 41373.21, "t CO2", 41373.21, "t CO2e", DG, "S47", "PDF p.31", "A", "new", "other", "", "")
for var, v, u in [("turnover_consolidated", 125.607, "EUR million"), ("balance_sheet_consolidated", 60.11, "EUR million"), ("employees_group", 384, "persons"), ("employees_germany", 291, "persons")]:
    add("Dr. Weigert", 2025, "calendar", var, v, u, v, u, DG if "group" in var or "consolidated" in var else "Dr. Weigert Germany", "S47", "PDF p.6 (B1)", "A", "new", "other", "",
        "Confirms not-SME status (headcount, turnover and balance sheet all above thresholds)")
for y, e, g, f in [(2022, 0.063, 0.096, 6.06), (2023, 0.062, 0.097, 6.15), (2025, 0.057, 0.082, 4.47)]:
    add("Dr. Weigert", y, "calendar", "electricity_per_t", e, "MWh/t product", e, "MWh/t", "Dr. Weigert Germany", "S47", "PDF p.27 (targets & KPIs)", "A", "confirms existing" if y == 2022 else "new", "other", "")
    add("Dr. Weigert", y, "calendar", "gas_per_t", g, "MWh/t product", g, "MWh/t", "Dr. Weigert Germany", "S47", "PDF p.27", "A", "new", "other", "")
    add("Dr. Weigert", y, "calendar", "fuel_litres_per_t", f, "l/t product", f, "l/t", "Dr. Weigert Germany", "S47", "PDF p.27", "A", "new", "other", "")
add("Dr. Weigert", 2023, "calendar", "production_derived", round(1672.62 / 0.062), "t", round(1672.62 / 0.062), "t", "Dr. Weigert Germany", "S15 + S47", "electricity 2023 / 0.062 MWh/t", "B", "new", "production", "D",
    "Cross-check via gas: 2,633.53 / 0.097 = 27,150 t")
add("Dr. Weigert", 2025, "calendar", "production_derived", round(1650 / 0.057), "t", round(1650 / 0.057), "t", "Dr. Weigert Germany", "S47", "p.30 electricity / p.27 KPI", "B", "new", "production", "D",
    "Site electricity used with Germany KPI; cross-check via gas impossible (fuels incl. diesel)")

# ------------------------------------------------------------------ Pulcra Chemicals
PG = "Pulcra Chemicals GmbH, Geretsried site"
for y, tot, gas, dsl, el, eln, s1, s2, prod, i1, i2, it in [
        (2020, 17989237, 15019000, 142237, 2828000, 1555400, 2762, 665, 30724, 0.0899, 0.0216, 0.112),
        (2021, 19754039, 16176325, 173364, 3404350, 1872393, 2981, 800, 38400, 0.0776, 0.0208, 0.098),
        (2022, 17743231, 14368389, 145432, 3229410, 1776176, 2645, 904, 30872, 0.0857, 0.0293, 0.115)]:
    for var, v, mg in [("total_energy", tot, "energy"), ("natural_gas", gas, "other"), ("diesel", dsl, "other"), ("electricity", el, "other"), ("electricity_co2_neutral", eln, "other")]:
        add("Pulcra Chemicals", y, "calendar", var, v, "kWh", v / 1000, "MWh", PG, "S49", "PDF p.8 (printed p.7), section 4.1.1", "A", "new", mg, "V" if mg == "energy" else "",
            ("Components sum exactly to total. " if var == "total_energy" else "") + ("Research brief cites 17,311 MWh for 2022 - figure NOT located in any official document (see conflict log)" if (var == "total_energy" and y == 2022) else ""))
    add("Pulcra Chemicals", y, "calendar", "scope1", s1, "t CO2e", s1, "t CO2e", PG, "S49", "PDF p.8", "A", "new", "scope1", "V", "Natural gas + diesel combustion on site")
    add("Pulcra Chemicals", y, "calendar", "scope2", s2, "t CO2e", s2, "t CO2e", PG, "S49", "PDF p.8", "A", "new", "scope2", "V", "Purchased electricity; factor 0.23 kg/kWh (2020-21) -> 0.28 kg/kWh (2022)")
    add("Pulcra Chemicals", y, "calendar", "production_volume", prod, "metric t", prod, "t", PG, "S49", "PDF p.8", "A", "new", "production", "V", "")
    add("Pulcra Chemicals", y, "calendar", "co2_intensity_total", it, "t CO2e/t product", it, "t/t", PG, "S49", "PDF p.8", "A", "new", "other", "", f"Scope1 {i1}, Scope2 {i2}")
    add("Pulcra Chemicals", y, "calendar", "energy_intensity_derived", round(tot / 1000 / prod, 3), "MWh/t", round(tot / 1000 / prod, 3), "MWh/t", PG, "S49", "PDF p.8 (total / production)", "B", "new", "other", "")
for y, fos, nuc, ren, oil_l, gas_m3, el_fos, tot, ei, s1, s2, s3, gi in [
        (2024, 14994, 37, 1436, 14400, 1141605, 1349, 16467, 0.270, 2858, 790, 48086, 849), (2025, 16587, 0, 1431, 12789, 1315169, 1311, 18019, 0.277, 3176, 771, 23970, 429)]:
    for var, v, u, mg in [("energy_fossil_sources", fos, "MWh", "other"), ("energy_nuclear_sources", nuc, "MWh", "other"), ("energy_renewable_sources", ren, "MWh", "other"),
                          ("oil_products", oil_l, "L", "other"), ("natural_gas_volume", gas_m3, "m3", "other"), ("purchased_electricity_fossil", el_fos, "MWh", "other"), ("total_energy", tot, "MWh", "energy"),
                          ("energy_intensity_revenue", ei, "kWh/EUR net revenue", "other")]:
        add("Pulcra Chemicals", y, "calendar", var, v, u, v if u == "MWh" else None, "MWh" if u == "MWh" else "", PG + " (operational control)", "S50", "PDF p.23 'Energy consumption & mix'", "A", "new",
            mg, "V" if mg == "energy" else "", "Natural gas in m3 only - no calorific value disclosed, not converted" if var == "natural_gas_volume" else "")
    add("Pulcra Chemicals", y, "calendar", "scope1", s1, "t CO2e", s1, "t CO2e", PG, "S50", "PDF p.24 'Greenhouse gas emissions'", "A", "new", "scope1", "V", "")
    add("Pulcra Chemicals", y, "calendar", "scope2_location", s2, "t CO2e", s2, "t CO2e", PG, "S50", "PDF p.24", "A", "new", "scope2", "V", "Location-based (method per p.6); 2020-22 basis (S49) not stated")
    add("Pulcra Chemicals", y, "calendar", "scope3", s3, "t CO2e", s3, "t CO2e", PG, "S50", "PDF p.24", "A", "new", "other", "", "2025 emission factors updated - 2024/25 not comparable")
    add("Pulcra Chemicals", y, "calendar", "net_revenue_derived", round(tot * 1000 / ei / 1e6, 1), "EUR million", round(tot * 1000 / ei / 1e6, 1), "EUR m", PG, "S50", "total energy / kWh per EUR", "B", "new", "other", "",
        f"Cross-check via GHG intensity: {round((s1 + s2 + s3) / gi, 1)} EUR m")
add("Pulcra Chemicals", 2025, "calendar", "employees", 176, "persons (end of year)", 176, "persons", PG, "S50", "PDF p.8", "A", "new", "other", "", "")
add("Pulcra Chemicals", 2025, "calendar", "process_description", None, "-", None, "", PG, "S50", "PDF pp.22-23", "A", "new", "other", "",
    "Natural-gas steam generation (reaction vessels heated by steam) and a micro gas turbine (CHP) - its higher use in 2025 raised gas demand; steam pressure cut by 10 %; average batch size -12 %, operating days +5 %; heat-recovery options to be examined 'where technically feasible'")
add("Pulcra Chemicals", 2022, "calendar", "process_description", None, "-", None, "", PG, "S49", "PDF p.9", "A", "new", "other", "",
    "Measures: ISO 50001, metering, lower steam pressure to cut gas, refrigeration dryer replacing adsorption drying of compressed air, weekend slowdown, efficient motors in reactors/pumps/fans")
