import frappe

C = "Frostline Ice Cream Private Limited"
log = []

def ensure(doctype, name, data):
    if frappe.db.exists(doctype, name):
        log.append(f"exists  {doctype}: {name}")
        return frappe.get_doc(doctype, name)
    d = frappe.get_doc(dict(doctype=doctype, **data))
    d.insert()
    log.append(f"created {doctype}: {d.name}")
    return d

def address(title, link_dt, link_name, extra=None):
    if frappe.db.exists("Address", {"address_title": title}):
        log.append(f"exists  Address: {title}")
        return
    d = frappe.get_doc(dict(doctype="Address", address_title=title, address_type="Billing",
        address_line1="New Delhi", city="New Delhi", state="Delhi", country="India",
        links=[{"link_doctype": link_dt, "link_name": link_name}], **(extra or {})))
    d.insert()
    log.append(f"created Address: {d.name}")

# v16: batch tracking must be activated in Stock Settings first
ss = frappe.get_doc("Stock Settings")
if not ss.enable_serial_and_batch_no_for_item:
    ss.enable_serial_and_batch_no_for_item = 1; ss.save(); log.append("Stock Settings: batch/serial activated")

# Company address + dummy GSTIN in Tax ID
co = frappe.get_doc("Company", C)
if co.tax_id != "07AABCF1234A1ZG":
    co.tax_id = "07AABCF1234A1ZG"; co.save(); log.append("company tax_id set")
address(C, "Company", C, {"is_your_company_address": 1, "is_primary_address": 1})

# GST accounts under Duties and Taxes
for nm in ["Input Tax CGST", "Input Tax SGST", "Output Tax CGST", "Output Tax SGST"]:
    ensure("Account", f"{nm} - FIC", dict(account_name=nm, parent_account="Duties and Taxes - FIC",
        company=C, account_type="Tax", tax_rate=9, is_group=0))

# Tax templates (purchase = input, sales = output)
def taxes(kind):
    return [dict(charge_type="On Net Total", account_head=f"{kind} Tax {t} - FIC", rate=9,
                 description=f"{kind} {t} @ 9%", cost_center="Main - FIC") for t in ("CGST", "SGST")]
ensure("Purchase Taxes and Charges Template", "In-State GST 18% Purchase - FIC",
    dict(title="In-State GST 18% Purchase", company=C, taxes=taxes("Input")))
ensure("Sales Taxes and Charges Template", "In-State GST 18% Sales - FIC",
    dict(title="In-State GST 18% Sales", company=C, taxes=taxes("Output")))

# Warehouses (Finished Goods - FIC already created by the wizard)
for w in ["Raw Material Store", "Packaging Store", "Production WIP", "Finished Goods"]:
    ensure("Warehouse", f"{w} - FIC", dict(warehouse_name=w, company=C,
        parent_warehouse="All Warehouses - FIC", is_group=0))

# Item groups
for g in ["Raw Material", "Packaging", "Finished Goods"]:
    ensure("Item Group", g, dict(item_group_name=g, parent_item_group="All Item Groups", is_group=0))

# Items (from PDF section 5.2)
RM, PK, FG = "Raw Material Store - FIC", "Packaging Store - FIC", "Finished Goods - FIC"
items = [
    ("RM-SMP", "Skimmed milk powder", "Raw Material", "Kg", RM, 0),
    ("RM-SUGAR", "Sugar", "Raw Material", "Kg", RM, 0),
    ("RM-BUTTER", "White butter", "Raw Material", "Kg", RM, 0),
    ("RM-MNG-PULP", "Mango pulp", "Raw Material", "Kg", RM, 1),
    ("RM-VAN-ESS", "Vanilla essence", "Raw Material", "Litre", RM, 0),
    ("RM-COCOA", "Cocoa powder", "Raw Material", "Kg", RM, 0),
    ("PM-TUB-4L", "4 litre tub", "Packaging", "Nos", PK, 0),
    ("PM-LID", "Lid", "Packaging", "Nos", PK, 0),
    ("FG-VAN-4L", "Vanilla ice cream 4 litre", "Finished Goods", "Nos", FG, 1),
    ("FG-MNG-4L", "Mango ice cream 4 litre", "Finished Goods", "Nos", FG, 1),
    ("FG-CHO-4L", "Chocolate ice cream 4 litre", "Finished Goods", "Nos", FG, 1),
]
for code, name, grp, uom, wh, batch in items:
    fg = grp == "Finished Goods"
    ensure("Item", code, dict(item_code=code, item_name=name, item_group=grp, stock_uom=uom,
        is_stock_item=1, include_item_in_manufacturing=1, has_batch_no=batch, has_expiry_date=batch,
        is_purchase_item=0 if fg else 1, is_sales_item=1 if fg else 0,
        item_defaults=[{"company": C, "default_warehouse": wh}]))

# Supplier and customer with Delhi addresses
ensure("Supplier", "PackRight Polymers", dict(supplier_name="PackRight Polymers",
    supplier_group="Local", supplier_type="Company", country="India", tax_id="07AABCP5678B1ZG"))
address("PackRight Polymers", "Supplier", "PackRight Polymers", {"is_primary_address": 1})
ensure("Customer", "City Scoop Distributors", dict(customer_name="City Scoop Distributors",
    customer_group="Commercial", territory="India", customer_type="Company",
    tax_id="07AABCS4321C1ZX", default_price_list="Distributor" if frappe.db.exists("Price List", "Distributor") else None))
address("City Scoop Distributors", "Customer", "City Scoop Distributors", {"is_primary_address": 1})

# Distributor price list
ensure("Price List", "Distributor", dict(price_list_name="Distributor", currency="INR", selling=1, buying=0, enabled=1))
cu = frappe.get_doc("Customer", "City Scoop Distributors")
if cu.default_price_list != "Distributor":
    cu.default_price_list = "Distributor"; cu.save(); log.append("customer default price list = Distributor")
for code, rate in [("FG-VAN-4L", 500), ("FG-MNG-4L", 750), ("FG-CHO-4L", 780)]:
    if not frappe.db.exists("Item Price", {"item_code": code, "price_list": "Distributor"}):
        frappe.get_doc(dict(doctype="Item Price", item_code=code, price_list="Distributor",
            price_list_rate=rate, currency="INR", selling=1)).insert()
        log.append(f"created Item Price: {code} {rate}")

frappe.db.commit()
print("\n".join(log))
