# ESDD and impact due diligence toolkit

A full environmental, social and impact due diligence for a private equity style investment, run end to end on a fictional company. It covers the exclusion screen, a document request list, findings mapped to the eight IFC Performance Standards, an Environmental and Social Action Plan (ESAP), a 2X gender check and the impact case.

The worked example is **Sukriti Fibre Products Pvt Ltd**, a fictional maker of moulded bagasse tableware in western Uttar Pradesh, and a fictional Rs 30 crore investment by Arvana Climate Impact Fund. Every number is made up, so the data room can show the problems a real one would. This is an independent learning project. No client or employer data is used.

![Risk heat map](outputs/fig1_heatmap.png)

## Headline results

| Item | Result |
|---|---|
| IFC Exclusion List items hit | 0 |
| Proposed IFC category | B |
| Documents received in full | 29 of 46 (10 partial, 6 not received, 1 not applicable) |
| Findings | 19 (12 High, 7 Medium) |
| Red flags | 6 |
| ESAP | 19 actions, Rs 208.28 lakh |
| Conditions before disbursement | 5 actions, Rs 52.28 lakh |
| EU revenue at risk from PFAS limits | Rs 12.3 crore (21.1% of revenue) |
| 2X Criteria | 1 met (1B); not aligned |
| Plastic replaced a year (estimate) | 552.5 t |
| Impact score | 9 of 15 |

The full list, with what would change each answer, is in [outputs/findings.md](outputs/findings.md).

## What's inside

| Path | What it is |
|---|---|
| `model/Sukriti_ESDD_master.xlsx` | Master workbook: inputs, assumptions, document index, 14 data room sheets, indicators, exclusion screen, findings by Performance Standard, ESAP, 2X check, impact, data issues and 168 checks against Python (all pass) |
| `esdd.py`, `charts.py` | Python engine and charts that give the same numbers |
| `sukriti_esdd.ipynb` | Notebook that runs the due diligence step by step |
| `data/raw/` | The fictional data room: roster, hours, incidents, effluent, water, stack, permits, grievances, chemicals, sales, governance, suppliers |
| `data/` | Scope points, document list, findings register, ESAP and assumptions |
| `drl/ESDD_Document_Request_List.xlsx` | 46 document requests with unique IDs, grouped by scope point, with a progress tracker |
| `report/Sukriti_ESDD_living_report.docx` and `.pdf` | ESDD report drafted point by point, with the documents behind each finding |
| `report/Sukriti_ESDD_Methodology_Report.docx` and `.pdf` | Methodology report |
| `report/Sukriti_ESDD_Deck.pptx` and `.pdf` | 14-slide summary deck |
| `outputs/` | Result tables (CSV), six charts and findings |
| `METHODOLOGY.md` | Every rule and number explained |

## How to run

```
pip install -r requirements.txt
python esdd.py       # writes outputs/*.csv and prints the result
python charts.py     # writes outputs/fig*.png
jupyter notebook sukriti_esdd.ipynb
```

In the workbook, blue cells are inputs. Change a threshold, a severity or a likelihood and every finding, rating and red flag updates. The Checks sheet compares the workbook with the Python engine.

## Standards

- IFC Performance Standards on Environmental and Social Sustainability, effective 1 January 2012 (PS1 to PS8): Scope points, checklist and paragraph references for every finding.
- IFC Policy on Environmental and Social Sustainability, 1 January 2012: Risk category (A, B or C).
- IFC Exclusion List (2007), amended 8 December 2025: Screen before diligence starts. The amendment removed radioactive materials and applies to deals mandated after 31 December 2025.
- IFC Environmental and Social Review Summaries (ESRS), for example Salcomp India (project 48857): Benchmark for report structure and ESAP
- IFC, EBRD and CDC, Addressing Gender-Based Violence and Harassment: Emerging Good Practice for the Private Sector (2020): Framing of the POSH finding
- 2X Criteria Reference Guide, February 2024 (2X Global): Gender lens check: five criteria, Basic 2X ESG, Governance and Accountability.
- IRIS+ Core Metrics, version 5.3c (GIIN): Impact metric IDs.
- Operating Principles for Impact Management, April 2019: Principle 4: assess expected impact on five dimensions.
- Code on Wages 2019 and Occupational Safety, Health and Working Conditions Code 2020, in force 21 November 2025: National law on wages, hours, contract labour and safety.
- Uttar Pradesh minimum wage notification for 1 October 2025 to 31 March 2026: Minimum wage test.
- Sexual Harassment of Women at Workplace (Prevention, Prohibition and Redressal) Act, 2013: Internal Committee test.
- CCPA Guidelines for the Prevention and Regulation of Greenwashing or Misleading Environmental Claims, 15 October 2024: Impact claim test.
- Regulation (EU) 2025/40 on packaging and packaging waste (PPWR), PFAS limits for food contact packaging from 12 August 2026: Market access risk for EU sales.
- ILO Indicators of Forced Labour, 2012: Forced labour signals.

## Note

Independent learning project on a fictional company. Severity, likelihood, costs and some thresholds are my judgements, labelled as assumptions in `data/assumptions.csv` and the workbook. No client, employer or GIST Impact data is used.
