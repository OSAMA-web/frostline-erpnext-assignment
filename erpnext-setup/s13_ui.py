import frappe, json
U='/tmp/ui/'
rd=lambda n: open(U+n).read()
name="Frostline Dashboard"
b = frappe.get_doc("Custom HTML Block", name) if frappe.db.exists("Custom HTML Block", name) else frappe.new_doc("Custom HTML Block")
if b.is_new(): b.name = name; b.flags.name_set=True
b.html, b.style, b.script = rd('block.html'), rd('block.css'), rd('block.js')
b.private = 0
b.save() if not b.is_new() else b.insert(set_name=name)
print("block", b.name)
content=[{"id":"frostdash1","type":"custom_block","data":{"custom_block_name":name,"col":12}}]
ws = frappe.get_doc("Workspace","Frostline") if frappe.db.exists("Workspace","Frostline") else frappe.new_doc("Workspace")
ws.label=ws.title="Frostline"; ws.public=1; ws.sequence_id=0.5; ws.icon="sell"; ws.module="Stock"
ws.content=json.dumps(content); ws.set("custom_blocks",[{"custom_block_name":name,"label":name}])
ws.save() if not ws.is_new() else ws.insert()
print("workspace", ws.name, ws.public)
# logo
fn="frostline-logo.svg"
f = frappe.db.get_value("File",{"file_name":fn},"file_url")
if not f:
    fd=frappe.get_doc({"doctype":"File","file_name":fn,"is_private":0,"content":rd('logo.svg')}); fd.insert(); f=fd.file_url
nb=frappe.get_doc("Navbar Settings"); nb.app_logo=f; nb.save()
ss=frappe.get_doc("System Settings"); ss.app_name="Frostline"; ss.save()
frappe.db.commit(); frappe.clear_cache()
print("logo", f, "app_name", ss.app_name)
