import frappe

C = "Frostline Ice Cream Private Limited"
RM, PK = "Raw Material Store - FIC", "Packaging Store - FIC"
log = []

# Batches
for bid, item in [("PULP-001", "RM-MNG-PULP"), ("MNG-001", "FG-MNG-4L")]:
    if not frappe.db.exists("Batch", bid):
        frappe.get_doc(dict(doctype="Batch", batch_id=bid, item=item, expiry_date="2027-06-30")).insert()
        log.append(f"created Batch {bid} for {item}, expiry 2027-06-30")

# Opening Stock Reconciliation (only one)
existing = frappe.get_all("Stock Reconciliation", filters={"company": C, "purpose": "Opening Stock", "docstatus": 1}, pluck="name")
if existing:
    log.append(f"exists  Stock Reconciliation {existing}")
else:
    rows = [("RM-SMP", RM, 10, 300), ("RM-SUGAR", RM, 10, 45), ("RM-BUTTER", RM, 8, 550),
            ("RM-MNG-PULP", RM, 10, 80), ("RM-VAN-ESS", RM, 1, 2000), ("RM-COCOA", RM, 2, 400),
            ("PM-TUB-4L", PK, 20, 12), ("PM-LID", PK, 20, 3)]
    sr = frappe.get_doc(dict(doctype="Stock Reconciliation", company=C, purpose="Opening Stock",
        posting_date="2026-12-01", posting_time="09:00:00", set_posting_time=1,
        expense_account="Temporary Opening - FIC", cost_center="Main - FIC",
        items=[dict(item_code=i, warehouse=w, qty=q, valuation_rate=r, use_serial_batch_fields=1,
                    batch_no="PULP-001" if i == "RM-MNG-PULP" else None) for i, w, q, r in rows]))
    sr.insert(); sr.submit()
    log.append(f"submitted Stock Reconciliation {sr.name}, difference account {sr.expense_account}, value {sr.difference_amount}")

# Mango BOM, quantity 1 tub
if frappe.db.exists("BOM", {"item": "FG-MNG-4L", "docstatus": 1, "is_default": 1}):
    log.append("exists  default mango BOM")
else:
    comps = [("RM-SMP", 0.4, RM), ("RM-SUGAR", 0.6, RM), ("RM-BUTTER", 0.32, RM),
             ("RM-MNG-PULP", 0.5, RM), ("PM-TUB-4L", 1, PK), ("PM-LID", 1, PK)]
    b = frappe.get_doc(dict(doctype="BOM", item="FG-MNG-4L", company=C, quantity=1,
        is_active=1, is_default=1, currency="INR", rm_cost_as_per="Valuation Rate",
        items=[dict(item_code=i, qty=q, source_warehouse=w) for i, q, w in comps]))
    b.insert(); b.submit()
    log.append(f"submitted BOM {b.name}: raw material cost {b.raw_material_cost}, total {b.total_cost}")
    for it in b.items:
        log.append(f"    {it.item_code:12} {it.qty} {it.uom} from {it.source_warehouse} @ {it.rate} = {it.amount}")

frappe.db.commit()
print("\n".join(log))
