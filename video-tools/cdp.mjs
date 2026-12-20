import os from "node:os";
import path from "node:path";
// Minimal Chrome DevTools Protocol driver + screencast recorder (no dependencies).
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

export const W = 1600, H = 940;
const sleep = ms => new Promise(r => setTimeout(r, ms));
export { sleep };

export async function launch({ outDir, sid, port = 9333 }) {
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "rec-profile-"));
  const chrome = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", [
    "--headless=new", `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`,
    `--window-size=${W},${H}`, "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
    "--force-color-profile=srgb", "--font-render-hinting=none", "about:blank",
  ], { stdio: "ignore" });
  let targets;
  for (let i = 0; i < 50; i++) {
    try { targets = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); if (targets.find(t => t.type === "page")) break; } catch {}
    await sleep(200);
  }
  const page = targets.find(t => t.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener("open", r, { once: true }));
  let id = 0; const pending = new Map(); const handlers = {};
  ws.addEventListener("message", ev => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result); }
    else if (m.method && handlers[m.method]) handlers[m.method].forEach(h => h(m.params));
  });
  const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); });
  const on = (method, h) => (handlers[method] ||= []).push(h);

  await send("Page.enable"); await send("Runtime.enable"); await send("Network.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  await send("Network.setCookie", { name: "sid", value: sid, domain: "localhost", path: "/", httpOnly: true });
  await send("Page.addScriptToEvaluateOnNewDocument", { source: fs.readFileSync(new URL("./cursor.js", import.meta.url), "utf8") });

  const b = new Browser(send, on, chrome, outDir);
  return b;
}

class Browser {
  constructor(send, on, proc, outDir) {
    Object.assign(this, { send, on, proc, outDir });
    this.mx = W / 2; this.my = H / 2; this.frames = []; this.urls = []; this.t0 = null; this.recording = false;
    on("Page.screencastFrame", p => {
      this.send("Page.screencastFrameAck", { sessionId: p.sessionId }).catch(() => {});
      if (!this.recording) return;
      const t = p.metadata.timestamp;
      if (this.t0 === null) this.t0 = t;
      const f = path.join(this.outDir, `f${String(this.frames.length).padStart(6, "0")}.jpg`);
      fs.writeFileSync(f, Buffer.from(p.data, "base64"));
      this.frames.push({ t: t - this.t0, f: path.basename(f) });
    });
    on("Page.frameNavigated", p => { if (!p.frame.parentId) this.mark(p.frame.url); });
    on("Page.navigatedWithinDocument", p => this.mark(p.url));
  }
  mark(url) { if (this.t0 !== null) this.urls.push({ t: this.now(), url }); else this.firstUrl = url; }
  now() { return this.t0 === null ? 0 : (Date.now() / 1000 - this.wall0); }
  async startRec() {
    fs.mkdirSync(this.outDir, { recursive: true });
    this.recording = true;
    await this.send("Page.startScreencast", { format: "jpeg", quality: 92, maxWidth: W, maxHeight: H, everyNthFrame: 1 });
    while (this.t0 === null) await sleep(20);
    this.wall0 = Date.now() / 1000;
    const url = await this.eval("location.href"); this.urls.push({ t: 0, url });
  }
  async stopRec() {
    // keep a heartbeat so the last frame lasts until the end
    await this.send("Page.stopScreencast"); this.recording = false;
    const dur = this.now();
    fs.writeFileSync(path.join(this.outDir, "index.json"), JSON.stringify({ duration: dur, frames: this.frames, urls: this.urls, W, H }));
    return dur;
  }
  async goto(url) { await this.send("Page.navigate", { url }); await this.idle(); }
  async idle(extra = 600) {
    for (let i = 0; i < 25; i++) {
      const busy = await this.eval("document.readyState!=='complete' || !!(window.frappe && frappe.request && frappe.request.ajax_count>0)").catch(() => true);
      if (!busy) break; await sleep(120);
    }
    await sleep(extra);
  }
  async eval(expr) {
    const r = await this.send("Runtime.evaluate", { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + " " + (r.exceptionDetails.exception?.description || ""));
    return r.result.value;
  }
  // center of first visible element matching a CSS selector, optionally containing text
  async box(sel, text) {
    const js = `(()=>{const els=[...document.querySelectorAll(${JSON.stringify(sel)})].filter(e=>{const r=e.getBoundingClientRect();const s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'${text ? `&&e.innerText.trim().includes(${JSON.stringify(text)})` : ""}});
      if(!els.length) return null; els.sort((a,b)=>{const ra=a.getBoundingClientRect(),rb=b.getBoundingClientRect();return ra.width*ra.height-rb.width*rb.height}); const e=els[0]; const r=e.getBoundingClientRect(); return {x:r.left+r.width/2,y:r.top+r.height/2,w:r.width,h:r.height,top:r.top,left:r.left};})()`;
    return this.eval(js);
  }
  async waitFor(sel, text, ms = 8000) {
    const end = Date.now() + ms; let b;
    while (Date.now() < end) { b = await this.box(sel, text); if (b) return b; await sleep(120); }
    throw new Error(`not found: ${sel} ${text || ""}`);
  }
  async move(x, y, ms = 700) {
    const sx = this.mx, sy = this.my, steps = Math.max(8, Math.round(ms / 16));
    // slight arc like a hand movement
    const cx = (sx + x) / 2 + (Math.random() - .5) * 80, cy = (sy + y) / 2 - Math.abs(x - sx) * .08;
    for (let i = 1; i <= steps; i++) {
      const u = i / steps, e = u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
      const px = (1 - e) * (1 - e) * sx + 2 * (1 - e) * e * cx + e * e * x;
      const py = (1 - e) * (1 - e) * sy + 2 * (1 - e) * e * cy + e * e * y;
      await this.send("Input.dispatchMouseEvent", { type: "mouseMoved", x: px, y: py });
      await sleep(ms / steps);
    }
    this.mx = x; this.my = y;
  }
  async moveTo(sel, text, ms) { const b = await this.waitFor(sel, text); await this.move(b.x, b.y, ms); return b; }
  async click(sel, text, { ms = 700, pause = 250 } = {}) {
    if (sel) await this.moveTo(sel, text, ms);
    await sleep(pause);
    await this.send("Input.dispatchMouseEvent", { type: "mousePressed", x: this.mx, y: this.my, button: "left", clickCount: 1 });
    await sleep(90);
    await this.send("Input.dispatchMouseEvent", { type: "mouseReleased", x: this.mx, y: this.my, button: "left", clickCount: 1 });
  }
  async type(text, cps = 9) {
    for (const ch of text) {
      await this.send("Input.dispatchKeyEvent", { type: "keyDown", text: ch, key: ch, unmodifiedText: ch });
      await this.send("Input.dispatchKeyEvent", { type: "keyUp", key: ch });
      await sleep(1000 / cps * (0.6 + Math.random() * 0.8));
    }
  }
  async key(key, code, keyCode) {
    await this.send("Input.dispatchKeyEvent", { type: "rawKeyDown", key, code, windowsVirtualKeyCode: keyCode });
    await this.send("Input.dispatchKeyEvent", { type: "keyUp", key, code, windowsVirtualKeyCode: keyCode });
  }
  async scroll(dy, ms = 900) {
    const steps = Math.max(6, Math.round(ms / 30)); let done = 0;
    for (let i = 1; i <= steps; i++) {
      const u = i / steps, e = u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
      const target = Math.round(dy * e), d = target - done; done = target;
      if (d) await this.send("Input.dispatchMouseEvent", { type: "mouseWheel", x: this.mx, y: this.my, deltaX: 0, deltaY: d });
      await sleep(ms / steps);
    }
  }
  async shot(file) { const r = await this.send("Page.captureScreenshot", { format: "png" }); fs.writeFileSync(file, Buffer.from(r.data, "base64")); }
  async close() { try { await this.send("Browser.close"); } catch {} this.proc.kill(); }
}
