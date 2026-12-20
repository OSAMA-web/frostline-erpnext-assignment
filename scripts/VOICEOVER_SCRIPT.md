# Voice-over script for Frostline_ERPNext_Full_8m30s.mp4

Read this while the video plays. Each section starts at the time shown and fits its clip at a calm pace (about 140 words a minute).
*(Italic lines in brackets)* tell you what is on screen at that moment. Don't read them out.

Before recording, replace the two blanks in the introduction: **[your area]** and **[your branch]**.

---

## 0:00 – 0:30 · Introduction (30 s)
*(The Frostline home page scrolls slowly.)*

Hello, my name is Osama Ghufran. I live in [your area], Delhi, and I am in my final year of [your branch] at Delhi Technological University. I am available full-time, on site, at your Basai Darapur office for the six-month Chief of Staff internship.

In this video I will walk through the ERPNext setup I built for Frostline Ice Cream: the masters, opening stock, one purchase, producing ten tubs of mango ice cream, one sale, and the final stock balance.

---

## 0:30 – 1:40 · The site, the version and the warehouses (70 s)
*(Address bar shows localhost:8080. The About box opens.)*

ERPNext is running on my own laptop at localhost, port 8080. I installed it with the official frappe_docker setup in Docker Desktop.

The version is ERPNext 16.64.0 on Frappe 16.67.

*(The company record opens.)*

The company is Frostline Ice Cream Private Limited, abbreviation FIC. The country is India, the currency is INR, and it uses the standard chart of accounts. The company address is in New Delhi, state Delhi. That matters, because the state decides whether GST is charged as CGST plus SGST, or as IGST.

*(The warehouse tree opens.)*

These are the four warehouses from the demo file, each with the FIC suffix. Raw Material Store holds the ingredients. Packaging Store holds the tubs and lids. Production WIP holds materials while a work order is running. And Finished Goods holds the tubs that are ready to sell.

---

## 1:40 – 2:50 · Items and batch PULP-001 (70 s)
*(The cursor passes over all eleven items.)*

Here are all eleven items, with the item codes exactly as given. Six raw materials: milk powder, sugar, butter, mango pulp, vanilla essence and cocoa. Two packaging items: the four-litre tub and the lid. And three finished ice creams: vanilla, mango and chocolate.

*(Mango pulp opens: Maintain Stock, then the Inventory tab.)*

This is mango pulp. Maintain Stock is on, so ERPNext tracks its quantity. On the Inventory tab, Has Batch No and Has Expiry Date are both on, because pulp is perishable and we need to know which lot we used and when it expires. I enabled the same tracking on the three finished ice creams.

*(Accounting tab, default warehouse.)*

Its default warehouse is Raw Material Store.

*(Batch PULP-001 opens.)*

This is batch PULP-001, expiring on 30 June 2027. Ten kilograms came in with opening stock, five were used in production, so five kilograms are left in this batch.

---

## 2:50 – 4:00 · The bills of materials (70 s)
*(BOM list, then the mango BOM with its Default tag.)*

A BOM is the recipe. There are three, all active, default and submitted. This is the mango BOM, for a quantity of one tub.

*(The six rows; row 1 and row 5 open to show the source warehouse.)*

One tub uses 0.4 kg of milk powder, 0.6 kg of sugar, 0.32 kg of butter and 0.5 kg of mango pulp, all from Raw Material Store, plus one tub and one lid from Packaging Store.

*(Costing tab.)*

At the opening valuation rates the cost is 378 rupees per tub, which matches the assignment.

*(Vanilla BOM.)*

Vanilla uses the same base plus 0.01 litre of vanilla essence, at 358 rupees.

*(Chocolate BOM.)*

Chocolate uses the same base plus 0.08 kg of cocoa, at 370 rupees. Both came from the supplied BOM file. As the assignment asks, only mango is produced and sold.

---

## 4:00 – 4:50 · Opening stock (50 s)
*(Stock Reconciliation MAT-RECO-2026-00001, Submitted.)*

Opening stock was entered with one Stock Reconciliation. It is submitted, the purpose is Opening Stock, and it is dated 1 December 2026, before every other transaction.

*(The eight rows; the mango pulp row opens.)*

It has all eight items from the opening stock file, each with a quantity and valuation rate. The mango pulp row, ten kilograms at 80 rupees, is assigned to batch PULP-001.

*(Difference account and amount.)*

The difference account is Temporary Opening, and the total opening value is 11,750 rupees. I didn't use a purchase invoice here, because this stock wasn't bought today. It is what the factory already had.

---

## 4:50 – 5:45 · Purchase invoice, ₹531 (55 s)
*(Purchase invoice from PackRight Polymers.)*

This is the purchase invoice from PackRight Polymers, dated 19 December 2026. Update Stock is ticked, so this invoice also brings the goods into Packaging Store, and no separate purchase receipt is needed.

*(The two item rows.)*

We bought 30 tubs at 12 rupees and 30 lids at 3 rupees, a taxable value of 450 rupees.

*(Taxes table and grand total.)*

The supplier and our company are both in Delhi, so this is intra-state: CGST and SGST at 9 percent each, 40 rupees 50 paise each, booked to the input tax accounts. The total is 531 rupees. The GSTINs are dummy values, and nothing is sent to the GST portal.

---

## 5:45 – 6:55 · Work order and manufacturing (70 s)
*(Work order MFG-WO-2026-00001, Completed.)*

This work order makes 10 tubs of mango ice cream using the default mango BOM. Work in progress goes to Production WIP, and the target is Finished Goods. It is Completed, ten out of ten.

*(Required items.)*

ERPNext multiplied the recipe by ten: 4 kg milk powder, 6 kg sugar, 3.2 kg butter, 5 kg pulp, and 10 tubs and 10 lids.

*(Connections, then the first stock entry.)*

It was completed with two stock entries. The first is a Material Transfer for Manufacture, moving everything from the stores into WIP. The pulp came from batch PULP-001.

*(Second stock entry, finished goods row.)*

The second is the Manufacture entry. It consumes those materials and puts 10 tubs into Finished Goods under the new batch MNG-001, valued at 378 rupees each.

*(Home page, closing stock tiles.)*

After production, pulp is down to 5 kg and tubs are at 40: twenty opening, plus thirty bought, minus ten used.

---

## 6:55 – 7:45 · Sales invoice, ₹3,540 (50 s)
*(Sales invoice to City Scoop Distributors, price list Distributor.)*

This is the sales invoice to City Scoop Distributors. It uses the Distributor price list, so the 750-rupee rate for mango came in automatically. Update Stock is ticked, so the tubs leave Finished Goods with this invoice.

*(The item row opens, batch MNG-001.)*

We sold 4 tubs at 750 rupees each, from batch MNG-001.

*(Taxes and grand total.)*

The taxable value is 3,000 rupees. Output CGST and SGST at 9 percent are 270 rupees each, booked to the output tax accounts. The total is 3,540 rupees.

---

## 7:45 – 8:30 · Final stock balance (45 s)
*(Stock Balance report, cursor on each row.)*

Finally, the Stock Balance report for Frostline.

Sugar: 4 kg, which is ten minus the six used.
Mango pulp: 5 kg.
Four-litre tubs: 40.
Mango ice cream: 6 tubs, ten made minus four sold.

All four match the assignment, so there is no discrepancy to explain. Every figure comes from submitted documents, with no manual adjustments.

Thank you for watching. I'd be happy to walk through any part of this in person.
