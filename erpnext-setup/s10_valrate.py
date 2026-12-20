import frappe, csv
for r in csv.DictReader(open('/tmp/demo/items.csv')):
    if not r['Valuation Rate']: continue
    i=frappe.get_doc("Item",r['Item Code']); i.valuation_rate=float(r['Valuation Rate']); i.save()
    print(i.name, i.valuation_rate)
frappe.db.commit()
