import frappe
from erpnext.stock.doctype.batch.batch import get_batch_qty

C = "Frostline Ice Cream Private Limited"
R = []
def chk(sec, desc, ok, got=""):
    R.append(f"{'PASS' if ok else 'FAIL'} | {sec:4} | {desc}" + (f"  [{got}]" if got != "" else ""))

g = frappe.db.get_value
# --- 3 Install
chk("3", "ERPNext version 15 or 16", frappe.get_attr("erpnext.__version__").split(".")[0] in ("15", "16"), frappe.get_attr("erpnext.__version__"))
# --- 4 Company
co = frappe.get_doc("Company", C)
chk("4", "Company name exact", co.name == C, co.name)
chk("4", "Abbreviation FIC", co.abbr == "FIC", co.abbr)
chk("4", "Country India", co.country == "India", co.country)
chk("4", "Currency INR", co.default_currency == "INR", co.default_currency)
chk("4", "Chart of accounts Standard", co.chart_of_accounts == "Standard", co.chart_of_accounts)
chk("4", "Timezone Asia/Kolkata", frappe.db.get_single_value("System Settings", "time_zone") == "Asia/Kolkata")
chk("4", "Setup wizard complete", frappe.db.get_single_value("System Settings", "setup_complete") == 1)
caddr = frappe.get_all("Dynamic Link", filters={"link_doctype": "Company", "link_name": C, "parenttype": "Address"}, pluck="parent")
cst = [g("Address", a, ["city", "state"]) for a in caddr]
chk("4", "Company address New Delhi, state Delhi", any(s == ("New Delhi", "Delhi") for s in cst), cst)
chk("4", "Dummy GSTIN stored (Tax ID)", co.tax_id == "07AABCF1234A1ZG", co.tax_id)
# --- 5.1 Warehouses
for w in ["Raw Material Store", "Packaging Store", "Production WIP", "Finished Goods"]:
    d = g("Warehouse", f"{w} - FIC", ["is_group", "parent_warehouse", "company"], as_dict=True)
    chk("5.1", f"Warehouse {w} - FIC normal, under All Warehouses - FIC", bool(d) and d.is_group == 0 and d.parent_warehouse == "All Warehouses - FIC" and d.company == C)
# --- 5.2 Items
for gname in ["Raw Material", "Packaging", "Finished Goods"]:
    chk("5.2", f"Item group {gname}", bool(frappe.db.exists("Item Group", gname)))
spec = [("RM-SMP","Skimmed milk powder","Raw Material","Kg","Raw Material Store - FIC",0),
 ("RM-SUGAR","Sugar","Raw Material","Kg","Raw Material Store - FIC",0),
 ("RM-BUTTER","White butter","Raw Material","Kg","Raw Material Store - FIC",0),
 ("RM-MNG-PULP","Mango pulp","Raw Material","Kg","Raw Material Store - FIC",1),
 ("RM-VAN-ESS","Vanilla essence","Raw Material","Litre","Raw Material Store - FIC",0),
 ("RM-COCOA","Cocoa powder","Raw Material","Kg","Raw Material Store - FIC",0),
 ("PM-TUB-4L","4 litre tub","Packaging","Nos","Packaging Store - FIC",0),
 ("PM-LID","Lid","Packaging","Nos","Packaging Store - FIC",0),
 ("FG-VAN-4L","Vanilla ice cream 4 litre","Finished Goods","Nos","Finished Goods - FIC",1),
 ("FG-MNG-4L","Mango ice cream 4 litre","Finished Goods","Nos","Finished Goods - FIC",1),
 ("FG-CHO-4L","Chocolate ice cream 4 litre","Finished Goods","Nos","Finished Goods - FIC",1)]
chk("5.2", "Exactly 11 items exist", frappe.db.count("Item") == 11, frappe.db.count("Item"))
for code, name, grp, uom, wh, b in spec:
    it = frappe.get_doc("Item", code)
    dw = [d.default_warehouse for d in it.item_defaults if d.company == C]
    ok = (it.item_name == name and it.item_group == grp and it.stock_uom == uom and it.is_stock_item == 1
          and it.has_batch_no == b and it.has_expiry_date == b and dw == [wh]
          and (grp != "Finished Goods" or it.include_item_in_manufacturing == 1))
    chk("5.2", f"Item {code}: name/group/UOM/maintain stock/default wh/batch+expiry={b}", ok,
        f"{it.item_name}|{it.item_group}|{it.stock_uom}|stock={it.is_stock_item}|{dw}|batch={it.has_batch_no}|exp={it.has_expiry_date}|mfg={it.include_item_in_manufacturing}")
# --- 5.3 BOMs
for fg in ["FG-MNG-4L", "FG-VAN-4L", "FG-CHO-4L"]:
    bom = frappe.db.get_value("BOM", {"item": fg, "docstatus": 1, "is_active": 1, "is_default": 1})
    chk("5.3", f"Submitted active default BOM for {fg}", bool(bom), bom or "missing (needs bom.csv)" if fg != "FG-MNG-4L" else bom)
bom = frappe.get_doc("BOM", frappe.db.get_value("BOM", {"item": "FG-MNG-4L", "docstatus": 1, "is_default": 1}))
want = {"RM-SMP": (0.4, "Raw Material Store - FIC"), "RM-SUGAR": (0.6, "Raw Material Store - FIC"),
        "RM-BUTTER": (0.32, "Raw Material Store - FIC"), "RM-MNG-PULP": (0.5, "Raw Material Store - FIC"),
        "PM-TUB-4L": (1, "Packaging Store - FIC"), "PM-LID": (1, "Packaging Store - FIC")}
got = {i.item_code: (i.qty, i.source_warehouse) for i in bom.items}
chk("5.3", "Mango BOM qty = 1 tub", bom.quantity == 1, bom.quantity)
chk("5.3", "Mango BOM components, qtys and source warehouses exact", got == want, got)
chk("5.3", "Mango BOM cost about Rs 378", abs(bom.total_cost - 378) < 1, bom.total_cost)
# --- 5.4 Parties, prices
for dt, nm, gst in [("Supplier", "PackRight Polymers", "07AABCP5678B1ZG"), ("Customer", "City Scoop Distributors", "07AABCS4321C1ZX")]:
    chk("5.4", f"{dt} {nm} exists, GSTIN {gst}", g(dt, nm, "tax_id") == gst, g(dt, nm, "tax_id"))
    ad = frappe.get_all("Dynamic Link", filters={"link_doctype": dt, "link_name": nm, "parenttype": "Address"}, pluck="parent")
    chk("5.4", f"{dt} address New Delhi, state Delhi", any(g("Address", a, ["city", "state"]) == ("New Delhi", "Delhi") for a in ad))
pl = g("Price List", "Distributor", ["selling", "currency", "enabled"], as_dict=True)
chk("5.4", "Price list Distributor, selling, INR", bool(pl) and pl.selling == 1 and pl.currency == "INR")
for code, rate in [("FG-VAN-4L", 500), ("FG-MNG-4L", 750), ("FG-CHO-4L", 780)]:
    r = g("Item Price", {"item_code": code, "price_list": "Distributor"}, "price_list_rate")
    chk("5.4", f"Distributor rate {code} = {rate}", r == rate, r)
# --- 5.5 Opening stock
b = g("Batch", "PULP-001", ["item", "expiry_date"], as_dict=True)
chk("5.5", "Batch PULP-001 for RM-MNG-PULP, expiry 2027-06-30", bool(b) and b.item == "RM-MNG-PULP" and str(b.expiry_date) == "2027-06-30")
srs = frappe.get_all("Stock Reconciliation", filters={"company": C, "docstatus": ["!=", 2]}, fields=["name", "docstatus", "purpose", "expense_account", "posting_date"])
chk("5.5", "Exactly one Stock Reconciliation, submitted, Opening Stock", len(srs) == 1 and srs[0].docstatus == 1 and srs[0].purpose == "Opening Stock", srs)
chk("5.5", "Difference account Temporary Opening - FIC", srs and srs[0].expense_account == "Temporary Opening - FIC")
sr = frappe.get_doc("Stock Reconciliation", srs[0].name)
ow = {("RM-SMP","Raw Material Store - FIC"):(10,300),("RM-SUGAR","Raw Material Store - FIC"):(10,45),("RM-BUTTER","Raw Material Store - FIC"):(8,550),
      ("RM-MNG-PULP","Raw Material Store - FIC"):(10,80),("RM-VAN-ESS","Raw Material Store - FIC"):(1,2000),("RM-COCOA","Raw Material Store - FIC"):(2,400),
      ("PM-TUB-4L","Packaging Store - FIC"):(20,12),("PM-LID","Packaging Store - FIC"):(20,3)}
og = {(i.item_code, i.warehouse): (i.qty, i.valuation_rate) for i in sr.items}
chk("5.5", "All 8 opening rows with qty and valuation rate", og == ow, og)
pulp_row = [i for i in sr.items if i.item_code == "RM-MNG-PULP"][0]
chk("5.5", "Pulp row uses batch PULP-001", pulp_row.batch_no == "PULP-001" or (pulp_row.serial_and_batch_bundle and "PULP-001" in str(frappe.get_all("Serial and Batch Entry", filters={"parent": pulp_row.serial_and_batch_bundle}, pluck="batch_no"))))
chk("5.5", "No purchase invoice used for opening stock", frappe.db.count("Purchase Invoice", {"docstatus": 1}) == 1)
# --- 6 Transactions
pis = frappe.get_all("Purchase Invoice", filters={"docstatus": ["!=", 2]}, pluck="name")
pi = frappe.get_doc("Purchase Invoice", pis[0])
sis = frappe.get_all("Sales Invoice", filters={"docstatus": ["!=", 2]}, pluck="name")
si = frappe.get_doc("Sales Invoice", sis[0])
wos = frappe.get_all("Work Order", filters={"docstatus": ["!=", 2]}, pluck="name")
wo = frappe.get_doc("Work Order", wos[0])
ses = frappe.get_all("Stock Entry", filters={"work_order": wo.name, "docstatus": 1}, fields=["name", "stock_entry_type", "posting_date"])
dates = {str(pi.posting_date), str(si.posting_date)} | {str(s.posting_date) for s in ses}
chk("6", "One posting date for all three transactions, current month", len(dates) == 1 and list(dates)[0].startswith("2026-12"), dates)
chk("6.1", "One Purchase Invoice, submitted, PackRight", len(pis) == 1 and pi.docstatus == 1 and pi.supplier == "PackRight Polymers")
chk("6.1", "Update Stock ticked", pi.update_stock == 1)
chk("6.1", "Items PM-TUB-4L 30@12, PM-LID 30@3 into Packaging Store",
    sorted((i.item_code, i.qty, i.rate, i.warehouse) for i in pi.items) == [("PM-LID", 30, 3, "Packaging Store - FIC"), ("PM-TUB-4L", 30, 12, "Packaging Store - FIC")])
chk("6.1", "Taxes: Input CGST 9% + Input SGST 9%, On Net Total",
    sorted((t.account_head, t.rate, t.charge_type) for t in pi.taxes) == [("Input Tax CGST - FIC", 9, "On Net Total"), ("Input Tax SGST - FIC", 9, "On Net Total")])
chk("6.1", "Taxable 450, CGST 40.50, SGST 40.50, total 531",
    pi.net_total == 450 and [t.tax_amount for t in pi.taxes] == [40.5, 40.5] and pi.grand_total == 531 and (pi.rounded_total or 531) == 531)
b = g("Batch", "MNG-001", ["item", "expiry_date"], as_dict=True)
chk("6.2", "Batch MNG-001 for FG-MNG-4L, expiry 2027-06-30", bool(b) and b.item == "FG-MNG-4L" and str(b.expiry_date) == "2027-06-30")
chk("6.2", "Work Order FG-MNG-4L qty 10, default mango BOM", wo.production_item == "FG-MNG-4L" and wo.qty == 10 and wo.bom_no == bom.name)
chk("6.2", "Target Finished Goods - FIC, WIP Production WIP - FIC", wo.fg_warehouse == "Finished Goods - FIC" and wo.wip_warehouse == "Production WIP - FIC")
req = {r.item_code: (r.required_qty, r.source_warehouse, r.consumed_qty) for r in wo.required_items}
chk("6.2", "Required items x10 from correct stores, all consumed",
    req == {"RM-SMP": (4, "Raw Material Store - FIC", 4), "RM-SUGAR": (6, "Raw Material Store - FIC", 6), "RM-BUTTER": (3.2, "Raw Material Store - FIC", 3.2),
            "RM-MNG-PULP": (5, "Raw Material Store - FIC", 5), "PM-TUB-4L": (10, "Packaging Store - FIC", 10), "PM-LID": (10, "Packaging Store - FIC", 10)}, req)
chk("6.2", "Work Order submitted and Completed, produced 10", wo.docstatus == 1 and wo.status == "Completed" and wo.produced_qty == 10, f"{wo.status} {wo.produced_qty}")
mse = [s for s in ses if s.stock_entry_type == "Manufacture"]
fgrow = [r for r in frappe.get_doc("Stock Entry", mse[0].name).items if r.is_finished_item][0] if mse else None
chk("6.2", "Manufacture entry: finished row batch MNG-001 into Finished Goods", bool(fgrow) and fgrow.batch_no == "MNG-001" and fgrow.t_warehouse == "Finished Goods - FIC" and fgrow.qty == 10)
chk("6.3", "One Sales Invoice, submitted, City Scoop", len(sis) == 1 and si.docstatus == 1 and si.customer == "City Scoop Distributors")
chk("6.3", "Price list Distributor, Update Stock, warehouse Finished Goods", si.selling_price_list == "Distributor" and si.update_stock == 1 and si.items[0].warehouse == "Finished Goods - FIC")
chk("6.3", "Item FG-MNG-4L qty 4 rate 750 batch MNG-001", len(si.items) == 1 and si.items[0].item_code == "FG-MNG-4L" and si.items[0].qty == 4 and si.items[0].rate == 750 and si.items[0].batch_no == "MNG-001")
chk("6.3", "Taxes: Output CGST 9% + Output SGST 9%, On Net Total",
    sorted((t.account_head, t.rate, t.charge_type) for t in si.taxes) == [("Output Tax CGST - FIC", 9, "On Net Total"), ("Output Tax SGST - FIC", 9, "On Net Total")])
chk("6.3", "Taxable 3000, CGST 270, SGST 270, total 3540", si.net_total == 3000 and [t.tax_amount for t in si.taxes] == [270, 270] and si.grand_total == 3540)
# --- 7 Stock balance
for item, wh, q in [("RM-SUGAR", "Raw Material Store - FIC", 4), ("RM-MNG-PULP", "Raw Material Store - FIC", 5),
                    ("PM-TUB-4L", "Packaging Store - FIC", 40), ("FG-MNG-4L", "Finished Goods - FIC", 6),
                    ("RM-SMP", "Raw Material Store - FIC", 6), ("RM-BUTTER", "Raw Material Store - FIC", 4.8),
                    ("RM-VAN-ESS", "Raw Material Store - FIC", 1), ("RM-COCOA", "Raw Material Store - FIC", 2), ("PM-LID", "Packaging Store - FIC", 40)]:
    a = g("Bin", {"item_code": item, "warehouse": wh}, "actual_qty") or 0
    chk("7", f"Stock {item} in {wh} = {q}", abs(a - q) < 1e-9, a)
wip = frappe.db.sql("select sum(actual_qty) from tabBin where warehouse='Production WIP - FIC'")[0][0] or 0
chk("7", "Production WIP empty after completion", wip == 0, wip)
chk("7", "Batch PULP-001 = 5 and MNG-001 = 6", get_batch_qty("PULP-001", "Raw Material Store - FIC") == 5 and get_batch_qty("MNG-001", "Finished Goods - FIC") == 6)
# --- hygiene
drafts = {dt: frappe.db.count(dt, {"docstatus": 0}) for dt in ["Stock Reconciliation", "Purchase Invoice", "Sales Invoice", "Work Order", "Stock Entry", "BOM"]}
chk("hyg", "No leftover draft documents", sum(drafts.values()) == 0, drafts)
cancelled = {dt: frappe.db.count(dt, {"docstatus": 2}) for dt in drafts}
chk("hyg", "No cancelled documents", sum(cancelled.values()) == 0, cancelled)
gl = frappe.db.sql("select round(sum(debit)-sum(credit),2) from `tabGL Entry` where is_cancelled=0 and company=%s", C)[0][0]
chk("hyg", "General ledger balanced (debits = credits)", gl == 0, gl)
sv = frappe.db.sql("select round(sum(stock_value),2) from tabBin")[0][0]
sih = frappe.db.sql("select round(sum(debit)-sum(credit),2) from `tabGL Entry` where account='Stock In Hand - FIC' and is_cancelled=0")[0][0]
chk("hyg", "Stock value = Stock In Hand ledger (perpetual inventory in sync)", abs((sv or 0) - (sih or 0)) < 0.01, f"stock {sv} vs GL {sih}")
print("\n".join(R))
print(f"\nTOTAL: {sum(r.startswith('PASS') for r in R)} pass, {sum(r.startswith('FAIL') for r in R)} fail")
