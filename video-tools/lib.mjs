// Shared recording helpers built on cdp.mjs. All page queries run in the recorder's own Chrome.
import fs from "node:fs"; import { launch, sleep, H } from "./cdp.mjs";
export { sleep };
export const BASE = "http://localhost:8080";

export async function session(name) {
  const sid = fs.readFileSync(new URL("../rec_sid.txt", import.meta.url), "utf8").trim();
  const out = new URL(`./${name}`, import.meta.url).pathname;
  fs.rmSync(out, { recursive: true, force: true });
  const b = await launch({ outDir: out, sid });
  const A = new Actions(b);
  return A;
}

class Actions {
  constructor(b) { this.b = b; }
  t() { return this.b.now().toFixed(1); }
  log(m) { console.log(`${this.t().padStart(5)}s  ${m}`); }
  async warm(url) {
    await this.b.goto(BASE + url); await sleep(2500);
    if ((await this.b.eval("location.pathname")).startsWith("/login")) throw new Error("NOT LOGGED IN");
    await this.b.move(1150, 560, 10);
  }
  async start() { await this.b.startRec(); }
  async hold(until) { while (this.b.now() < until) await sleep(40); }
  async finish(target) {
    const end = this.b.now(); this.log(`actions done (target ${target}s)`);
    if (end > target - 0.3) console.log("WARNING: overran target");
    await this.hold(target + 0.6);
    const d = await this.b.stopRec(); console.log(`recorded ${d.toFixed(1)}s, ${this.b.frames.length} frames`);
    await this.b.close();
  }
  async idle(x = 500) { await this.b.idle(x); }
  // keep the pointer in the content area before scrolling
  async toContent() { if (this.b.mx < 300 || this.b.mx > 1290) await this.b.move(900 + Math.random() * 120, 520, 500); }
  async search(query, pick) {
    await this.b.click(".navbar-modal-search-mobile, input[placeholder*=Search], .search-bar", null, { ms: 900 }); await sleep(500);
    await this.b.type(query); await sleep(900);
    if (pick) {
      const box = await this.b.waitFor(".modal.show a, .modal.show li, .modal.show div, .modal.show span", pick, 5000);
      await this.b.move(box.x - box.w / 2 + 80, box.y, 600); await sleep(250); await this.b.click(null);
    } else { await this.b.key("Enter", "Enter", 13); }
    await this.idle(700); this.log(`opened ${query}`);
  }
  async clickText(sel, text, o) { await this.b.click(sel, text, o); }
  async doc(name) {
    const sel = `.list-row a[href$="/${encodeURIComponent(name)}"], .list-row a[href$="/${name}"]`;
    await this.b.click(sel, null, { ms: 900 }); await this.idle(800); this.log(`doc ${name}`);
  }
  async open(sel, text) { await this.b.click(sel, text, { ms: 900 }); await this.idle(700); this.log(`open ${text || sel}`); }
  async hover(sel, text, ms = 750, dwell = 900) {
    await this.ensureVisible(sel, text);
    await this.b.moveTo(sel, text, ms); await sleep(dwell);
  }
  async field(fn, dwell = 1000, ms = 750) {
    const sel = `.frappe-control[data-fieldname="${fn}"] .control-input-wrapper, .frappe-control[data-fieldname="${fn}"] .control-value, .frappe-control[data-fieldname="${fn}"] label`;
    try { await this.b.waitFor(sel, null, 2500); await this.hover(sel, null, ms, dwell); } catch { this.log(`skip field ${fn}`); }
  }
  async rowField(fn, dwell = 1100) {
    const sel = `.grid-row-open .frappe-control[data-fieldname="${fn}"] .control-input-wrapper, .grid-row-open .frappe-control[data-fieldname="${fn}"] .control-value`;
    try { await this.b.waitFor(sel, null, 2000); await this.ensureVisible(sel, null, 0.5); await this.b.moveTo(sel, null, 700); await sleep(dwell); } catch { this.log(`skip row field ${fn}`); }
  }
  async tab(name) { await this.b.click(".form-tabs .nav-link", name, { ms: 800 }); await sleep(900); this.log(`tab ${name}`); }
  async section(name) { await this.ensureVisible(".section-head", name); await this.b.click(".section-head", name, { ms: 800 }); await sleep(900); }
  async ensureVisible(sel, text, frac = 0.45) {
    const box = await this.b.waitFor(sel, text);
    if (box.top > 70 && box.top + box.h < H - 40) return;
    await this.toContent();
    await this.b.scroll(box.top - H * frac, 900); await sleep(350);
    const after = await this.b.box(sel, text);
    if (after && Math.abs(after.top - box.top) < 5) {
      // wheel did not move the right container: scroll it smoothly the same way a trackpad would
      await this.b.eval(`(()=>{const els=[...document.querySelectorAll(${JSON.stringify(sel)})].filter(e=>e.offsetParent${text ? `&&e.innerText.includes(${JSON.stringify(text)})` : ""}); if(els[0]) els[0].scrollIntoView({behavior:'smooth',block:'center'});})()`);
      await sleep(1000);
    }
  }
  async scrollBy(dy, ms = 1000) { await this.toContent(); await this.b.scroll(dy, ms); await sleep(300); }
  async gridRow(grid, idx, dwell = 1000) {
    const sel = `.frappe-control[data-fieldname="${grid}"] .grid-body .grid-row:nth-child(${idx + 1}) .grid-static-col`;
    await this.ensureVisible(sel);
    await this.b.moveTo(sel, null, 600); await sleep(dwell);
  }
  async openRow(grid, idx) {
    const sel = `.frappe-control[data-fieldname="${grid}"] .grid-body .grid-row:nth-child(${idx + 1}) .btn-open-row`;
    await this.ensureVisible(sel);
    await this.b.click(sel, null, { ms: 800 }); await sleep(1100); this.log(`row ${grid}#${idx + 1} open`);
  }
  async closeRow() { await this.b.key("Escape", "Escape", 27); await sleep(1200); }
  async back() { await this.b.send("Page.navigate", { url: "about:blank" }).catch(() => {}); }
  async crumb(text) { await this.b.click(".page-head a, .page-title a, .breadcrumb a, .title-area a, a", text, { ms: 900 }); await this.idle(700); }
  async histBack() { await this.b.eval("history.back()"); await this.idle(900); this.log("back"); }
  async goto(url) { await this.b.goto(BASE + url); await sleep(600); }
  async move(x, y, ms) { await this.b.move(x, y, ms); }
}
