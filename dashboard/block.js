(async () => {
  const R = root_element;
  const q = s => R.querySelector(s);
  const CO = "Frostline Ice Cream Private Limited";
  const inr = v => "₹" + Number(v || 0).toLocaleString("en-IN", { maximumFractionDigits: 2 });
  const num = v => Number(v || 0).toLocaleString("en-IN", { maximumFractionDigits: 2 });
  const list = async (doctype, fields, filters, order_by) =>
    (await frappe.call({ method: "frappe.client.get_list", args: { doctype, fields, filters, order_by: order_by || "creation asc", limit_page_length: 100 } })).message || [];
  const esc = v => frappe.utils.escape_html(String(v ?? ""));
  const go = route => frappe.set_route(route.split("/"));
  const bind = el => el.querySelectorAll("[data-route]").forEach(a => a.addEventListener("click", e => { e.preventDefault(); go(a.dataset.route); }));

  const [bins, recos, pis, wos, stes, sis, boms, version] = await Promise.all([
    list("Bin", ["item_code", "warehouse", "actual_qty"], [["warehouse", "like", "% - FIC"]]),
    list("Stock Reconciliation", ["name", "posting_date"], { company: CO, docstatus: 1, purpose: "Opening Stock" }),
    list("Purchase Invoice", ["name", "supplier", "net_total", "grand_total", "posting_date"], { company: CO, docstatus: 1 }),
    list("Work Order", ["name", "production_item", "qty", "produced_qty", "status"], { company: CO, docstatus: 1 }),
    list("Stock Entry", ["name", "stock_entry_type"], { company: CO, docstatus: 1 }),
    list("Sales Invoice", ["name", "customer", "net_total", "grand_total", "posting_date"], { company: CO, docstatus: 1 }),
    list("BOM", ["name", "item", "total_cost"], { company: CO, docstatus: 1, is_default: 1 }),
    frappe.call("frappe.utils.change_log.get_versions").then(r => r.message).catch(() => null),
  ]);

  const bal = (item, wh) => (bins.find(b => b.item_code === item && b.warehouse === wh) || {}).actual_qty || 0;
  const wo = wos[0], pi = pis[0], si = sis[0], reco = recos[0];
  const mfg = stes.find(s => s.stock_entry_type === "Manufacture");
  const xfer = stes.find(s => s.stock_entry_type === "Material Transfer for Manufacture");

  // hero CTA
  R.querySelectorAll('[data-route*="{wo}"]').forEach(a => a.dataset.route = wo ? a.dataset.route.replace("{wo}", wo.name) : "List/Work Order");
  bind(q(".hero"));

  // KPIs
  const kpis = [
    ["Sugar", "RM-SUGAR", "Raw Material Store - FIC", 4, "kg"],
    ["Mango pulp", "RM-MNG-PULP", "Raw Material Store - FIC", 5, "kg"],
    ["4 litre tubs", "PM-TUB-4L", "Packaging Store - FIC", 40, "nos"],
    ["Mango ice cream", "FG-MNG-4L", "Finished Goods - FIC", 6, "tubs"],
  ];
  q("#kpis").innerHTML = kpis.map(([l, it, wh, exp, u]) => {
    const v = bal(it, wh), ok = Math.abs(v - exp) < 1e-6;
    return `<div class="kpi" data-route="query-report/Stock Ledger"><div class="lbl">${l}</div>
      <div class="val">${num(v)}<small>${u}</small></div><div class="wh">${it} · ${wh.replace(" - FIC", "")}</div>
      <span class="chip ${ok ? "ok" : "bad"}">${ok ? "✓ Matches " + exp : "Expected " + exp}</span></div>`;
  }).join("");
  bind(q("#kpis"));

  // Flow
  const steps = [
    reco && { t: "Opening stock", d: reco.name, big: "8 items", sub: "Stock Reconciliation · " + frappe.datetime.str_to_user(reco.posting_date), r: `Form/Stock Reconciliation/${reco.name}` },
    pi && { t: "Buy packaging", d: pi.name, big: inr(pi.grand_total), sub: `${pi.supplier} · ${inr(pi.net_total)} + 18% GST`, r: `Form/Purchase Invoice/${pi.name}` },
    wo && { t: "Make mango tubs", d: wo.name, big: `${num(wo.produced_qty)} / ${num(wo.qty)}`, sub: `Work Order · ${wo.status}`, r: `Form/Work Order/${wo.name}` },
    xfer && { t: "Move to WIP", d: xfer.name, big: "Transfer", sub: "Stores → Production WIP", r: `Form/Stock Entry/${xfer.name}` },
    mfg && { t: "Finish production", d: mfg.name, big: "MNG-001", sub: "Batch · WIP → Finished Goods", r: `Form/Stock Entry/${mfg.name}` },
    si && { t: "Sell to distributor", d: si.name, big: inr(si.grand_total), sub: `${si.customer} · ${inr(si.net_total)} + 18% GST`, r: `Form/Sales Invoice/${si.name}` },
  ].filter(Boolean);
  q("#flow").innerHTML = steps.map((s, i) => `<div class="step" data-route="${esc(s.r)}"><div class="n">${i + 1}</div>
    <span class="status">Submitted</span><h3>${esc(s.t)}</h3><div class="doc">${esc(s.d)}</div>
    <div class="big">${esc(s.big)}</div><div class="sub">${esc(s.sub)}</div></div>`).join("");
  bind(q("#flow"));

  // Recipes
  const look = { "FG-VAN-4L": ["Vanilla", "linear-gradient(135deg,#fff4d6,#f5d98b)"], "FG-MNG-4L": ["Mango", "linear-gradient(135deg,#ffd60a,#ff9f0a)"], "FG-CHO-4L": ["Chocolate", "linear-gradient(135deg,#a0704f,#5c3a21)"] };
  const order = ["FG-MNG-4L", "FG-VAN-4L", "FG-CHO-4L"];
  const docs = await Promise.all(order.map(it => boms.find(b => b.item === it)).filter(Boolean).map(b => frappe.db.get_doc("BOM", b.name)));
  q("#recipes").innerHTML = docs.map(b => {
    const [name, g] = look[b.item] || [b.item, "#ddd"];
    return `<div class="recipe" data-route="Form/BOM/${esc(b.name)}"><div class="dot" style="background:${g}"></div>
      <h3>${name}</h3><div class="cost">${inr(b.total_cost)} per tub · ${esc(b.name)}</div>
      <ul>${b.items.map(i => `<li><span>${esc(i.item_name || i.item_code)}</span><span>${num(i.qty)} ${esc(i.uom)}</span></li>`).join("")}</ul>
      <span class="tag">${b.item === "FG-MNG-4L" ? "In production" : "Recipe only"}</span></div>`;
  }).join("");
  bind(q("#recipes"));

  // Master tiles
  const tiles = [
    ["Company", "FIC · India · INR", "Form/Company/" + CO],
    ["Warehouses", "4 stores", "List/Warehouse"],
    ["Items", "11 items", "List/Item"],
    ["Batches", "PULP-001 · MNG-001", "List/Batch"],
    ["Supplier", "PackRight Polymers", "Form/Supplier/PackRight Polymers"],
    ["Customer", "City Scoop Distributors", "Form/Customer/City Scoop Distributors"],
    ["Price list", "Distributor · INR", "List/Item Price"],
    ["Stock ledger", "Every movement", "query-report/Stock Ledger"],
  ];
  q("#tiles").innerHTML = tiles.map(([t, c, r]) => `<div class="tile" data-route="${esc(r)}"><div class="t">${esc(t)}</div><div class="c">${esc(c)}</div></div>`).join("");
  bind(q("#tiles"));

  if (version && version.erpnext) q("#foot").textContent = `Local site · ERPNext ${version.erpnext.version} · Frappe ${version.frappe.version} · Company FIC`;
})();
