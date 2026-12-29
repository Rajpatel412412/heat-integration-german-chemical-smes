"""
06_reference_list.py - writes 05_reports/Source_Register_and_References.md
(Harvard style) from data_entry.SOURCES and the Crossref-verified literature JSON.
"""
import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from config import DATA, REPORTS
from data_entry import SOURCES
from recovery_entry import SOURCES_R
SOURCES = SOURCES + SOURCES_R

ACCESSED = "accessed 30 November 2026"
# Harvard author/date labels for company & government sources (in-text key -> source id)
HARV = {
 "S01": "Worlée-Chemie GmbH (n.d.-a)", "S02": "Worlée-Chemie GmbH (n.d.-b)", "S03": "Worlée-Chemie GmbH (n.d.-c)", "S04": "Worlée-Chemie GmbH (n.d.-d)",
 "S05": "Follmann Chemie GmbH (2018)", "S06": "Follmann Chemie GmbH (2019)", "S07": "Follmann Chemie GmbH (2021)", "S08": "Follmann Chemie GmbH (2022)",
 "S09": "Follmann Chemie GmbH (2023)", "S10": "Follmann Chemie GmbH (2025)", "S11": "Follmann Chemie GmbH (2026)", "S12": "Rolls-Royce Power Systems (2015)",
 "S13": "Bezirksregierung Detmold (2016)", "S14": "Chemische Fabrik Dr. Weigert (2023)", "S15": "Chemische Fabrik Dr. Weigert (2025a)", "S16": "Chemische Fabrik Dr. Weigert (2026a)",
 "S17": "Chemische Fabrik Dr. Weigert (2025b)", "S18": "STOCKMEIER Holding SE (2025)", "S19": "STOCKMEIER Holding (2021)", "S20": "KAPP-CHEMIE GmbH & Co. KG (n.d.)",
 "S21": "Pulcra Chemicals (2026a)", "S22": "Pulcra Chemicals (2026b)", "S23": "BfEE (2026)", "S24": "EnEfG (2023)", "S25": "Icha and Lauf (2026)", "S26": "KfW (2024)",
 "S27": "Destatis (2024-2026)", "S28": "Destatis (2026)", "S29": "European Commission (2003)", "S30": "BfEE (n.d.)", "S31": "BEHG (2019)", "S32": "Follmann Chemie GmbH (2014)", "S33": "Oemeta Chemische Werke GmbH (2026)", "S34": "Oemeta Chemische Werke GmbH (2025)", "S35": "Chemische Fabrik Karl Bucher GmbH (2022)", "S36": "Chemische Fabrik Karl Bucher GmbH (2026)",
 # recovery task (30.11.2026); S44 not assigned (duplicate of S34)
 "S37": "Worlée-Chemie GmbH (n.d.-e)", "S38": "Worlée-Chemie GmbH (n.d.-f)", "S39": "Worlée-Chemie GmbH (n.d.-g)", "S40": "Worlée-Chemie GmbH (n.d.-h)",
 "S41": "Follmann Chemie GmbH (2020)", "S42": "Follmann Chemie GmbH (2024)", "S43": "Oemeta Chemische Werke GmbH (2024)", "S45": "Oemeta Chemische Werke GmbH (n.d.)",
 "S46": "Chemische Fabrik Karl Bucher GmbH (2021)", "S47": "Chemische Fabrik Dr. Weigert (2026b)", "S48": "Chemische Fabrik Dr. Weigert (2026c)",
 "S49": "Pulcra Chemicals (2024)", "S50": "Pulcra Chemicals (2026c)", "S51": "STOCKMEIER Holding (2023)", "S52": "Chemische Fabrik Karl Bucher GmbH (2025)",
}
lines = ["# Source register and reference list (Harvard)", "",
         "All URLs were accessed on 30 November 2026. Where the live file was unavailable (expired TLS certificate or removed file), the Internet Archive snapshot used is stated. "
         "Local copies of every downloaded document are in `01_sources/raw_downloads/`, page-tagged text extracts in `01_sources/text/`. "
         "Machine-readable register: `02_data/source_register.csv`; per-value page references: `02_data/company_data_long.csv`.", "",
         "## A. Company, government and data sources", ""]
for sid, title, pub, date, url, note, typ in sorted(SOURCES, key=lambda x: HARV[x[0]]):
    lines.append(f"- **[{sid}]** {HARV[sid]} *{title}*. {pub}. {typ}. Available at: {url} ({ACCESSED}). Note: {note}.")
lines += ["", "## B. Academic literature (bibliographic details verified against Crossref, 30.11.2026)", ""]
refs = json.load(open(DATA / "verified_references.json"))
def harvard(h):
    au = [a for a in h["authors"].split("; ") if a.strip(", ")]
    def fmt(a):
        fam, giv = (a.split(", ") + [""])[:2]
        ini = "".join(p[0] + "." for p in giv.replace("-", " ").split() if p)
        return f"{fam}, {ini}"
    names = [fmt(a) for a in au]
    auth = names[0] if len(names) == 1 else (" and ".join(names) if len(names) == 2 else ", ".join(names[:-1]) + " and " + names[-1])
    vol = h.get("volume") or ""; iss = f"({h['issue']})" if h.get("issue") else ""; pg = f", pp. {h['pages']}" if h.get("pages") else ""
    return f"{auth} ({h['year']}) '{h['title']}', *{h['container']}*, {vol}{iss}{pg}. doi:{h['doi']}."
for k in ["linnhoff1983", "fernandezlinnhoff", "townsend1983", "klemes2013", "klemes2018", "papapetrou2018", "forman2016", "brueckner2015", "jouhara2018",
          "schlosser2020", "arpagaus2018", "kosmadakis2019", "atkins2010", "fleiter2012", "trianni2013", "thollander2009", "brunke2014", "bunse2011"]:
    lines.append("- " + harvard(refs[k]["hits"][0]))
lines += [
 "- Kemp, I.C. (2007) *Pinch Analysis and Process Integration: A User Guide on Process Integration for the Efficient Use of Energy*. 2nd edn. Oxford: Butterworth-Heinemann. (Chapter 'Batch and time-dependent processes', pp. 257-287, doi:10.1016/b978-075068260-2.50012-2 - verified in Crossref.)",
 "- Smith, R. (2016) *Chemical Process Design and Integration*. 2nd edn. Chichester: Wiley. *(Not verifiable via Crossref - check ISBN before submission.)*",
 "- Yin, R.K. (2018) *Case Study Research and Applications: Design and Methods*. 6th edn. Thousand Oaks, CA: SAGE. *(Not verifiable via Crossref - check ISBN before submission.)*",
 "", "## C. Reference that could NOT be verified", "",
 "- **Agrawal et al. (2023)** - listed in the research proposal as 'relevant research on energy efficiency or heat integration'. Crossref searches (author 'Agrawal', 2023, with pinch / heat integration / energy efficiency / waste heat / heat exchanger terms) returned no matching work. **Do not cite until the full reference (title, journal, DOI) is supplied**; it may be a conference paper, a book chapter or a misspelt author name.",
 "", "## D. Verification log", "",
 "- Crossref query script: `03_scripts/00_verify_references.py`; raw results incl. top-3 hits per query: `02_data/verified_references.json`.",
 "- Kemp & Deakin (1989), Chem. Eng. Res. Des. 67 - not indexed in Crossref; the method is cited via Kemp (2007).",
]
(REPORTS / "Source_Register_and_References.md").write_text("\n".join(lines) + "\n")
print("written", REPORTS / "Source_Register_and_References.md", len(lines), "lines")
