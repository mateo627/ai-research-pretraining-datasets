#!/usr/bin/env python3
"""Build the 1600x1120 executive SVG dashboard. All data comes from dash_data.load_all() (read-only)."""
import datetime as dt
import html
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dash_data as DD  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "dashboard.svg"
W, H = 1600, 1120


# ---------------------------------------------------------------- font metrics (DejaVu Sans = widest fallback)
class Font:
    def __init__(self, path):
        b = open(path, "rb").read()
        num = struct.unpack(">H", b[4:6])[0]
        t = {}
        for i in range(num):
            tag, _, off, ln = struct.unpack(">4sIII", b[12 + 16 * i:28 + 16 * i])
            t[tag.decode("latin1")] = off
        self.upm = struct.unpack(">H", b[t["head"] + 18:t["head"] + 20])[0]
        nhm = struct.unpack(">H", b[t["hhea"] + 34:t["hhea"] + 36])[0]
        hm = t["hmtx"]
        self.adv = [struct.unpack(">H", b[hm + 4 * i:hm + 4 * i + 2])[0] for i in range(nhm)]
        cm = t["cmap"]
        n = struct.unpack(">H", b[cm + 2:cm + 4])[0]
        subs = {}
        for i in range(n):
            pid, eid, off = struct.unpack(">HHI", b[cm + 4 + 8 * i:cm + 12 + 8 * i])
            subs[(pid, eid)] = cm + off
        self.cmap = {}
        o = subs[(3, 1)]
        segx2 = struct.unpack(">H", b[o + 6:o + 8])[0]
        seg = segx2 // 2
        ends = struct.unpack(f">{seg}H", b[o + 14:o + 14 + segx2])
        starts = struct.unpack(f">{seg}H", b[o + 16 + segx2:o + 16 + 2 * segx2])
        deltas = struct.unpack(f">{seg}h", b[o + 16 + 2 * segx2:o + 16 + 3 * segx2])
        rp = o + 16 + 3 * segx2
        roffs = struct.unpack(f">{seg}H", b[rp:rp + segx2])
        for i in range(seg):
            for c in range(starts[i], ends[i] + 1):
                if c == 0xFFFF:
                    continue
                if roffs[i] == 0:
                    g = (c + deltas[i]) & 0xFFFF
                else:
                    a = rp + 2 * i + roffs[i] + 2 * (c - starts[i])
                    g = struct.unpack(">H", b[a:a + 2])[0]
                    if g:
                        g = (g + deltas[i]) & 0xFFFF
                self.cmap[c] = g

    def width(self, s, size):
        tot = 0
        for ch in s:
            g = self.cmap.get(ord(ch))
            if not g:
                raise ValueError(f"glyph missing in DejaVu: {ch!r} (U+{ord(ch):04X}) in {s!r}")
            tot += self.adv[min(g, len(self.adv) - 1)]
        return tot * size / self.upm


FR = Font("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
FB = Font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")

# ---------------------------------------------------------------- tokens
C = dict(
    page="#f4f4f1", surface="#ffffff", ink="#191919", ink2="#5f5f5f", ink3="#8a8a8a",
    grid="#ececec", axis="#c2c2c2", ring="#e3e3df",
    blue="#257de0", blue_d="#1b64be", blue_l="#9dc8f7",
    orange="#f47230", orange_d="#c4561f", orange_l="#f9b48f",
    violet="#6a4ce2", aqua="#00b894", red="#ec4647", base="#a3a3a3",
    warn="#fbb315", warn_bg="#fff4d6", warn_ink="#6b4a00", good="#006c10", good_bg="#e7f5e9",
    band="#f3f1fb",
)
FONT = "Inter, 'Segoe UI', 'Helvetica Neue', Arial, 'DejaVu Sans', sans-serif"

els = []
TEXTS = []  # (x0, y0, x1, y1, str, scope)
MARKS = []  # (x0, y0, x1, y1, name, scope)
SCOPES = {}


def esc(s):
    return html.escape(str(s), quote=True)


def fmt_attrs(a):
    return " ".join(f'{"xml:space" if k == "xml_space" else k.replace("_", "-")}="{esc(v)}"'
                    for k, v in a.items() if v is not None)


def text(x, y, s, size=12, bold=False, anchor="start", fill=None, scope=None, mono=False, title=None,
         allow_on_mark=False, **kw):
    f = FB if bold else FR
    w = f.width(s, size)
    x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
    TEXTS.append((x0, y - 0.80 * size, x0 + w, y + 0.22 * size, s, scope, allow_on_mark))
    a = dict(x=f"{x:.1f}", y=f"{y:.1f}", font_size=size, fill=fill or C["ink"])
    if bold:
        a["font_weight"] = "700"
    if anchor != "start":
        a["text_anchor"] = anchor
    if mono:
        a["style"] = "font-variant-numeric:tabular-nums"
    a.update(kw)
    inner = esc(s) if not title else f"<title>{esc(title)}</title>{esc(s)}"
    els.append(f"<text {fmt_attrs(a)}>{inner}</text>")
    return w


def rich(x, y, parts, size=12, anchor="start", scope=None):
    """parts = [(str, bold, fill)] laid out left to right on one baseline."""
    widths = [(FB if b else FR).width(s, size) for s, b, _ in parts]
    tot = sum(widths)
    cx = x - (tot if anchor == "end" else tot / 2 if anchor == "middle" else 0)
    for (s, b, fcol), w in zip(parts, widths):
        text(cx, y, s, size=size, bold=b, fill=fcol, scope=scope, xml_space="preserve")
        cx += w
    return tot


def rect(x, y, w, h, fill, scope=None, mark=True, name="", rx=0, title=None, **kw):
    a = dict(x=f"{x:.1f}", y=f"{y:.1f}", width=f"{max(w, 0):.1f}", height=f"{h:.1f}", fill=fill)
    if rx:
        a["rx"] = rx
    a.update(kw)
    if mark and w > 0:
        MARKS.append((x, y, x + w, y + h, name, scope))
    inner = f"<title>{esc(title)}</title>" if title else ""
    els.append(f"<rect {fmt_attrs(a)}>{inner}</rect>" if inner else f"<rect {fmt_attrs(a)}/>")


def line(x1, y1, x2, y2, stroke, sw=1, **kw):
    a = dict(x1=f"{x1:.1f}", y1=f"{y1:.1f}", x2=f"{x2:.1f}", y2=f"{y2:.1f}", stroke=stroke, stroke_width=sw)
    a.update(kw)
    els.append(f"<line {fmt_attrs(a)}/>")


def path(d, **kw):
    els.append(f'<path d="{d}" {fmt_attrs(kw)}/>')


def circle(cx, cy, r, fill, title=None, **kw):
    a = dict(cx=f"{cx:.1f}", cy=f"{cy:.1f}", r=r, fill=fill)
    a.update(kw)
    if title:
        els.append(f"<circle {fmt_attrs(a)}><title>{esc(title)}</title></circle>")
    else:
        els.append(f"<circle {fmt_attrs(a)}/>")


def pill(x, y, s, size, fg, bg, border=None, anchor="start", scope=None, bold=True, icon=None):
    """Rounded badge; (x,y) = left (or right if anchor=end) / vertical centre."""
    full = (icon + " " if icon else "") + s
    w = (FB if bold else FR).width(full, size) + 2 * 9
    h = size + 10
    x0 = x - w if anchor == "end" else x
    rect(x0, y - h / 2, w, h, bg, scope=scope, mark=False, rx=h / 2,
         stroke=border or "none", stroke_width=1 if border else 0)
    text(x0 + 9, y + size * 0.36, full, size=size, bold=bold, fill=fg, scope=scope)
    return x0, w


def panel(scope, x, y, w, h, letter, title, subtitle):
    SCOPES[scope] = (x, y, x + w, y + h)
    rect(x, y, w, h, C["surface"], mark=False, rx=14, stroke=C["ring"], stroke_width=1)
    rect(x + 24, y + 20, 24, 24, C["ink"], mark=False, rx=6)
    text(x + 36, y + 37, letter, size=14, bold=True, anchor="middle", fill="#ffffff", scope=scope)
    text(x + 58, y + 37, title, size=17, bold=True, scope=scope)
    text(x + 58, y + 57, subtitle, size=12, fill=C["ink2"], scope=scope)


def f_pct(v, d=1):
    return f"{v:.{d}f}%"


def sgn(v, d=1):
    s = f"{abs(v):.{d}f}"
    return ("+" if v > 0 else "−" if v < 0 else "±") + s


# ---------------------------------------------------------------- data
D = DD.load_all()
w1 = D["wave1"]["models"]
f2 = D["f02"]["models"]
mega = D["mega"]
last = mega["prog"][-1]
arms = D["arms"]
benches = D["benches"]
LEAN = D["wave1"]["lean"]
assert LEAN == D["f02"]["lean"]
NOW = dt.datetime.now(dt.timezone.utc)
MEGA_TS = dt.datetime.fromtimestamp(mega["mtime"], dt.timezone.utc)

# ---------------------------------------------------------------- canvas + header
SCOPES["page"] = (0, 0, W, H)
els.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="{C["page"]}"/>')
text(32, 34, f"RSI-LAB · F01 / F02-REC · SNAPSHOT {NOW:%Y-%m-%d %H:%M} UTC", size=11, bold=True,
     fill=C["ink2"], scope="page", letter_spacing="0")
text(32, 66, "Latest verified results", size=28, bold=True, scope="page")
text(32, 90, "Últimos resultados verificados · Qwen2.5-1.5B (F01) + Loop Transformer (F02-REC)", size=15,
     fill=C["ink2"], scope="page")
text(32, 110, "Every number is parsed at render time from on-disk JSON scorecards & logs (read-only) · "
              "Cada cifra se lee de disco", size=11, fill=C["ink3"], scope="page")

# KPI tiles
bpb_b = D["bpb"]["Base"]["val_sft_proof"]
bpb_best_m = min(DD.F01 + ["F01_SFT_3p5h"], key=lambda m: D["bpb"][m]["val_sft_proof"])
bpb_best = D["bpb"][bpb_best_m]["val_sft_proof"]
bpb_rel = (bpb_best - bpb_b) / bpb_b * 100
f01_best_all327 = max(v["solved"] for k, v in w1.items() if k != "Base")
f02_best_tag = max(f2, key=lambda k: f2[k]["solved"])
mf = {m: D["w15"][m]["minif2f_v2s_test"] for m in ["Base"] + DD.F01}
pn = {m: D["w15"][m]["proofnet_verified"] for m in ["Base"] + DD.F01}
mf_best_m = max(DD.F01, key=lambda m: mf[m]["observed_mixed_hit"])
pn_best_m = max(DD.F01, key=lambda m: pn[m]["observed_mixed_hit"])
LBL = {"F01_CPT_6h": "CPT 6h", "F01_SFT_3p5h": "SFT 3.5h", "F01_SFT_5p5h": "SFT 5.5h", "F01_SFT_CTRL": "SFT-CTRL",
       "Base": "Base"}
tiles = [
    ("LEAN all327 × k=16", f"{w1['Base']['solved']} → {f2[f02_best_tag]['solved']}",
     f"solved /327 · Base → F02 S-CTRL", f"F01 best {f01_best_all327} · F02 provisional"),
    (f"miniF2F-v2s × k={D['k_minif2f']}",
     f"{mf['Base']['observed_mixed_hit']} → {mf[mf_best_m]['observed_mixed_hit']}",
     f"solved /{mf['Base']['n']} · Base → {LBL[mf_best_m]}",
     f"ProofNet-Verified {pn['Base']['observed_mixed_hit']} → {pn[pn_best_m]['observed_mixed_hit']} /{pn['Base']['n']}"),
    ("BPB · val_sft_proof", f"{sgn(bpb_rel)}%",
     f"{bpb_b:.4f} → {bpb_best:.4f} ({LBL[bpb_best_m]})", "lower is better · menor es mejor"),
    ("EI1-MEGA solve rate", f_pct(last["pct"]),
     f"{last['solved']}/{last['checked']} checked · live",
     f"v1 harvest: {mega['v1_solved']}/{mega['v1_n']} ({100 * mega['v1_solved'] / mega['v1_n']:.1f}%)"),
]
TW, TG = 186, 10
tx = W - 32 - 4 * TW - 3 * TG
for i, (lab, val, c1, c2) in enumerate(tiles):
    x = tx + i * (TW + TG)
    sc = f"tile{i}"
    SCOPES[sc] = (x, 14, x + TW, 114)
    rect(x, 14, TW, 100, C["surface"], mark=False, rx=12, stroke=C["ring"], stroke_width=1)
    text(x + 14, 34, lab, size=10.5, bold=True, fill=C["ink2"], scope=sc)
    text(x + 14, 66, val, size=26, bold=True, scope=sc)
    text(x + 14, 86, c1, size=10, fill=C["ink2"], scope=sc)
    text(x + 14, 101, c2, size=10, fill=C["ink3"], scope=sc)

PX, PW, PH, GUT = 32, 762, 462, 12
PY1 = 126
PY2 = PY1 + PH + GUT

# ================================================================ PANEL A — Lean ladder
x0, y0 = PX, PY1
panel("A", x0, y0, PW, PH, "A", f"Lean {LEAN} theorem-proving ladder",
      "Escalera de demostración Lean · theorems solved, kernel-verified on CPU")
# legend (top right)
lx = x0 + PW - 24
leg = [("greedy@1", (C["blue_d"], C["orange_d"])), ("+ sampled (mixed@k)", (C["blue_l"], C["orange_l"]))]
wl = sum(FR.width(l, 11) + 50 for l, _ in leg) - 18
cx = lx - wl
for lab, cols in leg:
    rect(cx, y0 + 30, 11, 10, cols[0], mark=False, rx=2)
    rect(cx + 13, y0 + 30, 11, 10, cols[1], mark=False, rx=2)
    text(cx + 30, y0 + 39, lab, size=11, fill=C["ink2"], scope="A")
    cx += FR.width(lab, 11) + 50

# --- left block: all327
LX_LABEL = x0 + 186
LX_BAR = x0 + 194
UNIT = 10.0  # px per theorem, domain 0..20
DOM = 20
VX = LX_BAR + DOM * UNIT + 12
ry = y0 + 92
rich(x0 + 24, ry, [(f"all327 × k={w1['Base']['k']}", True, C["ink"]),
                   (f"   n = {w1['Base']['n']} · mixed@{w1['Base']['k']} · bars ± 95% Wilson CI", False, C["ink2"])],
     size=12.5, scope="A")
ry += 12
PITCH = 24
BH = 14


def ladder_row(y, label, solved, greedy, n, col_d, col_l, tag, outline=False, sub=None, note=None):
    text(LX_LABEL, y + BH - 3, label, size=12, anchor="end", scope="A",
         fill=C["ink"] if not outline else C["ink2"])
    if outline:
        rect(LX_BAR, y, solved * UNIT, BH, "none", scope="A", name=tag, rx=3, stroke=col_d, stroke_width=1.5,
             stroke_dasharray="4 3", title=f"{label}: {solved}/{n}")
    else:
        if greedy:
            rect(LX_BAR, y, greedy * UNIT, BH, col_d, scope="A", name=tag, rx=3,
                 title=f"{label}: greedy@1 = {greedy}")
        if solved - greedy > 0:
            rect(LX_BAR + greedy * UNIT + (1 if greedy else 0), y, (solved - greedy) * UNIT - (1 if greedy else 0),
                 BH, col_l, scope="A", name=tag, rx=3, title=f"{label}: mixed = {solved}/{n}")
    lo, hi = DD.wilson(solved, n)
    xl, xh = LX_BAR + lo * n * UNIT, LX_BAR + hi * n * UNIT
    line(xl, y + BH / 2, xh, y + BH / 2, C["ink"], 1, stroke_opacity="0.55")
    line(xh, y + BH / 2 - 4, xh, y + BH / 2 + 4, C["ink"], 1, stroke_opacity="0.55")
    if solved:
        line(xl, y + BH / 2 - 4, xl, y + BH / 2 + 4, C["ink"], 1, stroke_opacity="0.55")
    parts = [(f"{solved}", True, C["ink"]), (f" · {100 * solved / n:.2f}%", False, C["ink2"])]
    if note:
        parts.append((note, False, C["ink3"]))
    rich(VX, y + BH - 3, parts, size=11.5, scope="A")


# gridlines
grid_top = ry - 2
order1 = ["Base", "F01_CPT_6h", "F01_SFT_3p5h", "F01_SFT_5p5h", "F01_SFT_CTRL"]
rows_h = len(order1) * PITCH + 30 + 5 * PITCH
for t in range(0, DOM + 1, 5):
    gx = LX_BAR + t * UNIT
    line(gx, grid_top, gx, grid_top + rows_h, C["grid"] if t else C["axis"], 1)
    text(gx, grid_top + rows_h + 13, str(t), size=10, anchor="middle", fill=C["ink3"], scope="A")
text(LX_BAR + DOM * UNIT, grid_top + rows_h + 26, "theorems solved", size=10, anchor="end",
     fill=C["ink3"], scope="A")
for m in order1:
    v = w1[m]
    lab = "Base (Qwen2.5-1.5B)" if m == "Base" else f"F01 {LBL[m]}"
    ladder_row(ry, lab, v["solved"], v["greedy"], v["n"], C["blue_d"], C["blue_l"], m)
    ry += PITCH
# F02 group header
ry += 4
text(x0 + 24, ry + 12, "F02-REC · 600 s", size=12, bold=True, scope="A")
px_, pw_ = pill(x0 + 24 + FB.width("F02-REC · 600 s", 12) + 10, ry + 7.5, "PROVISIONAL DEV", 10,
                C["warn_ink"], C["warn_bg"], border=C["warn"], scope="A", icon="⚠")
text(px_ + pw_ + 8, ry + 12, f"verifier {D['f02']['verified']}/{D['f02']['expected']} arms done",
     size=10.5, fill=C["ink3"], scope="A")
ry += 26
f02_rows = [("F02_P3_600s_s_ctrl_R1", "S-CTRL · R=1 (no loop)"),
            ("F02_P3_600s_infiloop_R1", "infiloop · R=1"),
            ("F02_P3_600s_infiloop_R2", "infiloop · R=2"),
            ("F02_P3_600s_infiloop_R4", "infiloop · R=4")]
for tag, lab in f02_rows:
    v = f2[tag]
    rec = " ★ record" if tag == f02_best_tag else ""
    ladder_row(ry, lab, v["solved"], v["greedy"], v["n"], C["orange_d"], C["orange_l"], tag, note=rec)
    ry += PITCH
u = f2["F02_P3_600s_infiloop_R1"]["thms"] | f2["F02_P3_600s_infiloop_R2"]["thms"]
ladder_row(ry, "infiloop R1 ∪ R2", len(u), 0, 327, C["orange_d"], C["orange_l"], "union", outline=True,
           note=" · 2×16 samples")
ry += PITCH
# notes
NY = y0 + PH - 40
text(x0 + 24, NY, "Gaps of ≤ 3 theorems sit inside overlapping CIs (sampling noise) · "
                  "S-CTRL = no-loop control on SFT 5.5h (R=1, LoRA r8, 600 s)", size=10.5, fill=C["ink2"], scope="A")
text(x0 + 24, NY + 16, "Brechas ≤ 3 teoremas = ruido de muestreo · R1 ∪ R2 pools two depths (32 samples): "
                       "not like-for-like with k=16", size=10.5, fill=C["ink3"], scope="A")

# --- right block: miniF2F + ProofNet
RX_LABEL = x0 + 582
RX_BAR = x0 + 590
RUNIT = 4.0
RVX = x0 + PW - 24


def mini_block(y, title, sub, data):
    rich(RX_LABEL - 62, y, [(title, True, C["ink"]), (sub, False, C["ink2"])], size=12.5, scope="A")
    y += 12
    top = y - 2
    for m in ["Base"] + DD.F01:
        v = data[m]
        hit, g = v["observed_mixed_hit"], v["greedy_hit_at_1"]
        text(RX_LABEL, y + BH - 3, LBL[m], size=12, anchor="end", scope="A")
        g_eff = min(g, hit)
        if g_eff:
            rect(RX_BAR, y, g_eff * RUNIT, BH, C["blue_d"] if m != "Base" else "#6f6f6f", scope="A",
                 name=f"mf{m}", rx=3,
                 title=f"{title} {LBL[m]}: greedy@1 = {g}")
        if hit - g_eff > 0:
            rect(RX_BAR + g_eff * RUNIT + (1 if g_eff else 0), y, (hit - g_eff) * RUNIT - (1 if g_eff else 0), BH,
                 C["blue_l"] if m != "Base" else C["base"], scope="A", name=f"mf{m}", rx=3,
                 title=f"{title} {LBL[m]}: {hit}/{v['n']}")
        rich(RVX, y + BH - 3, [(f"{hit}", True, C["ink"]), (f" · g{g}", False, C["ink3"])], size=11.5,
             anchor="end", scope="A")
        y += PITCH
    line(RX_BAR, top, RX_BAR, y - PITCH + BH + 2, C["axis"], 1)
    return y


yb = y0 + 92
yb = mini_block(yb, f"miniF2F-v2s × k={D['k_minif2f']}", f"  n={mf['Base']['n']}", mf)
yb += 18
yb = mini_block(yb, f"ProofNet-Verified × k={D['k_proofnet']}", f"  n={pn['Base']['n']}", pn)
text(RX_LABEL - 62, yb + 4, "same scale · misma escala · g = greedy@1", size=10, fill=C["ink3"], scope="A")

# ================================================================ PANEL B — tornado
x0, y0 = PX + PW + GUT, PY1
panel("B", x0, y0, PW, PH, "B", "Cross-domain transfer & retention",
      "Transferencia y retención · Δ vs Base in pp, best of 3 F01 checkpoints per track")
cross = [b for b in benches if b["id"] not in ("minif2f", "proofnet")]
n_up = sum(1 for b in cross if b["delta"] > 0)
n_eq = sum(1 for b in cross if b["delta"] == 0)
n_dn = sum(1 for b in cross if b["delta"] < 0)
# summary strip (top right)
SW_ = 190
sx = x0 + PW - 24 - SW_
tot = len(cross)
segs = [(n_up, C["blue"], f"{n_up} ↑"), (n_eq, C["base"], f"{n_eq} ="), (n_dn, C["red"], f"{n_dn} ↓")]
cx = sx
for n_, col, lab in segs:
    wseg = SW_ * n_ / tot
    rect(cx, y0 + 24, wseg - 2, 8, col, mark=False, rx=2, title=f"{lab} of {tot} cross-domain tracks")
    cx += wseg
cx = sx
for n_, col, lab in segs:
    wseg = SW_ * n_ / tot
    text(cx + wseg / 2, y0 + 48, lab, size=11, bold=True, anchor="middle", scope="B")
    cx += wseg
text(x0 + PW - 24, y0 + 62, f"of {tot} cross-domain tracks", size=10, anchor="end", fill=C["ink3"], scope="B")

gains = sorted([b for b in cross if b["delta"] > 0], key=lambda b: -b["delta"])[:12]
losses = sorted([b for b in cross if b["delta"] < 0], key=lambda b: b["delta"])[:5][::-1]
BL_LABEL = x0 + 188
BL_L, BL_R = x0 + 198, x0 + 528
DMIN, DMAX = -12, 15
BU = (BL_R - BL_L) / (DMAX - DMIN)
ZX = BL_L + (-DMIN) * BU
BD_X = x0 + 588  # delta column (right aligned)
BV_X = x0 + 600  # base -> best column
CK = {"F01_CPT_6h": "CPT", "F01_SFT_5p5h": "SFT", "F01_SFT_CTRL": "CTRL"}
hy = y0 + 86
text(BL_LABEL, hy, "benchmark", size=10.5, anchor="end", fill=C["ink3"], scope="B")
for t in (-10, -5, 0, 5, 10, 15):
    text(ZX + t * BU, hy, ("+" if t > 0 else "−" if t < 0 else "") + str(abs(t)), size=10, anchor="middle",
         fill=C["ink3"], scope="B")
text(BD_X, hy, "Δ pp", size=10.5, anchor="end", fill=C["ink3"], scope="B")
text(BV_X, hy, "Base → best · ckpt", size=10.5, fill=C["ink3"], scope="B")
BP = 17.6
BBH = 12
ry = hy + 10
rows_top = ry
allrows = [("g", b) for b in gains] + [("sep", None)] + [("l", b) for b in losses]
for kind, b in allrows:
    if kind == "sep":
        line(x0 + 24, ry + 6, x0 + PW - 24, ry + 6, C["grid"], 1)
        text(x0 + 24, ry + 19, "Largest regressions · Mayores regresiones", size=10.5, bold=True,
             fill=C["ink2"], scope="B")
        ry += 26
        continue
    yc = ry + BP / 2
    text(BL_LABEL, yc + 4, b["label"], size=11.5, anchor="end", scope="B")
    d = b["delta"]
    tip = f"{b['label']}: Base {b['base']:.2f} → {CK[b['best_model']]} {b['best']:.2f} ({sgn(d, 2)} pp)"
    if d > 0:
        rect(ZX + 1, yc - BBH / 2, d * BU, BBH, C["blue"], scope="B", name=b["id"], rx=3, title=tip)
    else:
        clipped = d < DMIN
        dd = max(d, DMIN)
        rect(ZX - 1 + dd * BU, yc - BBH / 2, -dd * BU, BBH, C["red"], scope="B", name=b["id"], rx=3, title=tip)
        if clipped:  # axis-break marks
            for k in (10, 16):
                bx = ZX + dd * BU + k
                line(bx - 3, yc + BBH / 2 + 2, bx + 3, yc - BBH / 2 - 2, C["surface"], 2.5)
    text(BD_X, yc + 4, sgn(d), size=11.5, bold=True, anchor="end", scope="B")
    rich(BV_X, yc + 4, [(f"{b['base']:.1f} → {b['best']:.1f}", False, C["ink2"]),
                        (f" · {CK[b['best_model']]}", False, C["ink3"])], size=10.5, scope="B")
    ry += BP
line(ZX, rows_top, ZX, ry, C["axis"], 1)
for t in (-10, -5, 5, 10, 15):
    line(ZX + t * BU, rows_top, ZX + t * BU, ry, C["grid"], 1, stroke_dasharray="2 3")
# move gridlines behind bars: they were appended after; re-order by moving last 6 lines before rows
grid_lines = els[-6:]
del els[-6:]
B_GRID = grid_lines
text(x0 + 24, y0 + PH - 12, "† ProcessBench = error-step accuracy (F1 = 0 for every model) · "
                            "NetConfEval bar clipped at −12 (axis break) · SFT = SFT 5.5h",
     size=10, fill=C["ink3"], scope="B")

# ================================================================ PANEL C — Loop Transformer evolution
x0, y0 = PX, PY2
panel("C", x0, y0, PW, PH, "C", "Loop Transformer (F02-REC) evolution",
      "Evolución del Loop Transformer · val BPB at loop depth R=4 (lower is better)")
A = arms
plain = [A["arm_rec_plain_v2_120s"]["before"]["R4"], A["arm_rec_plain_v2_120s"]["after"]["R4"],
         A["arm_rec_plain_v2_600s"]["after"]["R4"]]
plain_st = [A["arm_rec_plain_stars_v2_120s"]["before"]["R4"], A["arm_rec_plain_stars_v2_120s"]["after"]["R4"],
            A["arm_rec_plain_stars_v2_600s"]["after"]["R4"]]
inf = [A["arm_rec_infiloop_v2_120s"]["before"]["R4"], A["arm_rec_infiloop_v2_120s"]["after"]["R4"],
       A["arm_rec_infiloop_v2_600s"]["after"]["R4"]]
sc32 = A["arm_rec_infiloop_stars_r32_1200s"]
ch32 = A["arm_rec_infiloop_channel_stars_r32_1200s"]
r1_floor = A["arm_s_ctrl_v2_600s"]["before"]["R1"]
sctrl600 = A["arm_s_ctrl_v2_600s"]["after"]["R1"]
# legend row
lgy = y0 + 84
lgx = x0 + 24
for col, shape, lab in [(C["violet"], "o", "plain_block (±STARS) · r8"), (C["orange"], "o", "infiloop_scalar · r8 → +STARS r32"),
                        (C["aqua"], "d", "infiloop_channel +STARS r32")]:
    if shape == "o":
        circle(lgx + 5, lgy - 4, 4.5, col)
    else:
        path(f"M{lgx + 5:.1f},{lgy - 10:.1f} l5.5,6 l-5.5,6 l-5.5,-6 z", fill=col)
    text(lgx + 14, lgy, lab, size=11, fill=C["ink2"], scope="C")
    lgx += 14 + FR.width(lab, 11) + 18
line(lgx, lgy - 4, lgx + 18, lgy - 4, C["ink2"], 1.2, stroke_dasharray="4 3")
text(lgx + 22, lgy, "R=1 floor", size=11, fill=C["ink2"], scope="C")

PL, PR, PT, PB_ = x0 + 70, x0 + 404, y0 + 112, y0 + 372
YMIN, YMAX = 0.48, 0.84


def Y(v):
    return PB_ - (v - YMIN) / (YMAX - YMIN) * (PB_ - PT)


XS = [PL + 28 + i * (PR - PL - 56) / 3 for i in range(4)]
# 1200 s band
bw = 58
rect(XS[3] - bw / 2, PT - 6, bw, PB_ - PT + 6, C["band"], mark=False, rx=6)
for t in [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80]:
    line(PL, Y(t), PR, Y(t), C["grid"], 1)
    text(PL - 8, Y(t) + 3.5, f"{t:.2f}", size=10, anchor="end", fill=C["ink3"], scope="C", mono=True)
line(PL, PB_, PR, PB_, C["axis"], 1)
text(PL - 8, PT - 14, "BPB", size=10, bold=True, anchor="end", fill=C["ink3"], scope="C")
for xx, l1, l2 in zip(XS, ["init", "120 s", "600 s", "1200 s"], ["step 0", "r=8", "r=8", "r=32 + STARS"]):
    text(xx, PB_ + 16, l1, size=11, bold=True, anchor="middle", fill=C["ink2"], scope="C")
    text(xx, PB_ + 30, l2, size=10, anchor="middle", fill=C["ink3"], scope="C")
# floor
line(PL, Y(r1_floor), PR, Y(r1_floor), C["ink2"], 1.2, stroke_dasharray="4 3")


def polyline(vals, col, title):
    pts = " ".join(f"{XS[i]:.1f},{Y(v):.1f}" for i, v in enumerate(vals))
    els.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.5" '
               f'stroke-linejoin="round" stroke-linecap="round"><title>{esc(title)}</title></polyline>')
    for i, v in enumerate(vals):
        circle(XS[i], Y(v), 4.5, col, stroke=C["surface"], stroke_width=2, title=f"{title}: {v:.5f}")


polyline(plain, C["violet"], "plain_block r8 · R=4 BPB")
polyline(inf, C["orange"], "infiloop_scalar r8 · R=4 BPB")
circle(XS[3] - 9, Y(sc32["after"]["R4"]), 5, C["orange"], stroke=C["surface"], stroke_width=2,
       title=f"infiloop_scalar +STARS r32 1200 s · R=4 = {sc32['after']['R4']:.5f}")
cxd, cyd = XS[3] + 9, Y(ch32["after"]["R4"])
els.append(f'<path d="M{cxd:.1f},{cyd - 7:.1f} l6.5,7 l-6.5,7 l-6.5,-7 z" fill="{C["aqua"]}" stroke="{C["surface"]}" '
           f'stroke-width="1.5"><title>infiloop_channel +STARS r32 1200 s · R=4 = {ch32["after"]["R4"]:.5f}</title></path>')
# sparse value labels
text(XS[0] + 10, Y(plain[0]) + 4, f"{plain[0]:.4f}", size=11, bold=True, scope="C")
text(XS[0] + 10, Y(inf[0]) + 4, f"{inf[0]:.4f}", size=11, bold=True, scope="C")
text(XS[2] + 9, Y(plain[2]) + 4, f"{plain[2]:.4f}", size=11, bold=True, scope="C")
text(XS[2] + 8, Y(inf[2]) - 8, f"{inf[2]:.5f}", size=11, bold=True, scope="C")
text(XS[3], Y(ch32["after"]["R4"]) - 14, f"{ch32['after']['R4']:.5f}", size=11, bold=True, anchor="middle",
     scope="C")
text(XS[3], PT + 8, "separate", size=9.5, anchor="middle", fill=C["ink3"], scope="C")
text(XS[3], PT + 20, "runs", size=9.5, anchor="middle", fill=C["ink3"], scope="C")
# table
TX0 = x0 + 432
TC = [x0 + 622, x0 + 680, x0 + PW - 24]
ty = y0 + 112
text(TX0, ty, "Val BPB zoom · R = loop depth", size=12, bold=True, scope="C")
ty += 22
text(TX0, ty, "arm", size=10.5, fill=C["ink3"], scope="C")
for xx, l in zip(TC, ["R=1", "R=2", "R=4"]):
    text(xx, ty, l, size=10.5, bold=True, anchor="end", fill=C["ink2"], scope="C")
line(TX0, ty + 6, x0 + PW - 24, ty + 6, C["axis"], 1)
trows = [
    ("init · plain", A["arm_rec_plain_v2_120s"]["before"], False),
    ("init · infiloop", A["arm_rec_infiloop_v2_120s"]["before"], False),
    ("S-CTRL · 600 s", A["arm_s_ctrl_v2_600s"]["after"], True),
    ("scalar · 600 s", A["arm_rec_infiloop_v2_600s"]["after"], True),
    ("scalar+STARS · 1200 s", sc32["after"], True),
    ("channel+STARS · 1200 s", ch32["after"], True),
]
best = {r: min(v[r] for _, v, tr in trows if tr and r in v) for r in ("R1", "R2", "R4")}
ty += 6
for lab, vals, trained in trows:
    ty += 20
    text(TX0, ty, lab, size=11, fill=C["ink"] if trained else C["ink2"], scope="C")
    for xx, r in zip(TC, ("R1", "R2", "R4")):
        if r in vals:
            isb = trained and vals[r] == best[r]
            text(xx, ty, f"{vals[r]:.5f}", size=11, bold=isb, anchor="end", mono=True,
                 fill=C["ink"] if isb else C["ink2"], scope="C")
        else:
            text(xx, ty, "—", size=11, anchor="end", fill=C["ink3"], scope="C")
    if lab.startswith("init · infiloop"):
        line(TX0, ty + 7, x0 + PW - 24, ty + 7, C["grid"], 1)
        ty += 4
text(TX0, ty + 18, "bold = lowest among trained arms", size=10, fill=C["ink3"], scope="C")
# callout
cy0 = ty + 32
CALLOUT_IDX = len(els)
gap_init = plain[0] - r1_floor
gap_now = ch32["after"]["R4"] - r1_floor
cyy = cy0 + 20
text(TX0 + 12, cyy, "R=4 penalty vs R=1 · penalización", size=11.5, bold=True, scope="C")
cyy += 17
rich(TX0 + 12, cyy, [("init (plain): ", False, C["ink2"]), (f"+{gap_init:.5f} BPB", True, C["ink"])], size=11,
     scope="C")
cyy += 16
rich(TX0 + 12, cyy, [("1200 s (channel+STARS): ", False, C["ink2"]), (f"+{gap_now:.5f}", True, C["ink"])],
     size=11, scope="C")
cyy += 21
text(TX0 + 12, cyy, "Honest read · lectura honesta", size=11.5, bold=True, scope="C")
cyy += 17
text(TX0 + 12, cyy, f"R=2 {sc32['after']['R2']:.5f} < R=1 {sc32['after']['R1']:.5f}: parity",
     size=11, fill=C["ink2"], scope="C")
cyy += 16
text(TX0 + 12, cyy, f"S-CTRL R=1 {sctrl600:.5f} is still lowest", size=11, fill=C["ink2"], scope="C")
cyy += 16
text(TX0 + 12, cyy, f"stars_raw @1200: {sc32['stars_last']:.3f} / {ch32['stars_last']:.3f}", size=11,
     fill=C["ink2"], scope="C")
C_BOTTOM = cyy
els.insert(CALLOUT_IDX, f'<rect x="{TX0:.1f}" y="{cy0:.1f}" width="{x0 + PW - 24 - TX0:.1f}" '
                        f'height="{C_BOTTOM + 10 - cy0:.1f}" fill="#f7f7f5" rx="10"/>')
text(x0 + 24, y0 + PH - 22, "x-axis is ordinal (training budget); 120/600 s points are separate r=8 runs; "
                            "1200 s markers are separate r=32 + STARS runs, dodged ±9 px", size=10,
     fill=C["ink3"], scope="C")
text(x0 + 24, y0 + PH - 8, f"plain+STARS overlaps plain (600 s R=4: {plain_st[2]:.5f} vs {plain[2]:.5f}) · "
                           f"R=1 floor = parent at init {r1_floor:.5f}", size=10, fill=C["ink3"], scope="C")

# ================================================================ PANEL D — EI1-MEGA gauge
x0, y0 = PX + PW + GUT, PY2
panel("D", x0, y0, PW, PH, "D", "F01-EI1-MEGA on-policy harvest",
      "Cosecha on-policy EI1-MEGA · double-fresh + 3-axiom kernel verification")
if not mega["done"]:
    pill(x0 + PW - 24, y0 + 32, "EN PROGRESO / IN PROGRESS", 10.5, C["warn_ink"], C["warn_bg"],
         border=C["warn"], anchor="end", scope="D", icon="●")
GX, GY, GR, GS = x0 + 196, y0 + 268, 132, 24


def arc(cx, cy, r, f0, f1):
    a0, a1 = math.pi * (1 - f0), math.pi * (1 - f1)
    p0 = (cx + r * math.cos(a0), cy - r * math.sin(a0))
    p1 = (cx + r * math.cos(a1), cy - r * math.sin(a1))
    large = 1 if (f1 - f0) > 0.5 else 0
    return f"M{p0[0]:.2f},{p0[1]:.2f} A{r},{r} 0 {large} 1 {p1[0]:.2f},{p1[1]:.2f}"


path(arc(GX, GY, GR, 0, 1), fill="none", stroke="#ececec", stroke_width=GS, stroke_linecap="butt")
path(arc(GX, GY, GR, 0, last["pct"] / 100), fill="none", stroke=C["blue"], stroke_width=GS,
     stroke_linecap="butt")
for f in (0, 0.25, 0.5, 0.75, 1.0):
    a = math.pi * (1 - f)
    r0, r1 = GR + GS / 2 + 3, GR + GS / 2 + 9
    line(GX + r0 * math.cos(a), GY - r0 * math.sin(a), GX + r1 * math.cos(a), GY - r1 * math.sin(a), C["axis"], 1.2)
    r2 = GR + GS / 2 + 20
    anc = "end" if f < 0.3 else "start" if f > 0.7 else "middle"
    text(GX + r2 * math.cos(a) + (6 if f == 0 else -6 if f == 1 else 0), GY - r2 * math.sin(a) + 4,
         f"{int(f * 100)}%", size=10, anchor=anc, fill=C["ink3"], scope="D")
# pointer at value end
fa = math.pi * (1 - last["pct"] / 100)
line(GX + (GR - GS / 2 - 4) * math.cos(fa), GY - (GR - GS / 2 - 4) * math.sin(fa),
     GX + (GR + GS / 2 + 4) * math.cos(fa), GY - (GR + GS / 2 + 4) * math.sin(fa), C["ink"], 2)
text(GX, GY - 34, f_pct(last["pct"]), size=46, bold=True, anchor="middle", scope="D")
text(GX, GY - 12, "solve rate · tasa de resolución", size=11.5, anchor="middle", fill=C["ink2"], scope="D")
text(GX, GY + 4, f"{last['solved']} / {last['checked']} theorems checked", size=11, anchor="middle",
     fill=C["ink3"], scope="D")
# v1 vs v2
vy = GY + 44
rich(GX, vy, [("v1 ", True, C["ink"]),
              (f"{100 * mega['v1_solved'] / mega['v1_n']:.1f}% ({mega['v1_solved']}/{mega['v1_n']})", False, C["ink2"]),
              ("   →   ", False, C["ink3"]),
              ("v2 MEGA ", True, C["ink"]), (f_pct(last["pct"]), False, C["ink2"])],
     size=12, anchor="middle", scope="D")
# right KPIs
KX = x0 + 404
KR = x0 + PW - 24
ky = y0 + 104
text(KX, ky, f"{last['proofs']}", size=32, bold=True, scope="D")
text(KX + FB.width(f"{last['proofs']}", 32) + 10, ky - 14, "verified proofs so far", size=12, bold=True, scope="D")
text(KX + FB.width(f"{last['proofs']}", 32) + 10, ky + 1, "pruebas verificadas hasta ahora", size=11,
     fill=C["ink2"], scope="D")
ky += 36
frac = last["checked"] / last["total"]
text(KX, ky, "Checked · revisados", size=11.5, bold=True, scope="D")
text(KR, ky, f"{last['checked']:,} / {last['total']:,} ({100 * frac:.1f}%)", size=11.5, anchor="end",
     fill=C["ink2"], scope="D", mono=True)
ky += 9
rect(KX, ky, KR - KX, 10, "#ececec", mark=False, rx=5)
rect(KX, ky, (KR - KX) * frac, 10, C["blue"], mark=False, rx=5,
     title=f"{last['checked']}/{last['total']} targets checked")
ky += 34
proj = last["proofs"] / last["checked"] * last["total"]
rich(KX, ky, [("≈ ", False, C["ink"]), (f"{proj:,.0f}", True, C["ink"]),
              (" proofs at completion if rate holds", False, C["ink2"])], size=12.5, scope="D")
ky += 16
text(KX, ky, "linear extrapolation · shortest-first order → likely optimistic", size=10.5, fill=C["ink3"],
     scope="D")
# sparkline
ky += 24
text(KX, ky, "Solve rate vs theorems checked · tasa por tramo", size=11.5, bold=True, scope="D")
SP_T, SP_B = ky + 14, ky + 66
SL, SR = KX + 10, KR - 22
pr = mega["prog"]
lo_v = math.floor(min(p["pct"] for p in pr) - 2)
hi_v = math.ceil(max(p["pct"] for p in pr) + 2)
xs_ = [SL + (p["checked"] - pr[0]["checked"]) / (pr[-1]["checked"] - pr[0]["checked"]) * (SR - SL) for p in pr]
ys_ = [SP_B - (p["pct"] - lo_v) / (hi_v - lo_v) * (SP_B - SP_T) for p in pr]
line(SL - 6, SP_B + 8, SR + 6, SP_B + 8, C["axis"], 1)
els.append('<polyline points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in zip(xs_, ys_)) +
           f'" fill="none" stroke="{C["blue"]}" stroke-width="2" stroke-linejoin="round"/>')
for p, a, b in zip(pr, xs_, ys_):
    circle(a, b, 3.5, C["blue"], stroke=C["surface"], stroke_width=1.5,
           title=f"{p['checked']} checked: {p['solved']} solved ({p['pct']}%), {p['proofs']} proofs")
    text(a, b - 8, f"{p['pct']:.1f}", size=10, anchor="middle", fill=C["ink2"], scope="D", mono=True)
    text(a, SP_B + 21, f"{p['checked']}", size=9.5, anchor="middle", fill=C["ink3"], scope="D", mono=True)
# integrity strip
iy = y0 + PH - 52
line(x0 + 24, iy - 16, x0 + PW - 24, iy - 16, C["grid"], 1)
frozen_ok = sum(1 for a in arms.values() if a["frozen"])
reload_ok = sum(1 for a in arms.values() if a["reload"])
chips = [f"{mega['excluded']} {mega['flag']}-flagged rows excluded",
         f"{mega['cands']:,} candidates · {mega['cpus']} CPUs",
         f"F02 base frozen bit-identical {frozen_ok}/{len(arms)}",
         f"reload byte-identical {reload_ok}/{len(arms)}"]
cxp = x0 + 24
row = 0
for ch in chips:
    wch = FB.width("✓ " + ch, 10) + 18
    if cxp + wch > x0 + PW - 24:
        row += 1
        cxp = x0 + 24
    pill(cxp, iy + row * 24, ch, 10, C["good"], C["good_bg"], scope="D", icon="✓", bold=False)
    cxp += wch + 8
text(x0 + PW - 24, y0 + PH - 8, f"log snapshot {MEGA_TS:%Y-%m-%d %H:%M} UTC · "
                                 f"{last['sec'] / 60:.0f} min verifying", size=10, anchor="end",
     fill=C["ink3"], scope="D")

# ================================================================ footer
fy = PY2 + PH + 20
text(32, fy, "Sources · Fuentes (/mnt/rsi-lab): logs/cpu_async_lean_verifier_wave1.log · "
             "logs/cpu_async_lean_verifier_f02_600s.log · logs/cpu_ei1_mega_verify_and_pack.log · "
             "logs/f01_ei1_and_ctrl_pipeline.log (v1 harvest)", size=10.5, fill=C["ink2"], scope="page")
text(32, fy + 14, "checkpoints/f01_qwen25_15b_lean4_heavy/external_eval{,_w15,_w16,_w17,_w18,_w19}/*scorecard.json · "
                  "work/f02_rec_artifacts/p3_pilot_v2/*/p3_training_summary.json · "
                  f"Lean {LEAN} pinned SHA {D['wave1']['sha'][:12]}…", size=10.5, fill=C["ink2"], scope="page")
text(32, fy + 28, f"{len(benches)} scored tracks in scorecards + Lean all327 = {len(benches) + 1} benchmarks · "
                  "pp = percentage points · CI = confidence interval · IC = intervalo de confianza",
     size=10.5, fill=C["ink3"], scope="page")

# ---------------------------------------------------------------- reorder: panel-B gridlines behind bars
first_b_bar = next(i for i, e in enumerate(els) if "<rect" in e and "<title>" in e and "→" in e and "pp)" in e)
els[first_b_bar:first_b_bar] = B_GRID


# ---------------------------------------------------------------- checks
def inter(a, b, pad=0.5):
    return a[0] < b[2] - pad and b[0] < a[2] - pad and a[1] < b[3] - pad and b[1] < a[3] - pad


problems = []
for i in range(len(TEXTS)):
    for j in range(i + 1, len(TEXTS)):
        if inter(TEXTS[i], TEXTS[j]):
            problems.append(f"TEXT OVERLAP: {TEXTS[i][4]!r} <> {TEXTS[j][4]!r}")
for t in TEXTS:
    sx0, sy0, sx1, sy1 = SCOPES[t[5]]
    if t[0] < sx0 + 4 or t[2] > sx1 - 4 or t[1] < sy0 + 2 or t[3] > sy1 - 2:
        problems.append(f"OUT OF SCOPE {t[5]}: {t[4]!r} box=({t[0]:.0f},{t[1]:.0f},{t[2]:.0f},{t[3]:.0f}) "
                        f"scope={SCOPES[t[5]]}")
    for m in MARKS:
        if not t[6] and inter(t, m, pad=0.5):
            problems.append(f"TEXT ON MARK: {t[4]!r} <> {m[4]}")
for a in ("A", "B", "C", "D"):
    for b_ in ("A", "B", "C", "D"):
        if a < b_ and inter(SCOPES[a], SCOPES[b_], pad=0):
            problems.append(f"PANEL OVERLAP {a} {b_}")

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
       f'font-family="{esc(FONT)}" role="img" aria-labelledby="ttl dsc">',
       '<title id="ttl">F01 · F02-REC — Latest verified results / Últimos resultados verificados</title>',
       f'<desc id="dsc">Four-panel executive dashboard generated {NOW:%Y-%m-%dT%H:%M:%SZ} from on-disk scorecards '
       'and logs under /mnt/rsi-lab (read-only). A: Lean theorem-proving ladder. B: cross-domain transfer and '
       'retention deltas. C: F02-REC loop-transformer BPB by depth. D: live F01-EI1-MEGA harvest.</desc>']
svg += els
svg.append("</svg>")
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(svg) + "\n")
print(f"wrote {OUT}  texts={len(TEXTS)} marks={len(MARKS)}")
if problems:
    print(f"{len(problems)} LAYOUT PROBLEMS:")
    for p in problems:
        print("  ", p)
    sys.exit(2)
print("layout check: 0 text overlaps, 0 out-of-panel texts, 0 text-on-mark collisions")
