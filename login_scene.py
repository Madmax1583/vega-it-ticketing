import streamlit as st

_CSS = """<style>
div[data-testid="stHorizontalBlock"]:has(.v-left){align-items:center}
div[data-testid="stColumn"]:has(.v-right) > div,div[data-testid="column"]:has(.v-right) > div{background:linear-gradient(180deg,rgba(16,24,39,.88),rgba(17,24,39,.74));border:1px solid rgba(56,189,248,.16);border-radius:24px;padding:32px 30px 26px 30px;box-shadow:0 24px 60px rgba(0,0,0,.28);backdrop-filter:blur(10px)}
div[data-testid="column"] .stContainer:has(input){margin-top:0 !important}
.v-left{position:relative;overflow:hidden;min-height:80vh;box-sizing:border-box;border-radius:28px;padding:40px 38px;display:flex;flex-direction:column;gap:22px;background:radial-gradient(circle at 10% 12%,rgba(34,211,238,.20),transparent 22%),radial-gradient(circle at 78% 22%,rgba(59,130,246,.16),transparent 26%),radial-gradient(circle at 64% 86%,rgba(239,68,68,.14),transparent 22%),linear-gradient(160deg,#0b223d 0%,#0c1c33 48%,#0f1a2b 100%);border:1px solid rgba(148,163,184,.14);box-shadow:0 28px 64px rgba(0,0,0,.30);animation:it-rise .7s cubic-bezier(.2,.7,.2,1) backwards}
.v-left > *{position:relative;z-index:1}
.v-left > .it-scene{position:static;z-index:auto}
.v-accent{width:72px;height:4px;border-radius:999px;background:linear-gradient(90deg,#22d3ee 0%,#3b82f6 55%,#ef4444 100%);background-size:200% 100%;animation:it-shimmer 3s linear infinite;margin-bottom:1.2rem}
.v-mini{color:#8fb7ff;font-size:.88rem;font-weight:600;letter-spacing:.06em;text-transform:uppercase;margin-bottom:.6rem}
.v-h1{font-size:2.2rem;font-weight:750;color:#fff;margin-bottom:.35rem}
.v-sub{color:#d1d5db;font-size:1rem;line-height:1.6;margin-bottom:1rem}
.v-support{margin-top:14px;color:#cbd5e1;font-size:.92rem}
.v-link{color:#7dd3fc;font-weight:600}
.v-footer{margin-top:1.2rem;display:flex;gap:14px;flex-wrap:wrap;font-size:.84rem;color:#94a3b8}
.it-scene{display:grid;gap:16px;margin-top:6px}
.it-scene > *{min-width:0}
.v-grid{position:absolute;inset:0;z-index:0;pointer-events:none;background-image:linear-gradient(rgba(56,189,248,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(56,189,248,.07) 1px,transparent 1px);background-size:34px 34px;-webkit-mask-image:radial-gradient(ellipse at 60% 65%,#000 15%,transparent 75%);mask-image:radial-gradient(ellipse at 60% 65%,#000 15%,transparent 75%);animation:it-grid 6s linear infinite}
.v-scan{position:absolute;left:0;right:0;top:-90px;height:90px;z-index:0;pointer-events:none;background:linear-gradient(180deg,transparent,rgba(56,189,248,.10),transparent);animation:it-sweep 7s linear infinite}
.v-bin{position:absolute;bottom:-24px;z-index:0;pointer-events:none;font-family:ui-monospace,Consolas,monospace;font-size:.72rem;letter-spacing:.12em;color:#38bdf8;opacity:0;animation:it-rise-bits 12s linear infinite}
.it-cap{display:flex;align-items:center;gap:8px;font-family:ui-monospace,Consolas,monospace;font-size:.72rem;letter-spacing:.1em;text-transform:uppercase;color:#7dd3fc;position:relative;z-index:1}
.it-cap i{width:7px;height:7px;border-radius:50%;background:#22d3ee;box-shadow:0 0 10px #22d3ee;animation:it-blink 1.6s ease-in-out infinite}
.it-net{width:100%;height:auto;max-height:270px;position:relative;z-index:1}
.it-link{stroke:#38bdf8;stroke-width:1.2;stroke-dasharray:4 6;opacity:.45;animation:it-flow 1.6s linear infinite}
.it-pkt{stroke:#e0f2fe;stroke-width:2.4;stroke-linecap:round;stroke-dasharray:1.5 58.5;animation:it-pkt 2.4s linear infinite;filter:drop-shadow(0 0 3px #38bdf8)}
.it-orbit{fill:none;stroke:rgba(56,189,248,.35);stroke-width:1;stroke-dasharray:3 7;transform-box:fill-box;transform-origin:center;animation:it-spin 26s linear infinite}
.it-node{fill:#0c2340;stroke:#22d3ee;stroke-width:1.5}
.it-halo{fill:rgba(34,211,238,.08);stroke:none;transform-box:fill-box;transform-origin:center;animation:it-halo 3s ease-in-out infinite}
.it-core{fill:#12345f;stroke:#38bdf8;stroke-width:2}
.it-ring{fill:none;stroke:#22d3ee;stroke-width:1.2;transform-box:fill-box;transform-origin:center;animation:it-ping 2.6s ease-out infinite}
.it-ring.d2{animation-delay:1.3s}
.it-lbl{fill:#bfdbfe;font-size:9px;font-family:ui-monospace,Consolas,monospace;text-anchor:middle}
.it-ico{font-size:14px;text-anchor:middle;dominant-baseline:central}
.it-hub{fill:#e0f2fe;font-size:13px;font-weight:700;font-family:ui-monospace,Consolas,monospace;text-anchor:middle;dominant-baseline:central}
.it-chips{display:flex;flex-wrap:wrap;gap:8px;position:relative;z-index:1}
.it-chip{padding:5px 12px;border-radius:999px;border:1px solid rgba(56,189,248,.25);background:rgba(14,165,233,.08);color:#bfdbfe;font-size:.74rem;font-weight:600;animation:it-chip 4.8s ease-in-out infinite}
.it-chip:nth-child(2){animation-delay:.8s}
.it-chip:nth-child(3){animation-delay:1.6s}
.it-chip:nth-child(4){animation-delay:2.4s}
.it-chip:nth-child(5){animation-delay:3.2s}
.it-chip:nth-child(6){animation-delay:4s}
.it-bottom{display:grid;grid-template-columns:1.35fr 1fr;gap:14px;position:relative;z-index:1}
.it-bottom > *{min-width:0}
.it-term{background:rgba(2,6,23,.74);border:1px solid rgba(56,189,248,.18);border-radius:12px;padding:10px 14px 12px;font-family:ui-monospace,Consolas,monospace;font-size:.78rem;color:#86efac}
.it-term-bar{display:flex;gap:6px;align-items:center;margin-bottom:8px;color:#64748b;font-size:.72rem}
.it-term-bar i{width:8px;height:8px;border-radius:50%;background:#ef4444;display:inline-block}
.it-term-bar i:nth-child(2){background:#f59e0b}
.it-term-bar i:nth-child(3){background:#22c55e}
.it-term-bar span{margin-left:6px}
.it-line{white-space:nowrap;overflow:hidden;width:0;line-height:1.75;animation:it-type 14s steps(40) infinite}
.it-line.l2{animation-delay:1.2s}
.it-line.l3{animation-delay:2.4s}
.it-line.l4{animation-delay:3.6s}
.it-line.l5{animation-delay:4.8s}
.it-rack{background:rgba(2,6,23,.74);border:1px solid rgba(56,189,248,.18);border-radius:12px;padding:10px 12px;font-family:ui-monospace,Consolas,monospace;font-size:.74rem;color:#cbd5e1}
.it-rack-head{display:flex;align-items:center;gap:8px;color:#86efac;margin-bottom:8px}
.it-rack-head i{width:7px;height:7px;border-radius:50%;background:#22c55e;box-shadow:0 0 8px #22c55e;animation:it-blink 1.4s ease-in-out infinite}
.it-unit{display:grid;grid-template-columns:42px 42px 1fr;align-items:center;gap:8px;padding:6px 8px;margin-bottom:6px;border:1px solid rgba(56,189,248,.14);border-radius:6px;background:linear-gradient(180deg,#0b1220,#0f1a2b)}
.it-ul b{display:inline-block;width:6px;height:6px;border-radius:50%;background:#22c55e;margin-right:3px;box-shadow:0 0 6px #22c55e;animation:it-blink 1.2s ease-in-out infinite}
.it-ul b:nth-child(2){animation-delay:.3s}
.it-ul b:nth-child(3){animation-delay:.6s}
.it-ub{height:4px;background:rgba(148,163,184,.15);border-radius:3px;overflow:hidden}
.it-ub em{display:block;height:100%;background:linear-gradient(90deg,#22c55e,#38bdf8);transform-origin:left;animation:it-load 3.2s ease-in-out infinite}
.it-unit:nth-child(3) em{animation-delay:.6s}
.it-unit:nth-child(4) em{animation-delay:1.2s}
.it-unit:nth-child(5) em{animation-delay:1.8s}
@keyframes it-rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes it-shimmer{0%{background-position:0% 0}100%{background-position:200% 0}}
@keyframes it-grid{to{background-position:34px 34px,34px 34px}}
@keyframes it-sweep{from{transform:translateY(0)}to{transform:translateY(110vh)}}
@keyframes it-rise-bits{0%{transform:translateY(0);opacity:0}10%{opacity:.28}85%{opacity:.28}100%{transform:translateY(-95vh);opacity:0}}
@keyframes it-flow{to{stroke-dashoffset:-20}}
@keyframes it-pkt{to{stroke-dashoffset:-60}}
@keyframes it-spin{to{transform:rotate(360deg)}}
@keyframes it-halo{0%,100%{transform:scale(1);opacity:.7}50%{transform:scale(1.25);opacity:1}}
@keyframes it-ping{0%{transform:scale(1);opacity:.8}100%{transform:scale(2.4);opacity:0}}
@keyframes it-type{0%{width:0}10%{width:100%}88%{width:100%}100%{width:0}}
@keyframes it-blink{0%,100%{opacity:1}50%{opacity:.25}}
@keyframes it-load{0%,100%{transform:scaleX(.15)}50%{transform:scaleX(.92)}}
@keyframes it-chip{0%,100%{box-shadow:none;border-color:rgba(56,189,248,.25)}50%{box-shadow:0 0 14px rgba(56,189,248,.35);border-color:rgba(56,189,248,.6)}}
@media (max-width:900px){.it-bottom{grid-template-columns:1fr}.v-left{min-height:auto;padding:26px 22px}}
@media (prefers-reduced-motion: reduce){.v-left,.v-grid,.v-scan,.v-bin,.it-link,.it-pkt,.it-orbit,.it-halo,.it-ring,.it-chip,.it-ul b,.it-ub em,.it-cap i,.it-rack-head i,.v-accent{animation:none}.it-line{animation:none;width:100%}}
.v-left{height:calc(100vh - 6rem);min-height:520px;padding:26px 32px;gap:12px}
.v-left .login-title-sub{margin-top:8px}
.v-left .login-brand-lockup{margin-bottom:8px}
.v-left .login-brand-lockup img{margin-bottom:6px}
.it-scene{flex:1 1 auto;min-height:0;grid-template-rows:auto minmax(0,1fr) auto auto;gap:12px;margin-top:0}
.it-net{height:100%;max-height:none}
.it-term{padding:8px 12px 10px;font-size:.74rem}
.it-line{line-height:1.55}
.it-rack{padding:8px 12px}
.it-rack-head{margin-bottom:6px}
.it-unit{padding:4px 8px;margin-bottom:4px}
.it-chip{padding:4px 10px;font-size:.7rem}
@media (max-height:760px){.it-chips{display:none}}
@media (max-height:640px){.it-bottom{display:none}}
@media (max-width:900px){.v-left{height:auto;min-height:0}.it-scene{grid-template-rows:none}.it-net{height:auto;max-height:260px}}
</style>"""


def _bits(n, seed):
    out, x = [], seed
    for _ in range(n):
        x = (x * 1103515245 + 12345) & 0x7FFFFFFF
        out.append("1" if (x >> 16) & 1 else "0")
    return "".join(out)


def _deco():
    lefts = [4, 11, 19, 27, 35, 43, 51, 58, 66, 73, 81, 88, 94, 31, 62, 47]
    bins = "".join(
        f'<span class="v-bin" style="left:{lf}%;animation-duration:{9 + (i * 7) % 8}s;'
        f'animation-delay:-{(i * 3) % 12}s">{_bits(6 + i % 5, i + 3)}</span>'
        for i, lf in enumerate(lefts))
    return '<div class="v-grid"></div><div class="v-scan"></div>' + bins


def _map():
    hub = (210, 116)
    nodes = [(50, 36, "💻", "Laptops"), (50, 116, "🖨️", "Printers"), (50, 196, "📹", "CCTV"),
             (370, 36, "💾", "NAS"), (370, 116, "✉️", "Email"), (370, 196, "☎️", "Telephony"),
             (210, 22, "🧩", "SAP"), (210, 206, "📶", "Network")]
    links = "".join(
        f'<line class="it-link" x1="{hub[0]}" y1="{hub[1]}" x2="{x}" y2="{y}"/>'
        f'<line class="it-pkt" style="animation-delay:-{(i * 0.3):.1f}s" '
        f'x1="{hub[0]}" y1="{hub[1]}" x2="{x}" y2="{y}"/>'
        for i, (x, y, _, _) in enumerate(nodes))
    pts = "".join(
        f'<circle class="it-halo" cx="{x}" cy="{y}" r="22" style="animation-delay:-{i * 0.4:.1f}s"/>'
        f'<circle class="it-node" cx="{x}" cy="{y}" r="16"/>'
        f'<text class="it-ico" x="{x}" y="{y}">{ico}</text>'
        f'<text class="it-lbl" x="{x}" y="{y + 28}">{lbl}</text>'
        for i, (x, y, ico, lbl) in enumerate(nodes))
    return ('<svg class="it-net" viewBox="0 0 420 240" xmlns="http://www.w3.org/2000/svg">'
            + links
            + f'<circle class="it-orbit" cx="{hub[0]}" cy="{hub[1]}" r="62"/>'
            + f'<circle class="it-ring" cx="{hub[0]}" cy="{hub[1]}" r="26"/>'
            + f'<circle class="it-ring d2" cx="{hub[0]}" cy="{hub[1]}" r="26"/>'
            + f'<circle class="it-core" cx="{hub[0]}" cy="{hub[1]}" r="26"/>'
            + f'<text class="it-hub" x="{hub[0]}" y="{hub[1]}">IT</text>'
            + pts + '</svg>')


def _build_scene():
    cap = '<div class="it-cap"><i></i>Infrastructure topology</div>'
    chips = '<div class="it-chips">' + "".join(
        f'<span class="it-chip">{c}</span>'
        for c in ["Ticketing", "NAS Monitoring", "SLA Tracking", "Reports", "Asset Health", "Vendor Follow-ups"]
    ) + '</div>'
    term = ('<div class="it-term"><div class="it-term-bar"><i></i><i></i><i></i>'
            '<span>vega-it-ops ~ monitor</span></div>'
            '<div class="it-line l1">$ ping nas-hri ...... reply 2ms</div>'
            '<div class="it-line l2">$ backup --check vega ...... OK</div>'
            '<div class="it-line l3">$ ticket --assign ...... done</div>'
            '<div class="it-line l4">$ cctv --scan ...... 0 offline</div>'
            '<div class="it-line l5">$ sla --report ...... generated</div></div>')
    units = "".join(
        f'<div class="it-unit"><span>{n}</span><span class="it-ul"><b></b><b></b><b></b></span>'
        f'<span class="it-ub"><em></em></span></div>'
        for n in ["HRI", "Vega", "Sery", "Rise"])
    rack = '<div class="it-rack"><div class="it-rack-head"><i></i>Monitoring active</div>' + units + '</div>'
    return ('<div class="it-scene">' + _deco() + cap + _map() + chips
            + '<div class="it-bottom">' + term + rack + '</div></div>')


IT_LOGIN_SCENE = _build_scene()


def inject_login_scene_css():
    st.markdown(_CSS, unsafe_allow_html=True)
