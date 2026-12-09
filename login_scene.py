import streamlit as st

_CSS = """<style>
.it-scene{margin-top:26px;display:grid;gap:14px}
.it-net{width:100%;height:auto;max-height:180px}
.it-link{stroke:#38bdf8;stroke-width:1.4;stroke-dasharray:4 6;opacity:.75;animation:it-flow 1.4s linear infinite}
.it-node{fill:#0c2340;stroke:#22d3ee;stroke-width:1.5}
.it-core{fill:#12345f;stroke:#38bdf8;stroke-width:2}
.it-ring{fill:none;stroke:#22d3ee;stroke-width:1.2;transform-box:fill-box;transform-origin:center;animation:it-ping 2.4s ease-out infinite}
.it-ring.d2{animation-delay:1.2s}
.it-lbl{fill:#bfdbfe;font-size:9px;font-family:ui-monospace,Consolas,monospace;text-anchor:middle}
.it-ico{font-size:13px;text-anchor:middle;dominant-baseline:central}
.it-hub{fill:#e0f2fe;font-size:12px;font-weight:700;font-family:ui-monospace,Consolas,monospace;text-anchor:middle;dominant-baseline:central}
.it-term{background:rgba(2,6,23,.72);border:1px solid rgba(56,189,248,.18);border-radius:12px;padding:10px 14px 12px;font-family:ui-monospace,Consolas,monospace;font-size:.8rem;color:#86efac}
.it-term-bar{display:flex;gap:6px;align-items:center;margin-bottom:8px;color:#64748b;font-size:.72rem}
.it-term-bar i{width:8px;height:8px;border-radius:50%;background:#ef4444;display:inline-block}
.it-term-bar i:nth-child(2){background:#f59e0b}
.it-term-bar i:nth-child(3){background:#22c55e}
.it-term-bar span{margin-left:6px}
.it-line{white-space:nowrap;overflow:hidden;width:0;line-height:1.7;animation:it-type 12s steps(40) infinite}
.it-line.l2{animation-delay:1.5s}
.it-line.l3{animation-delay:3s}
.it-line.l4{animation-delay:4.5s}
.it-leds{display:flex;gap:16px;flex-wrap:wrap;font-family:ui-monospace,Consolas,monospace;font-size:.74rem;color:#cbd5e1}
.it-led b{display:inline-block;width:8px;height:8px;border-radius:50%;background:#22c55e;margin-right:6px;box-shadow:0 0 8px #22c55e;animation:it-blink 1.8s ease-in-out infinite}
.it-led:nth-child(2) b{animation-delay:.4s}
.it-led:nth-child(3) b{animation-delay:.8s}
.it-led:nth-child(4) b{animation-delay:1.2s}
@keyframes it-flow{to{stroke-dashoffset:-20}}
@keyframes it-ping{0%{transform:scale(1);opacity:.8}100%{transform:scale(2.4);opacity:0}}
@keyframes it-type{0%{width:0}12%{width:100%}88%{width:100%}100%{width:0}}
@keyframes it-blink{0%,100%{opacity:1}50%{opacity:.25}}
@media (prefers-reduced-motion: reduce){.it-link,.it-ring,.it-led b{animation:none}.it-line{animation:none;width:100%}}
</style>"""


def _build_scene():
    nodes = [(50, 30, "💻", "Laptops"), (50, 120, "🖨️", "Printers"),
             (310, 30, "📹", "CCTV"), (310, 120, "💾", "NAS")]
    links = "".join(
        f'<line class="it-link" x1="180" y1="80" x2="{x}" y2="{y}"/>' for x, y, _, _ in nodes)
    pts = "".join(
        f'<circle class="it-node" cx="{x}" cy="{y}" r="15"/>'
        f'<text class="it-ico" x="{x}" y="{y}">{ico}</text>'
        f'<text class="it-lbl" x="{x}" y="{y + 28}">{lbl}</text>'
        for x, y, ico, lbl in nodes)
    svg = ('<svg class="it-net" viewBox="0 0 360 170" xmlns="http://www.w3.org/2000/svg">'
           + links
           + '<circle class="it-ring" cx="180" cy="80" r="22"/>'
           + '<circle class="it-ring d2" cx="180" cy="80" r="22"/>'
           + '<circle class="it-core" cx="180" cy="80" r="22"/>'
           + '<text class="it-hub" x="180" y="80">IT</text>'
           + pts + '</svg>')
    term = ('<div class="it-term"><div class="it-term-bar"><i></i><i></i><i></i>'
            '<span>vega-it-ops ~ monitor</span></div>'
            '<div class="it-line l1">$ ping nas-hri ........ reply 2ms</div>'
            '<div class="it-line l2">$ backup --check vega ........ OK</div>'
            '<div class="it-line l3">$ ticket --assign ........ done</div>'
            '<div class="it-line l4">$ cctv --scan ........ 0 offline</div></div>')
    leds = ('<div class="it-leds">'
            + "".join(f'<span class="it-led"><b></b>{n}</span>' for n in ["HRI", "Vega", "Sery", "Rise"])
            + '</div>')
    return '<div class="it-scene">' + svg + term + leds + '</div>'


IT_LOGIN_SCENE = _build_scene()


def inject_login_scene_css():
    st.markdown(_CSS, unsafe_allow_html=True)
