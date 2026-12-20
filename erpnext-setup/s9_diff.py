import frappe, csv
D='/tmp/demo/'
def rd(n): return list(csv.DictReader(open(D+n)))
diffs=[]
def chk(label, exp, got):
    ok = str(exp).strip().lower()==str(got).strip().lower()
    if not ok: diffs.append(f"{label}: file={exp!r} erp={got!r}")
co="Frostline Ice Cream Private Limited"
for r in rd('warehouses.csv'):
    n=r['Warehouse Name']+' - FIC'
    w=frappe.db.get_value("Warehouse",n,["company","is_group"],as_dict=1)
    chk("wh "+n, "exists", "exists" if w else "missing")
    if w: chk("wh co "+n, co, w.company); chk("wh group "+n, 0, w.is_group)
for r in rd('items.csv'):
    c=r['Item Code']
    if not frappe.db.exists("Item",c): diffs.append("missing item "+c); continue
    i=frappe.get_doc("Item",c)
    chk(c+" name", r['Item Name'], i.item_name); chk(c+" group", r['Item Group'], i.item_group)
    chk(c+" uom", r['Stock UOM'], i.stock_uom)
    chk(c+" batch", r['Has Batch No']=='Yes', bool(i.has_batch_no)); chk(c+" expiry", r['Has Expiry Date']=='Yes', bool(i.has_expiry_date))
    chk(c+" valuation_rate", float(r['Valuation Rate'] or 0), float(i.valuation_rate or 0))
    chk(c+" default wh", r['Default Warehouse'], (i.item_defaults[0].default_warehouse if i.item_defaults else ''))
    chk(c+" stock item", 1, i.is_stock_item)
for fg in ["FG-VAN-4L","FG-MNG-4L","FG-CHO-4L"]:
    b=frappe.get_doc("BOM", frappe.db.get_value("BOM",{"item":fg,"is_default":1,"docstatus":1}))
    exp={(r['Component'],float(r['Qty']),r['Source Warehouse']) for r in rd('bom.csv') if r['Finished Item']==fg}
    got={(x.item_code,float(x.qty),x.source_warehouse) for x in b.items}
    chk("bom "+fg, sorted(exp), sorted(got)); chk("bom qty "+fg,1,b.quantity)
sr=frappe.get_all("Stock Reconciliation",filters={"purpose":"Opening Stock","docstatus":1},pluck="name")
chk("opening recos",1,len(sr))
s=frappe.get_doc("Stock Reconciliation",sr[0])
for r in rd('opening_stock.csv'):
    m=[x for x in s.items if x.item_code==r['Item Code']]
    if not m: diffs.append("opening missing "+r['Item Code']); continue
    x=m[0]
    chk("os wh "+x.item_code,r['Warehouse'],x.warehouse); chk("os qty "+x.item_code,float(r['Qty']),float(x.qty)); chk("os rate "+x.item_code,float(r['Valuation Rate']),float(x.valuation_rate))
    if r['Batch No']:
        bn = x.batch_no or (frappe.get_all("Serial and Batch Entry",filters={"parent":x.serial_and_batch_bundle},pluck="batch_no") or [''])[0]
        chk("os batch "+x.item_code,r['Batch No'],bn)
        chk("batch expiry "+r['Batch No'],r['Expiry Date'],str(frappe.db.get_value("Batch",r['Batch No'],"expiry_date")))
for r in rd('parties.csv'):
    t=r['Party Type']; n=r['Party Name']
    if not frappe.db.exists(t,n): diffs.append("missing "+t+" "+n); continue
    p=frappe.get_doc(t,n); chk(n+" gstin(tax_id)",r['GSTIN'],p.tax_id)
    if r['Price List']: chk(n+" price list",r['Price List'],p.default_price_list)
    a=frappe.get_doc("Address",n+"-Billing")
    chk(n+" addr",r['Address'],a.address_line1); chk(n+" city",r['City'],a.city); chk(n+" state",r['State'],a.state)
for r in rd('prices.csv'):
    v=frappe.db.get_value("Item Price",{"item_code":r['Item Code'],"price_list":r['Price List']},"price_list_rate")
    chk("price "+r['Item Code'],float(r['Selling Rate']),float(v or 0))
chk("price list currency","INR",frappe.db.get_value("Price List","Distributor","currency"))
print("DIFFS:",len(diffs)); [print(" -",d) for d in diffs]
