# Frostline ERPNext — 10-minute video script

Read the lines in quotes in your own words, so it sounds natural rather than read aloud.
**Shots** are what to open, **Point at** is where to move the mouse, and **Say** is the narration.
Fill in the parts in [brackets] yourself.

---

## Before you press record (5 minutes)

1. Docker Desktop is running, and `http://localhost:8080` opens and shows you as signed in.
2. Use a normal browser window (Chrome, Safari or Brave), full screen, with zoom at **110–125%** so the numbers can be read.
3. Close other tabs. Turn on **Do Not Disturb** so no notifications pop up.
4. Open these tabs in this order, so you only need to switch tabs while recording. The `/app/...` links redirect to ERPNext 16's `/desk/...` pages, which is normal:

| # | Tab | Address, or search term in ERPNext's top search bar |
|---|---|---|
| 1 | About | User menu (top right) → **About** |
| 2 | Warehouse list | `http://localhost:8080/app/warehouse` |
| 3 | Item list | `http://localhost:8080/app/item` |
| 4 | Batch PULP-001 | `http://localhost:8080/app/batch/PULP-001` |
| 5 | Mango BOM | `http://localhost:8080/app/bom/BOM-FG-MNG-4L-001` |
| 6 | Stock Reconciliation | `http://localhost:8080/app/stock-reconciliation/MAT-RECO-2026-00001` |
| 7 | Purchase Invoice | `http://localhost:8080/app/purchase-invoice/ACC-PINV-2026-00001` |
| 8 | Work Order | `http://localhost:8080/app/work-order/MFG-WO-2026-00001` |
| 9 | Sales Invoice | `http://localhost:8080/app/sales-invoice/ACC-SINV-2026-00001` |
| 10 | Stock Balance | Search **Stock Balance**, Company = Frostline, From 01-12-2026, To 19-12-2026 |

5. Make sure your password and email never appear on screen. The user menu shows only your name, which is fine.
6. Record with QuickTime (File → New Screen Recording → Options → choose your microphone) or OBS. Do one test of 20 seconds and check the sound.

---

## 0:00 – 0:30 · Introduction

**Shots:** ERPNext Home page, or your camera if you want to show your face.

**Say:**
> "Hello, my name is Osama Ghufran. I live in [your city / area], Delhi. I am in my final year of [your branch] at Delhi Technological University, and I am based in Delhi. I am available to work full-time, on site, at your Basai Darapur office for the six-month internship. In this video I will show the ERPNext setup for Frostline Ice Cream, following the shot list in the assignment."

---

## 0:30 – 2:00 · The site, the version and the four warehouses

**Shots:** tab 1 (About), then tab 2 (Warehouse list).

**Point at:** the address bar (`localhost:8080`), the version numbers in About, then each of the four warehouses.

**Say:**
> "ERPNext is running on my own laptop at localhost port 8080. I installed it with the official frappe_docker setup in Docker Desktop on my Mac. The version is ERPNext 16.64.0 on Frappe 16."

> "One small note on installation: the first `docker compose up` filled Docker's disk while unpacking the image. So I set a disk limit, pulled the ERPNext image once with `docker pull`, and then ran the same `docker compose -f pwd.yml up -d` command, and it worked."

> "The company is Frostline Ice Cream Private Limited, abbreviation FIC, country India, currency INR, with the Standard chart of accounts. I added a New Delhi address with state Delhi, because the state decides whether the tax is CGST plus SGST or IGST."

*(Open the Warehouse list.)*

> "These are the four warehouses from the demo files. ERPNext adds the company abbreviation to each name:
> **Raw Material Store - FIC** holds the ingredients: milk powder, sugar, butter, pulp, essence and cocoa.
> **Packaging Store - FIC** holds the tubs and lids.
> **Production WIP - FIC** is work in progress. Materials sit here while a work order is open.
> **Finished Goods - FIC** holds the finished tubs that are ready to sell.
> All four are normal warehouses under the group All Warehouses - FIC. Stock moves from the stores into WIP, and then into Finished Goods."

---

## 2:00 – 3:30 · The items and batch PULP-001

**Shots:** tab 3 (Item list), then open **RM-MNG-PULP**, then tab 4 (Batch PULP-001).

**Point at:** the item codes, the item groups, the stock unit, the **Has Batch No** and **Has Expiry Date** ticks, and then the batch's expiry date and quantity.

**Say:**
> "Here are all eleven items from the demo file, with the codes unchanged. Six raw materials in the Raw Material group, two packaging items in Packaging, and three ice cream tubs in Finished Goods. Raw materials are in kilograms, except vanilla essence in litres. Tubs, lids and finished tubs are counted in Nos, which only allows whole numbers."

*(Open RM-MNG-PULP.)*

> "Mango pulp has Maintain Stock, Has Batch No and Has Expiry Date ticked, and its default warehouse is Raw Material Store. The same batch and expiry ticks are on the three finished tubs. The assignment says five items but names only four, so I applied it to those four."

> "In ERPNext 16, batch tracking only works after you switch on 'Activate Serial / Batch No for Item' in Stock Settings. I had to do that first."

*(Open the batch.)*

> "This is batch PULP-001 for mango pulp, expiry 30 June 2027. Ten kilograms came in with the opening stock. Five were used in production, so five kilograms are left."

---

## 3:30 – 5:00 · The mango BOM, then the vanilla and chocolate BOMs

**Shots:** tab 5 (Mango BOM). The **Production Item** tab shows quantity 1 and the Items table. Then click the **Costing** tab for ₹378. The "Default" tag sits next to the title.

**Point at:** Quantity = 1, Is Active, Is Default, Submitted, each component with its quantity and source warehouse, and the total cost ₹378.

**Say:**
> "A BOM, or bill of materials, is the recipe. It says what goes into one finished item and where each component comes from. This BOM is for one tub of mango ice cream."

> "For one tub we use 0.4 kg skimmed milk powder, 0.6 kg sugar, 0.32 kg white butter and 0.5 kg mango pulp, all from Raw Material Store, plus one 4 litre tub and one lid from Packaging Store."

> "It is Active, Default and Submitted. A work order only uses a submitted default BOM. Using the valuation rates from the opening stock, the material cost is 120 + 27 + 176 + 40 + 12 + 3, which is ₹378 per tub, matching the assignment."

**Vanilla and chocolate BOMs:** open the **BOM list**, then open BOM-FG-VAN-4L-001 and BOM-FG-CHO-4L-001 for a few seconds each:
  > "Vanilla is the same base plus 0.01 litre of vanilla essence, costing ₹358. Chocolate is the same base plus 0.08 kg of cocoa, costing ₹370. All three are Active, Default and Submitted. I only manufacture and sell mango."

---

## 5:00 – 6:00 · The opening Stock Reconciliation

**Shots:** tab 6 (MAT-RECO-2026-00001).

**Point at:** the status **Submitted**, Purpose = Opening Stock, posting date 01-12-2026, Difference Account = Temporary Opening - FIC, and the eight rows. Point at batch PULP-001 on the pulp row.

**Say:**
> "Opening stock was entered with one Stock Reconciliation, purpose Opening Stock, posted on 1 December 2026, before the other transactions."

> "It has all eight rows from the opening stock file, each with its quantity and valuation rate. For example: milk powder 10 kg at ₹300, sugar 10 kg at ₹45, butter 8 kg at ₹550, mango pulp 10 kg at ₹80 on batch PULP-001, vanilla essence 1 litre at ₹2,000, cocoa 2 kg at ₹400, and 20 tubs and 20 lids at ₹12 and ₹3."

> "The difference account is Temporary Opening - FIC, which ERPNext suggests for opening balances. The total opening value is ₹11,750. Opening stock is not entered through a purchase invoice, because it isn't a real purchase from a supplier."

---

## 6:00 – 7:00 · The purchase invoice for ₹531

**Shots:** tab 7 (ACC-PINV-2026-00001). Scroll from the top to the items, then the taxes, then the totals.

**Point at:** **Submitted**, the supplier PackRight Polymers, posting date 19-12-2026, **Update Stock** ticked, the warehouse Packaging Store, the two item rows, the two tax rows, and Grand Total ₹531.

**Say:**
> "This purchase invoice is from PackRight Polymers, a Delhi supplier. The posting date is 19 December 2026, and I used the same date for all three transactions."

> "Update Stock is ticked, so this one invoice also receives the goods into stock without a separate purchase receipt. The warehouse is Packaging Store. We bought 30 tubs at ₹12 and 30 lids at ₹3, so the taxable value is ₹450."

> "Both the supplier and our company are in Delhi, so this is an intra-state purchase with CGST and SGST, not IGST. Both are 9% on net total, posted to the Input Tax accounts, which are used for purchases: CGST ₹40.50 and SGST ₹40.50. The total is ₹531."

> "The GSTINs are dummy values stored in the Tax ID field, because this ERPNext install doesn't include the India Compliance GST app. Nothing is sent to the GST portal."

---

## 7:00 – 8:30 · The work order for 10 mango tubs, and the stock afterwards

**Shots:** tab 8 (MFG-WO-2026-00001). Then the **Connections** section (or the dashboard links) to open the two stock entries. Then search **Stock Balance**, or reuse tab 10, and filter it to RM-MNG-PULP and PM-TUB-4L.

**Point at:** status **Completed**, Qty to Manufacture 10, Manufactured Qty 10, BOM-FG-MNG-4L-001, WIP warehouse Production WIP, target warehouse Finished Goods, and the Required Items table with its source warehouses.

**Say:**
> "This is the work order for 10 tubs of FG-MNG-4L, using the default mango BOM. The work-in-progress warehouse is Production WIP and the target warehouse is Finished Goods."

> "The required items table multiplies the BOM by ten: 4 kg milk powder, 6 kg sugar, 3.2 kg butter and 5 kg pulp from Raw Material Store, and 10 tubs and 10 lids from Packaging Store."

> "A submitted work order alone doesn't move any stock. I finished it in two stock entries."

*(Open MAT-STE-2026-00001.)*

> "First, a Material Transfer for Manufacture moved the materials from the two stores into Production WIP. The pulp came from batch PULP-001."

*(Open MAT-STE-2026-00002.)*

> "Then the Manufacture entry used up those materials in WIP and put 10 tubs of mango ice cream into Finished Goods, under batch MNG-001 with expiry 30 June 2027. Each tub is valued at ₹378, the same as the BOM. The work order now shows Completed, 10 of 10."

*(Stock Balance for pulp and tubs.)*

> "After production, mango pulp is 10 minus 5, which leaves 5 kg. Tubs are 20 opening plus 30 bought, minus 10 used, which leaves 40."

---

## 8:30 – 9:20 · The sales invoice for ₹3,540

**Shots:** tab 9 (ACC-SINV-2026-00001).

**Point at:** **Submitted**, the customer City Scoop Distributors, Price List Distributor, **Update Stock** ticked, the warehouse Finished Goods, the item row with qty 4, rate 750 and batch MNG-001, the tax rows, and Grand Total ₹3,540.

**Say:**
> "This sales invoice is to City Scoop Distributors, a Delhi customer, using the Distributor price list. The rate of ₹750 for mango came automatically from that price list."

> "Update Stock is ticked, so the four tubs leave Finished Goods with this invoice, from batch MNG-001."

> "Four tubs at ₹750 is a taxable value of ₹3,000. Output CGST at 9% is ₹270 and output SGST at 9% is ₹270. For sales we use the Output Tax accounts. The total is ₹3,540."

---

## 9:20 – 10:00 · Stock Balance and wrap-up

**Shots:** tab 10 (Stock Balance, Company = Frostline). Widen the window so you can see the Item, Warehouse and Balance Qty columns.

**Point at:** the four rows, one at a time.

**Say:**
> "Finally, the Stock Balance report filtered to Frostline Ice Cream:
> **Sugar** in Raw Material Store: 4 kg. That's 10 minus 6.
> **Mango pulp** in Raw Material Store: 5 kg.
> **4 litre tubs** in Packaging Store: 40.
> **Mango ice cream** in Finished Goods: 6 tubs. That's 10 made minus 4 sold.
> All four match the assignment. The others also moved only by the recipe and the purchase: milk powder 6 kg, butter 4.8 kg, lids 40. Production WIP is back to zero."

**One sentence on anything that doesn't match:**
> "Everything matches, so there is no discrepancy to explain."

> "Thank you for watching. I'd be happy to show any part of this at the Basai Darapur office."

---

## Timing tips
- The narration above comes to about 1,300 words, which is about 10 minutes at a calm pace. If you're running long, shorten the warehouse explanation and the installation note.
- Pause recording between sections if you need to, then cut the pauses out. The assignment says editing is welcome.
- Speak slowly when you say the numbers: 531, 3,540, 4, 5, 40, 6.

---

## Interview practice (they may ask you to change a quantity in the mango work order)

A submitted, completed work order can't be edited. That protects stock and accounting history. If they ask you to change a quantity, show the correct way:

1. **To make a different number of tubs:** open Work Order → **+ Add Work Order** → FG-MNG-4L, BOM-FG-MNG-4L-001, enter the new quantity. The Required Items table recalculates from the BOM straight away. That's the point to explain: Required qty = BOM qty × Work Order qty. You don't need to submit it.
2. **To change the recipe:** open the BOM and click **Cancel**, then **Amend**. Or better, **Duplicate** the BOM, change the quantity, submit it and mark it Default. New work orders then use the new recipe, and the old completed work order keeps its history.
3. **To change a draft work order:** edit the Qty field before submitting.

Also be ready to explain:
- **Why stock moved:** use **Stock Ledger** filtered by item to see each document that changed it: the reconciliation, the purchase invoice, the two stock entries and the sales invoice.
- **Why CGST + SGST and not IGST:** the supplier, the customer and the company are all in Delhi, so the supply is intra-state.
- **Input vs output tax:** input tax on purchases is credit you can claim. Output tax on sales is tax you owe. What you pay the government is output minus input.
- **What Update Stock does:** it lets one invoice move stock without a separate Purchase Receipt or Delivery Note.
- **What a batch is for:** for perishable dairy products, a batch tells you which production run a tub came from and when it expires, which you need for recalls and FIFO selling.
