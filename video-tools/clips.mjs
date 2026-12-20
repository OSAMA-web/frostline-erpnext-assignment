// Silent screen-recording clips for the assignment video. usage: node clips.mjs <clipNumber>
import { session, sleep } from "./lib.mjs";
const n = process.argv[2];

const clips = {
  // 1. Intro (30 s): the Frostline home page while you introduce yourself
  1: { target: 30, warm: "/app/frostline", run: async a => {
    await sleep(2500); await a.move(940, 240, 1600); await sleep(1800);
    await a.scrollBy(560, 2200); await sleep(2600);       // closing stock
    await a.scrollBy(620, 2200); await sleep(2600);       // the flow
    await a.scrollBy(660, 2200); await sleep(2600);       // recipes
    await a.scrollBy(-1840, 3000); await sleep(1200);     // back to top
    await a.move(842, 440, 1000);
  } },

  // 3. Items and batch PULP-001 (70 s)
  3: { target: 70, warm: "/app/frostline", run: async a => {
    await sleep(800);
    await a.search("item", "Item List");
    for (const c of ["RM-SMP","RM-SUGAR","RM-BUTTER","RM-MNG-PULP","RM-VAN-ESS","RM-COCOA","PM-TUB-4L","PM-LID","FG-VAN-4L","FG-MNG-4L","FG-CHO-4L"]) await a.hover(`.list-row a[href$="/${c}"]`, null, 600, 650).catch(()=>{});
    await a.doc("RM-MNG-PULP");
    await a.field("item_name", 1200); await a.field("item_group", 1200); await a.field("stock_uom", 1100); await a.field("is_stock_item", 1300);
    await a.tab("Inventory");
    await a.field("has_batch_no", 1500); await a.field("has_expiry_date", 1500);
    await a.field("shelf_life_in_days", 900); await a.tab("Accounting"); await a.gridRow("item_defaults", 0, 2000).catch(() => a.log("no item_defaults grid"));
    await a.search("batch", "Batch List");
    await a.doc("PULP-001");
    await a.hover("a, span, div", "Raw Material Store - FIC", 800, 2000).catch(() => {});
    await a.field("item", 1300); await a.field("batch_qty", 1300); await a.field("expiry_date", 2200);
  } },

  // 4. BOMs (70 s)
  4: { target: 70, warm: "/app/frostline", run: async a => {
    await sleep(800);
    await a.search("bom", "BOM List");
    for (const c of ["BOM-FG-MNG-4L-001", "BOM-FG-VAN-4L-001", "BOM-FG-CHO-4L-001"]) await a.hover(`.list-row a[href$="/${c}"]`, null, 600, 600).catch(()=>{});
    await a.doc("BOM-FG-MNG-4L-001");
    await a.hover(".page-indicator-pill", "Default", 700, 1100);
    await a.field("item", 1000); await a.field("quantity", 1200);
    for (let i = 0; i < 6; i++) await a.gridRow("items", i, i === 0 ? 900 : 650);
    await a.openRow("items", 0); await a.rowField("source_warehouse", 1600); await a.closeRow();
    await a.openRow("items", 4); await a.rowField("source_warehouse", 1600); await a.closeRow();
    await a.tab("Costing"); await a.field("total_cost", 2000);
    await a.search("bom", "BOM List");
    await a.doc("BOM-FG-VAN-4L-001");
    for (const i of [0, 3, 5]) await a.gridRow("items", i, i === 3 ? 1500 : 500);
    await a.search("bom", "BOM List");
    await a.doc("BOM-FG-CHO-4L-001");
    for (const i of [0, 3, 5]) await a.gridRow("items", i, i === 3 ? 1500 : 500);
  } },

  // 5. Opening Stock Reconciliation (50 s)
  5: { target: 50, warm: "/app/frostline", run: async a => {
    await sleep(700);
    await a.search("stock reconciliation", "Stock Reconciliation List");
    await a.doc("MAT-RECO-2026-00001");
    await a.hover(".page-indicator-pill", "Submitted", 700, 1200);
    await a.field("company", 900); await a.field("purpose", 1300); await a.field("posting_date", 1100);
    for (let i = 0; i < 8; i++) await a.gridRow("items", i, 700);
    await a.openRow("items", 3); await a.rowField("valuation_rate", 1000); await a.rowField("batch_no", 1800); await a.closeRow();
    await a.field("expense_account", 1300); await a.field("difference_amount", 1600);
  } },

  // 6. Purchase invoice ₹531 (55 s)
  6: { target: 55, warm: "/app/frostline", run: async a => {
    await sleep(700);
    await a.search("purchase invoice", "Purchase Invoice List");
    await a.doc("ACC-PINV-2026-00001");
    await a.field("supplier", 1100); await a.field("posting_date", 1100);
    await a.field("update_stock", 1500); await a.field("set_warehouse", 1300);
    await a.field("tax_id", 700);
    await a.gridRow("items", 0, 1200); await a.gridRow("items", 1, 1200);
    await a.openRow("items", 0); await a.rowField("qty", 900); await a.rowField("rate", 900); await a.rowField("warehouse", 1000); await a.closeRow();
    await a.ensureVisible(".frappe-control[data-fieldname=taxes]", null, 0.3);
    await a.gridRow("taxes", 0, 1300); await a.gridRow("taxes", 1, 1300);
    await a.hover(".frappe-control[data-fieldname=taxes] .grid-body .grid-row:nth-child(1) [data-fieldname=tax_amount]", null, 700, 1400).catch(()=>{});
    await a.hover(".frappe-control[data-fieldname=taxes] .grid-body .grid-row:nth-child(2) [data-fieldname=tax_amount]", null, 600, 1400).catch(()=>{});
    await a.field("total_taxes_and_charges", 1200).catch(() => {});
    await a.field("grand_total", 2200);
  } },

  // 7. Work order, stock entries, resulting stock (70 s)
  7: { target: 70, warm: "/app/frostline", run: async a => {
    await sleep(700);
    await a.search("work order", "Work Order List");
    await a.doc("MFG-WO-2026-00001");
    await a.hover(".page-indicator-pill", "Completed", 650, 800);
    await a.field("production_item", 700); await a.field("qty", 900); await a.field("bom_no", 900); await a.field("produced_qty", 1000);
    await a.field("wip_warehouse", 1000); await a.field("fg_warehouse", 1100);
    for (let i = 0; i < 6; i++) await a.gridRow("required_items", i, 300);
    await a.tab("Connections");
    await a.open(".document-link a, a", "Stock Entry");
    await a.doc("MAT-STE-2026-00001");
    for (const i of [0, 3, 4, 5]) await a.gridRow("items", i, 260);
    await a.histBack();
    await a.doc("MAT-STE-2026-00002");
    await a.openRow("items", 6); await a.rowField("t_warehouse", 600); await a.rowField("qty", 600); await a.rowField("batch_no", 1600); await a.closeRow();
    await a.search("frostline");
    await sleep(600); await a.move(940, 770, 900); await sleep(1800); await a.move(1190, 770, 800); await sleep(2000);
  } },

  // 8. Sales invoice ₹3,540 (50 s)
  8: { target: 50, warm: "/app/frostline", run: async a => {
    await sleep(700);
    await a.search("sales invoice", "Sales Invoice List");
    await a.doc("ACC-SINV-2026-00001");
    await a.field("customer", 1100);
    await a.section("Currency and Price List"); await a.field("selling_price_list", 1500);
    await a.field("update_stock", 1300); await a.field("set_warehouse", 1100);
    await a.gridRow("items", 0, 1200);
    await a.openRow("items", 0); await a.rowField("qty", 800); await a.rowField("rate", 900); await a.rowField("batch_no", 1700); await a.closeRow();
    await a.ensureVisible(".frappe-control[data-fieldname=taxes]", null, 0.3);
    await a.gridRow("taxes", 0, 1400); await a.gridRow("taxes", 1, 1400);
    await a.field("grand_total", 2200);
  } },

  // 9. Stock Balance (45 s)
  9: { target: 45, warm: "/app/frostline", run: async a => {
    await sleep(700);
    await a.search("stock balance", "Report Stock Balance");
    await sleep(800);
    await a.field("include_zero_stock_items", 400).catch(() => {});
    await a.b.click(null); await sleep(900);
    if (!(await a.b.eval("document.body.innerText.includes('RM-SUGAR')"))) await a.clickText("button", "Generate New Report", { ms: 900 }).catch(() => a.log("no generate button"));
    for (let i = 0; i < 30; i++) { await sleep(400); if (await a.b.eval("document.body.innerText.includes('RM-SUGAR')")) break; }
    await sleep(1500); a.log("report ready");
    for (const [it, d] of [["RM-SUGAR: Sugar", 3600], ["RM-MNG-PULP: Mango pulp", 3600], ["PM-TUB-4L: 4 litre tub", 3600], ["FG-MNG-4L: Mango ice cream", 4200]]) {
      await a.hover(".dt-cell__content", it, 800, d);
    }
    await a.hover(".dt-cell__content", "Balance Qty", 1000, 2500).catch(() => {});
    await a.hover("button", "View Stock Ledger", 1200, 2500).catch(() => {});
  } },
};

const c = clips[n]; if (!c) { console.log("unknown clip", n); process.exit(1); }
const a = await session(`clip${n}`);
try {
  await a.warm(c.warm);
  await a.start();
  await c.run(a);
  await a.finish(c.target);
} catch (e) { console.log("ERROR", e.message); try { await a.b.close(); } catch {} process.exit(1); }
