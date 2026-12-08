"""Car Radio desktop widget: a small icon that stays on top of other windows.
Hover to peek at the radio, click to open it, drag the icon to move it.

Setup (Windows):   py -m pip install pywebview
Run:               double-click this file, or: pythonw car_radio.pyw
"""
import webview

SITE = "https://tunglinn.github.io/car-radio/"  # live site: station changes show up without touching this file

# Runs in the page. Sizes are in CSS pixels, which pywebview also uses for move/resize.
JS = r"""
(function () {
  if (window.crw) return; window.crw = true;
  const ICON = 64, W = 660, api = pywebview.api;
  const css = document.createElement("style");
  css.textContent = `
    html, body { background: #1c1c1c !important; }
    .unit { position: fixed; left: 0; top: 0; width: 660px !important; border-radius: 0; box-shadow: none; }
    .hint { display: none; }
    [data-crw=icon] .unit, [data-crw=icon] #crw-pin, #crw-icon, #crw-power { visibility: hidden; }
    [data-crw=icon] #crw-icon, [data-crw=icon] #crw-power { visibility: visible; }
    #crw-icon { position: fixed; inset: 0; width: 100vw; height: 100vh; cursor: pointer; }
    #crw-power { position: fixed; right: 3px; bottom: 3px; width: 22px; height: 22px; padding: 0; border: 0; border-radius: 50%;
      display: grid; place-items: center; background: #000c; color: #999; cursor: pointer; }
    html:has(#pwr.on) #crw-power { color: #ffb347; filter: drop-shadow(0 0 3px #ff9d1f); } /* lit when the radio is on */
    #crw-pin { position: fixed; top: 3px; right: 6px; z-index: 1; padding: 0 6px; border: 0; background: none; color: #999; font-size: 13px; cursor: pointer; }
    #crw-pin:hover { color: #ffb347; }
    [data-crw=peek] #crw-pin::after { content: "⤢"; }
    [data-crw=open] #crw-pin::after { content: "–"; }`;
  const icon = document.createElement("img"); icon.id = "crw-icon"; icon.src = "icon-192.png"; icon.draggable = false; icon.title = "Car Radio";
  const pin = document.createElement("button"); pin.id = "crw-pin";
  // Power button on the icon: presses the radio's own power button, so it plays without opening.
  const power = document.createElement("button"); power.id = "crw-power"; power.title = "Power";
  power.append(document.getElementById("pwr").querySelector("svg").cloneNode(true));
  power.onclick = () => document.getElementById("pwr").click();
  document.head.append(css); document.body.append(icon, power, pin);
  const unit = document.querySelector(".unit"), root = document.documentElement;

  // Icon position is remembered between runs; first run puts it near the bottom-right corner.
  let pos = JSON.parse(localStorage.getItem("crw-pos") || "null") ||
    { x: screen.availLeft + screen.availWidth - ICON - 24, y: screen.availTop + screen.availHeight - ICON - 24 };
  let mode, dwell, leave, H = 218; // radio height; only measured at full width, since narrow windows get the phone layout

  // The radio grows away from the nearest screen edges so it stays on screen.
  function place() {
    if (mode === "icon") return api.place(pos.x, pos.y, ICON, ICON);
    const h = innerWidth >= W ? (H = unit.offsetHeight) : H, sx = screen.availLeft, sy = screen.availTop, sw = screen.availWidth, sh = screen.availHeight;
    let x = pos.x + ICON / 2 > sx + sw / 2 ? pos.x + ICON - W : pos.x;
    let y = pos.y + ICON / 2 > sy + sh / 2 ? pos.y + ICON - h : pos.y;
    x = Math.min(Math.max(x, sx), sx + sw - W);
    y = Math.min(Math.max(y, sy), sy + sh - h);
    api.place(x, y, W, h);
  }
  function set(m) { mode = m; root.dataset.crw = m; place(); }

  pin.onclick = () => set(mode === "open" ? "icon" : "open");

  // Press and move = drag the icon; press and release in place = open.
  icon.onpointerdown = (e) => {
    clearTimeout(dwell);
    icon.setPointerCapture(e.pointerId);
    const dx = e.screenX - window.screenX, dy = e.screenY - window.screenY;
    let moved = false;
    icon.onpointermove = (m) => {
      if (Math.abs(m.screenX - e.screenX) + Math.abs(m.screenY - e.screenY) > 4) moved = true;
      if (moved) { pos = { x: m.screenX - dx, y: m.screenY - dy }; api.place(pos.x, pos.y, ICON, ICON); }
    };
    icon.onpointerup = () => {
      icon.onpointermove = icon.onpointerup = null;
      if (!moved) return set("open");
      // keep the icon fully on screen, so the radio that grows from it always covers it
      pos = { x: Math.min(Math.max(pos.x, screen.availLeft), screen.availLeft + screen.availWidth - ICON),
              y: Math.min(Math.max(pos.y, screen.availTop), screen.availTop + screen.availHeight - ICON) };
      localStorage.setItem("crw-pos", JSON.stringify(pos)); place();
    };
  };

  // Rest on the icon to peek; leave the peek to collapse. The delays stop it flickering.
  // Peek starts from the icon image only, so hovering the power button doesn't open the radio.
  icon.addEventListener("mouseenter", () => { if (mode === "icon") dwell = setTimeout(() => set("peek"), 400); });
  icon.addEventListener("mouseleave", () => clearTimeout(dwell));
  root.addEventListener("mouseenter", () => clearTimeout(leave));
  root.addEventListener("mouseleave", () => { clearTimeout(dwell); if (mode === "peek") leave = setTimeout(() => set("icon"), 500); });

  // Refit when the radio's height changes (its layout changes with the window size).
  new ResizeObserver(() => { if (mode !== "icon") place(); }).observe(unit);
  set("icon");
  api.show();
})();
"""


class Api:
    def place(self, x, y, w, h):
        window.resize(round(w), round(h))
        window.move(round(x), round(y))

    def show(self):
        window.show()


def inject():
    # The Python API may not be attached yet when the page finishes loading.
    window.evaluate_js("(function go() { if (window.pywebview && pywebview.api && pywebview.api.place) {" + JS +
                       "} else window.addEventListener('pywebviewready', go, { once: true }); })()")


window = webview.create_window("Car Radio", SITE, js_api=Api(), width=64, height=64, frameless=True,
                               min_size=(64, 64), easy_drag=False,  # defaults (200x100, drag-anywhere) break the icon and the knobs
                               on_top=True, resizable=False, hidden=True, background_color="#1c1c1c")
window.events.loaded += inject
webview.start(private_mode=False)  # private_mode=False keeps the icon position and presets between runs
