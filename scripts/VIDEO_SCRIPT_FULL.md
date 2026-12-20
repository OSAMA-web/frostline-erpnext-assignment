# Full 10-minute video script (word for word)

[ACTION] = what to do on screen. The normal text is what you say.
Fill in the two [blanks] before recording.

---

## 0:00 – 0:30 · Introduction
[ACTION: ERPNext Home page on screen, or your face on camera.]

Hello, my name is Osama Ghufran. I live in [your area], Delhi. I am in my final year of [your branch] at Delhi Technological University, and I am based in Delhi. I am available to work full-time, on site, at your Basai Darapur office for the six-month Chief of Staff internship.

In this video I will show the ERPNext setup I did for Frostline Ice Cream: the master data, opening stock, one purchase, the production of mango ice cream, one sale, and the final stock balance.

---

## 0:30 – 2:00 · The site, the version and the warehouses
[ACTION: Show the address bar with localhost:8080. Click the user menu at the top right, then About.]

ERPNext is running on my own laptop at localhost, port 8080. I installed it with the official frappe_docker setup in Docker Desktop on my Mac.

[ACTION: Point at the version numbers.]

The version is ERPNext 16.64.0 on Frappe 16.67.

One note on installation: the first start ran out of disk space while Docker was unpacking the image. So I set a disk limit for Docker, downloaded the image once with docker pull, and then ran the same docker compose command from the official guide, and the site was created successfully.

[ACTION: Close About. Search "Company" and open Frostline Ice Cream Private Limited.]

The company is Frostline Ice Cream Private Limited, abbreviation FIC. The country is India, the currency is INR, and I used the Standard chart of accounts. I added a company address in New Delhi with state Delhi. The state matters because it decides whether GST is charged as CGST plus SGST or as IGST.

[ACTION: Search "Warehouse" and open the list.]

These are the four warehouses from the demo file. ERPNext adds the company abbreviation, FIC, to each name.

[ACTION: Point at each one as you say it.]

Raw Material Store is for ingredients like milk powder, sugar, butter and mango pulp.
Packaging Store is for the four-litre tubs and the lids.
Production WIP means work in progress. Materials sit here while a work order is running.
Finished Goods is for the ice cream tubs that are ready to sell.

All four are normal warehouses under the group All Warehouses - FIC. The flow is simple: materials move from the stores into WIP, and finished tubs move from WIP into Finished Goods.

---

## 2:00 – 3:30 · The items and batch PULP-001
[ACTION: Search "Item" and open the list. Slowly scroll down the eleven items.]

Here are all eleven items from the demo file. I kept the item codes exactly as given.

There are six raw materials in the Raw Material group: skimmed milk powder, sugar, white butter, mango pulp, vanilla essence and cocoa powder. They are measured in kilograms, except vanilla essence, which is in litres.

Then two packaging items in the Packaging group: the four-litre tub and the lid.

And three finished products in the Finished Goods group: vanilla, mango and chocolate ice cream, four litres each. Packaging and finished goods are counted in Nos, which only allows whole numbers.

[ACTION: Open RM-MNG-PULP. Point at Maintain Stock, Has Batch No, Has Expiry Date, then the default warehouse.]

This is mango pulp. Maintain Stock is on, so ERPNext tracks its quantity. Has Batch No and Has Expiry Date are also on, because pulp is perishable and we need to know which lot we used and when it expires. Its default warehouse is Raw Material Store.

I turned on the same batch and expiry tracking for the three finished ice creams. The assignment mentions five items for batch tracking but names only four, so I applied it to those four.

One thing I learned: in ERPNext 16 you first have to switch on "Activate Serial and Batch No for Item" in Stock Settings. Only then can an item use batches.

[ACTION: Search "Batch" and open PULP-001.]

This is batch PULP-001 for mango pulp, expiring on 30 June 2027. Ten kilograms came in with the opening stock. Five kilograms were used in production, so five kilograms are left in this batch.

---

## 3:30 – 5:00 · The bill of materials
[ACTION: Search "BOM" and open BOM-FG-MNG-4L-001. Point at the "Default" tag and at Quantity 1.]

A BOM, or bill of materials, is the recipe. It tells ERPNext what goes into one finished product and which warehouse each ingredient comes from.

This is the mango BOM. The quantity is one, so the recipe is for one tub.

[ACTION: Scroll to the Items table and point at each row.]

For one tub of mango ice cream we use:
0.4 kg of skimmed milk powder,
0.6 kg of sugar,
0.32 kg of white butter,
and 0.5 kg of mango pulp, all from Raw Material Store.
Plus one four-litre tub and one lid from Packaging Store.

The BOM is Active, Default and Submitted. A work order only picks up a submitted default BOM, so a draft would not work.

[ACTION: Click the Costing tab and point at the total cost.]

Using the valuation rates from the opening stock, the cost is 120 for milk powder, 27 for sugar, 176 for butter, 40 for pulp, 12 for the tub and 3 for the lid. That is 378 rupees per tub, which matches the figure in the assignment.

[ACTION: Go back to the BOM list.]

In the BOM list you can see all three recipes, each Active, Default and Submitted.

[ACTION: Open BOM-FG-VAN-4L-001 for a few seconds.]

Vanilla uses the same base, 0.4 kg milk powder, 0.6 kg sugar and 0.32 kg butter, plus 0.01 litre of vanilla essence, a tub and a lid. Its cost is 358 rupees.

[ACTION: Open BOM-FG-CHO-4L-001 for a few seconds.]

Chocolate has the same base plus 0.08 kg of cocoa powder, a tub and a lid, at 370 rupees. As the assignment says, I only manufacture and sell mango.

---

## 5:00 – 6:00 · The opening Stock Reconciliation
[ACTION: Search "Stock Reconciliation" and open MAT-RECO-2026-00001. Point at Submitted, Purpose, Posting Date and Difference Account.]

Opening stock was entered with one Stock Reconciliation. Its status is Submitted, the purpose is Opening Stock, and it is posted on 1 December 2026, before all the other transactions.

[ACTION: Scroll through the eight rows.]

It has all eight rows from the opening stock file, each with its quantity and valuation rate:
milk powder 10 kg at 300 rupees,
sugar 10 kg at 45,
butter 8 kg at 550,
mango pulp 10 kg at 80, on batch PULP-001,
vanilla essence 1 litre at 2,000,
cocoa 2 kg at 400,
and 20 tubs and 20 lids at 12 and 3 rupees.

The difference account is Temporary Opening - FIC, which ERPNext suggests for opening balances. The total opening value is 11,750 rupees.

I didn't use a purchase invoice for opening stock, because this stock was not bought from a supplier today. It is simply what the factory already had on the first day.

---

## 6:00 – 7:00 · The purchase invoice for ₹531
[ACTION: Search "Purchase Invoice" and open ACC-PINV-2026-00001. Point at Submitted, the supplier, the date and Update Stock.]

This is the purchase invoice from PackRight Polymers, our supplier in Delhi. It is submitted and dated 19 December 2026. I used this same date for all three transactions.

Update Stock is ticked. That means this invoice also brings the goods into the warehouse, so I don't need a separate purchase receipt.

[ACTION: Point at the two item rows and the warehouse.]

We bought 30 tubs at 12 rupees and 30 lids at 3 rupees into Packaging Store. That is a taxable value of 450 rupees.

[ACTION: Scroll to the taxes table, then the totals.]

The supplier and our company are both in Delhi, so this is an intra-state purchase. That means CGST and SGST, not IGST. Each is 9 percent on the net total: CGST 40 rupees 50 paise and SGST 40 rupees 50 paise. For purchases I used the Input tax accounts, because input GST is a credit we can claim back. The invoice total is 531 rupees.

The GSTIN numbers are dummy values from the assignment, stored in the Tax ID field. Nothing is sent to the GST portal.

---

## 7:00 – 8:30 · The work order and manufacturing
[ACTION: Search "Work Order" and open MFG-WO-2026-00001. Point at the status, the item, the quantities, the BOM and the two warehouses.]

This is the work order to make 10 tubs of mango ice cream, item FG-MNG-4L, using the default mango BOM. The work-in-progress warehouse is Production WIP, and the target warehouse is Finished Goods. The status is Completed, and the manufactured quantity is 10 out of 10.

[ACTION: Scroll to the Required Items table.]

ERPNext multiplied the recipe by ten: 4 kg of milk powder, 6 kg of sugar, 3.2 kg of butter and 5 kg of pulp from Raw Material Store, and 10 tubs and 10 lids from Packaging Store. Every line shows the full quantity as consumed.

A submitted work order alone does not move any stock. I completed it with two stock entries.

[ACTION: Open the Connections section and click the first stock entry, MAT-STE-2026-00001.]

The first is a Material Transfer for Manufacture. It moved all the ingredients and packaging from the two stores into Production WIP. The mango pulp was taken from batch PULP-001.

[ACTION: Go back and open the second stock entry, MAT-STE-2026-00002.]

The second is the Manufacture entry. It used up those materials in WIP and put 10 tubs of mango ice cream into Finished Goods, under the new batch MNG-001, which expires on 30 June 2027. Each tub is valued at 378 rupees, the same as the BOM cost.

[ACTION: Open Stock Balance. In the Items filter, pick RM-MNG-PULP and PM-TUB-4L.]

After production, mango pulp is 10 minus 5, so 5 kg remain. Tubs are 20 at opening plus 30 bought, minus 10 used, so 40 remain.

---

## 8:30 – 9:20 · The sales invoice for ₹3,540
[ACTION: Search "Sales Invoice" and open ACC-SINV-2026-00001. Point at Submitted, the customer, the price list and Update Stock.]

This is the sales invoice to City Scoop Distributors, our customer in Delhi. It is submitted, and it uses the Distributor price list, so the rate of 750 rupees for mango came in automatically.

Update Stock is ticked, so the four tubs leave the Finished Goods warehouse with this invoice. No separate delivery note is needed.

[ACTION: Point at the item row: quantity, rate, batch.]

We sold 4 tubs of mango ice cream at 750 rupees each, from batch MNG-001.

[ACTION: Scroll to the taxes and the total.]

The taxable value is 3,000 rupees. Output CGST at 9 percent is 270 rupees, and output SGST at 9 percent is 270 rupees. For sales I used the Output tax accounts, because output GST is tax we owe to the government. The invoice total is 3,540 rupees.

---

## 9:20 – 10:00 · Final stock balance
[ACTION: Open Stock Balance, company Frostline, from 01-12-2026 to 19-12-2026. Clear the Items filter. Point at each of the four rows.]

Finally, here is the Stock Balance report for Frostline Ice Cream.

Sugar in Raw Material Store: 4 kg. That is 10 minus the 6 used.
Mango pulp in Raw Material Store: 5 kg.
Four-litre tubs in Packaging Store: 40.
Mango ice cream in Finished Goods: 6 tubs. That is 10 made minus 4 sold.

All four match the assignment. The other items moved only by the recipe and the purchase: milk powder is 6 kg, butter is 4.8 kg, lids are 40, and Production WIP is back to zero.

Everything matches, so there is no discrepancy to explain.

Thank you for watching. I'd be happy to walk through any part of this at the Basai Darapur office.

[STOP RECORDING]
