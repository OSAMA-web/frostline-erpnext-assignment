import frappe
from erpnext.manufacturing.doctype.work_order.work_order import make_stock_entry

C = "Frostline Ice Cream Private Limited"
D = "2026-12-19"
PK, FG = "Packaging Store - FIC", "Finished Goods - FIC"
log = []

def tax_rows(kind):
    return [dict(charge_type="On Net Total", account_head=f"{kind} Tax {t} - FIC", rate=9,
                 description=f"{kind} {t} @ 9%", cost_center="Main - FIC") for t in ("CGST", "SGST")]

# 1. Purchase Invoice
pi_name = frappe.db.get_value("Purchase Invoice", {"supplier": "PackRight Polymers", "docstatus": 1})
if pi_name:
    log.append(f"exists  Purchase Invoice {pi_name}")
else:
    pi = frappe.get_doc(dict(doctype="Purchase Invoice", company=C, supplier="PackRight Polymers",
        posting_date=D, posting_time="10:00:00", set_posting_time=1, bill_date=D, update_stock=1,
        set_warehouse=PK, taxes_and_charges="In-State GST 18% Purchase - FIC",
        items=[dict(item_code="PM-TUB-4L", qty=30, rate=12, warehouse=PK),
               dict(item_code="PM-LID", qty=30, rate=3, warehouse=PK)],
        taxes=tax_rows("Input")))
    pi.insert(); pi.submit(); pi_name = pi.name
    log.append(f"submitted Purchase Invoice {pi.name}: net {pi.net_total}, "
               + ", ".join(f"{t.account_head} {t.tax_amount}" for t in pi.taxes)
               + f", grand total {pi.grand_total}, rounded {pi.rounded_total}")

# 2. Work Order + transfer + manufacture
bom = frappe.db.get_value("BOM", {"item": "FG-MNG-4L", "is_default": 1, "docstatus": 1})
wo_name = frappe.db.get_value("Work Order", {"production_item": "FG-MNG-4L", "docstatus": 1})
if not wo_name:
    wo = frappe.get_doc(dict(doctype="Work Order", company=C, production_item="FG-MNG-4L", bom_no=bom,
        qty=10, wip_warehouse="Production WIP - FIC", fg_warehouse=FG,
        planned_start_date=f"{D} 11:00:00", use_multi_level_bom=0))
    wo.insert()
    log.append(f"Work Order {wo.name} required items:")
    for r in wo.required_items:
        log.append(f"    {r.item_code:12} {r.required_qty} from {r.source_warehouse}")
    wo.submit(); wo_name = wo.name
    log.append(f"submitted Work Order {wo.name} (status {wo.status})")
wo = frappe.get_doc("Work Order", wo_name)

if wo.material_transferred_for_manufacturing < wo.qty:
    se = frappe.get_doc(make_stock_entry(wo.name, "Material Transfer for Manufacture", wo.qty))
    se.posting_date, se.posting_time, se.set_posting_time = D, "11:00:00", 1
    for r in se.items:
        if r.item_code == "RM-MNG-PULP":
            r.use_serial_batch_fields, r.batch_no = 1, "PULP-001"
    se.insert(); se.submit()
    log.append(f"submitted Stock Entry {se.name} (Material Transfer for Manufacture):")
    for r in se.items:
        log.append(f"    {r.item_code:12} {r.qty} {r.s_warehouse} -> {r.t_warehouse} {r.batch_no or ''}")

wo.reload()
if wo.produced_qty < wo.qty:
    se = frappe.get_doc(make_stock_entry(wo.name, "Manufacture", wo.qty))
    se.posting_date, se.posting_time, se.set_posting_time = D, "12:00:00", 1
    for r in se.items:
        if r.item_code == "RM-MNG-PULP":
            r.use_serial_batch_fields, r.batch_no = 1, "PULP-001"
        if r.is_finished_item:
            r.use_serial_batch_fields, r.batch_no = 1, "MNG-001"
    se.insert(); se.submit()
    log.append(f"submitted Stock Entry {se.name} (Manufacture):")
    for r in se.items:
        log.append(f"    {r.item_code:12} {r.qty} {r.s_warehouse or '':24} -> {r.t_warehouse or '':22} {r.batch_no or ''} @ {r.basic_rate}")
wo.reload()
log.append(f"Work Order {wo.name}: produced {wo.produced_qty}/{wo.qty}, status {wo.status}")

# 3. Sales Invoice
si_name = frappe.db.get_value("Sales Invoice", {"customer": "City Scoop Distributors", "docstatus": 1})
if si_name:
    log.append(f"exists  Sales Invoice {si_name}")
else:
    si = frappe.get_doc(dict(doctype="Sales Invoice", company=C, customer="City Scoop Distributors",
        posting_date=D, posting_time="13:00:00", set_posting_time=1, due_date=D,
        selling_price_list="Distributor", update_stock=1, set_warehouse=FG,
        taxes_and_charges="In-State GST 18% Sales - FIC",
        items=[dict(item_code="FG-MNG-4L", qty=4, warehouse=FG, use_serial_batch_fields=1, batch_no="MNG-001")],
        taxes=tax_rows("Output")))
    si.insert()
    log.append(f"Sales Invoice price-list rate pulled: {si.items[0].price_list_rate}, rate {si.items[0].rate}")
    si.submit()
    log.append(f"submitted Sales Invoice {si.name}: net {si.net_total}, "
               + ", ".join(f"{t.account_head} {t.tax_amount}" for t in si.taxes)
               + f", grand total {si.grand_total}, rounded {si.rounded_total}, batch {si.items[0].batch_no}")

frappe.db.commit()
print("\n".join(log))
