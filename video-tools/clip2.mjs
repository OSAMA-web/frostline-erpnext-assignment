// Clip 2 (0:30–1:40 in the final video): site, ERPNext version, company, four warehouses. Target 70 s.
import fs from "node:fs"; import { launch, sleep } from "./cdp.mjs";
const sid = fs.readFileSync("../rec_sid.txt", "utf8").trim();
const out = "./clip2"; fs.rmSync(out, { recursive: true, force: true });
const b = await launch({ outDir: out, sid });
const BASE = "http://localhost:8080";
const T = () => b.now().toFixed(1);
const hold = async (until) => { while (b.now() < until) await sleep(50); };
const hover = async (sel, text, ms = 800, dwell = 900) => { await b.moveTo(sel, text, ms); await sleep(dwell); };

// warm-up (not recorded): load the dashboard fully
await b.goto(BASE + "/app/frostline"); await sleep(2500); if ((await b.eval("location.pathname")).startsWith("/login")) { console.log("NOT LOGGED IN"); await b.close(); process.exit(2); }
await b.move(1120, 600, 10);
await b.startRec();

// A. The running site (0–7 s)
await sleep(1200);
await b.move(940, 230, 1400); await sleep(900);         // over the headline
await b.move(842, 440, 1100); await sleep(1200);        // over "View stock balance"
await hold(6.5);
// B. Logo -> desk home (7–10)
await b.click(".dock-logo, .header-logo, .shell-header", null, { ms: 1100 }); await b.idle(400);
console.log("home", T());
// C. Avatar menu -> About (10–15)
await sleep(600);
const av = await b.eval(`(()=>{const e=[...document.querySelectorAll('.avatar-frame')].filter(e=>e.offsetParent).pop(); const r=e.getBoundingClientRect(); return {x:r.left+r.width/2,y:r.top+r.height/2}})()`);
await b.move(av.x, av.y, 1300); await sleep(300); await b.click(null); await sleep(900);
await b.click("a,button,div,span", "About", { ms: 700 }); await sleep(1200);
console.log("about", T());
// D. Read the versions (15–25)
await hover("div,span,p", "frappe: 16", 900, 1800);
await hover("div,span,p", "erpnext: 16", 800, 2600);
await hold(24.5);
// E. Close (25–26.5)
await b.click("button.btn-modal-close, .modal.show .btn-close, .modal.show [data-dismiss=modal]", null, { ms: 900 }).catch(async () => { await b.key("Escape", "Escape", 27); });
await sleep(700);
// F. Company via search (26.5–44)
await b.click(".navbar-modal-search-mobile, input[placeholder*=Search], .search-bar", null, { ms: 900 }); await sleep(600);
await b.type("company"); await sleep(900);
await b.key("Enter", "Enter", 13); await b.idle(500);
console.log("company list", T());
await b.click("a", "Frostline Ice Cream", { ms: 1000 }); await b.idle(700);
console.log("company form", T());
await hover("input[data-fieldname=abbr], [data-fieldname=abbr] .control-value, [data-fieldname=abbr] input", null, 900, 1300);
await hover("[data-fieldname=default_currency] input, [data-fieldname=default_currency] .control-value", null, 700, 1100);
await hover("[data-fieldname=country] input, [data-fieldname=country] .control-value", null, 700, 1100);
await hover("[data-fieldname=tax_id] input, [data-fieldname=tax_id] .control-value", null, 800, 1100);
await b.click(".section-head, .section-head span", "Address & Contact", { ms: 900 }).catch(() => {}); await sleep(1600);
console.log("company done", T());
await hold(44);
// G. Warehouses (44–70)
await b.click(".navbar-modal-search-mobile, input[placeholder*=Search], .search-bar", null, { ms: 900 }); await sleep(600);
await b.type("warehouse"); await sleep(900);
await b.key("Enter", "Enter", 13); await b.idle(700);
console.log("warehouse tree", T());
await b.click(".tree-label, .tree-link, span, a", "All Warehouses - FIC", { ms: 1000 }); await b.idle(1200);
for (const w of ["Raw Material Store - FIC", "Packaging Store - FIC", "Production WIP - FIC", "Finished Goods - FIC"]) {
  await hover(".tree-label, .tree-link, span, a", w, 800, 2200);
}
await b.move(1150, 600, 1400);
console.log("end", T());
await hold(71);
const dur = await b.stopRec();
console.log("recorded", dur.toFixed(1), "s,", b.frames.length, "frames");
await b.close();
