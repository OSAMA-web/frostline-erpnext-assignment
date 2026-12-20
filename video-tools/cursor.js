(() => {
  const mk = () => {
    if (document.getElementById("__rec_cursor")) return;
    const c = document.createElement("div");
    c.id = "__rec_cursor";
    c.innerHTML = '<svg width="26" height="30" viewBox="0 0 26 30"><path d="M3 2 L3 24 L8.6 18.8 L12.4 27.4 L16.2 25.8 L12.4 17.4 L20 17.4 Z" fill="#000" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/></svg>';
    Object.assign(c.style, { position: "fixed", left: "0", top: "0", zIndex: "2147483647", pointerEvents: "none", transform: "translate(-3px,-2px)", filter: "drop-shadow(0 1px 1.5px rgba(0,0,0,.35))", willChange: "left, top" });
    document.documentElement.appendChild(c);
    const p = JSON.parse(sessionStorage.getItem("__rec_pos") || "[800,470]");
    c.style.left = p[0] + "px"; c.style.top = p[1] + "px";
    addEventListener("mousemove", e => { c.style.left = e.clientX + "px"; c.style.top = e.clientY + "px"; sessionStorage.setItem("__rec_pos", JSON.stringify([e.clientX, e.clientY])); }, true);
    addEventListener("mousedown", e => {
      const r = document.createElement("div");
      Object.assign(r.style, { position: "fixed", left: e.clientX - 18 + "px", top: e.clientY - 18 + "px", width: "36px", height: "36px", borderRadius: "50%", background: "rgba(0,113,227,.28)", zIndex: "2147483646", pointerEvents: "none", transform: "scale(.3)", transition: "transform .35s ease-out, opacity .45s ease-out" });
      document.documentElement.appendChild(r);
      requestAnimationFrame(() => { r.style.transform = "scale(1.2)"; r.style.opacity = "0"; });
      setTimeout(() => r.remove(), 600);
    }, true);
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mk); else mk();
})();
