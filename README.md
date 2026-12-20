# Frostline Ice Cream: ERPNext assignment

Pure Dairy Foods, Chief of Staff internship assignment (DTU).
A small ice cream company, **Frostline Ice Cream Private Limited (FIC)**, set up end to end in ERPNext 16 on a local Docker install.

## What was built

| Step | Document | Result |
|---|---|---|
| Company | Frostline Ice Cream Private Limited, abbreviation FIC, India, INR | Address in New Delhi (Delhi) |
| Masters | 4 warehouses, 11 items, supplier, customer, Distributor price list | From the supplied CSVs in `data/` |
| Recipes | 3 BOMs: mango ₹378, vanilla ₹358, chocolate ₹370 per 4-litre tub | Active, default, submitted |
| Opening stock | Stock Reconciliation MAT-RECO-2026-00001, 01-12-2026 | 8 rows, ₹11,750, batch PULP-001 for mango pulp |
| Purchase | Purchase Invoice ACC-PINV-2026-00001 from PackRight Polymers | 30 tubs + 30 lids, CGST/SGST 9% each, **₹531** |
| Production | Work Order MFG-WO-2026-00001 + 2 Stock Entries | 10 mango tubs, batch MNG-001 |
| Sale | Sales Invoice ACC-SINV-2026-00001 to City Scoop Distributors | 4 tubs × ₹750, CGST/SGST 9% each, **₹3,540** |

### Closing stock (all match the assignment)

| Item | Warehouse | Expected | ERPNext |
|---|---|---|---|
| Sugar | Raw Material Store | 4 kg | 4 kg |
| Mango pulp | Raw Material Store | 5 kg | 5 kg |
| 4-litre tub | Packaging Store | 40 | 40 |
| Mango ice cream 4 L | Finished Goods | 6 | 6 |

Every figure comes from submitted ERPNext documents. There are no direct database edits and no manual stock adjustments. E-invoicing and e-way bills are off, and GSTINs are the dummy values from the brief.

## Repository layout

- `data/`: the demo dataset (warehouses, items, BOMs, parties, prices, opening stock).
- `erpnext-setup/`: scripts that create the records through ERPNext's document API, run inside the frappe_docker backend with `run.sh`.
  - `s1_masters.py`: company settings, warehouses, items, parties, price list.
  - `s2_opening_bom.py`: opening Stock Reconciliation and the mango BOM.
  - `s3_transactions.py`: purchase invoice, work order and stock entries, sales invoice.
  - `s8_boms.py`: vanilla and chocolate BOMs from `data/bom.csv`.
  - `s10_valrate.py`: item valuation rates from `data/items.csv`.
  - `s13_ui.py`: the "Frostline" workspace dashboard (live KPIs, document flow, recipes).
  - `s5_full_audit.py`, `s9_diff.py`: read-only checks (81 checks pass; every CSV row matches).
- `dashboard/`: HTML, CSS, JS and logo for the custom workspace block.
- `scripts/`: video narration scripts.
- `video-tools/`: how the walkthrough video was produced on macOS with no extra software.
  - Headless Chrome over the DevTools protocol (`cdp.mjs`, `lib.mjs`, `clips.mjs`) records screen frames with a visible cursor.
  - Swift and AVFoundation tools compose the frames into 1080p video (`compose.swift`), clean the voice-over (`clean.swift`: low-cut, gentle spectral noise reduction, EQ, compression, levelling) and assemble the final cut (`assemble.swift`).

## Environment

- macOS (Apple silicon), Docker Desktop, [frappe_docker](https://github.com/frappe/frappe_docker) `pwd.yml`
- ERPNext 16.64.0, Frappe 16.67.1, site at `http://localhost:8080`

## Running the setup scripts

```bash
FRAPPE_DOCKER=~/Projects/frappe_docker erpnext-setup/run.sh erpnext-setup/s1_masters.py
```

Run the scripts in this order: s1, s2, s3, s8, s10, s13. Then run s5 and s9 to check the result.

`run.sh` copies a script into the backend container and runs it with `bench --site frontend execute`.

The video itself is not stored here, because GitHub limits files to 100 MB.

Author: Osama Ghufran
