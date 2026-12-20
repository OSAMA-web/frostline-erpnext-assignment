import frappe, csv, io
rows = list(csv.DictReader(io.StringIO(open('/tmp/bom.csv').read())))
co = "Frostline Ice Cream Private Limited"
for fg in ["FG-VAN-4L","FG-CHO-4L"]:
    if frappe.db.exists("BOM", {"item": fg, "docstatus": 1}):
        print("exists", fg); continue
    b = frappe.new_doc("BOM")
    b.item = fg; b.company = co; b.quantity = 1; b.is_active = 1; b.is_default = 1
    b.rm_cost_as_per = "Valuation Rate"; b.currency = "INR"
    for r in rows:
        if r["Finished Item"] != fg: continue
        b.append("items", {"item_code": r["Component"], "qty": float(r["Qty"]), "source_warehouse": r["Source Warehouse"]})
    b.insert(); b.submit()
    print(b.name, b.is_active, b.is_default, b.docstatus, "cost", b.total_cost, [(i.item_code, i.qty, i.uom, i.source_warehouse, i.rate) for i in b.items])
for name, line in [("PackRight Polymers-Billing","Rajouri Garden, New Delhi"),("City Scoop Distributors-Billing","Karol Bagh, New Delhi")]:
    a = frappe.get_doc("Address", name); a.address_line1 = line; a.save(); print("addr", name, a.address_line1, a.state)
frappe.db.commit()
print(frappe.get_all("BOM", fields=["name","item","is_active","is_default","docstatus","total_cost"]))
