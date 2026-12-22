# Source for architecture-light.svg and architecture-dark.svg: python3 architecture.py <outdir>, then export_svg.py --system-fonts (diagram-design skill, profile ethankane).
import sys

SKINS = {
    "light": dict(paper="#e9ecec", panel="#f4f7f7", ink="#15181a", muted="#484d4e", soft="#646a6a",
                  accent="#4a6b44", tint="rgba(74,107,68,0.10)", link="#3b5a78", rgb="21,24,26"),
    "dark": dict(paper="#131316", panel="#1a1b1f", ink="#e8e9e6", muted="#9d9f9a", soft="#878a84",
                 accent="#a9c4a0", tint="rgba(169,196,160,0.12)", link="#8fb2cf", rgb="232,233,230"),
}
SANS = "'Archivo', 'Helvetica Neue', Arial, system-ui, sans-serif"
MONO = "'IBM Plex Mono', ui-monospace, Menlo, monospace"
W, H = 960, 552
SLUG = "scale-sentry-architecture"


def render(skin, slug):
    c = SKINS[skin]
    out = []
    e = out.append

    def a(o):
        return f"rgba({c['rgb']},{o})"

    def zone(x, y, w, h, label):
        e(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{a(0.02)}" stroke="{a(0.14)}" stroke-width="0.8"/>')
        lw = int(len(label) * 7 * 0.62 + len(label) * 1.0 + 16)
        e(f'<rect x="{x+12}" y="{y+4}" width="{lw}" height="12" rx="2" fill="{c["paper"]}"/>')
        e(f'<text x="{x+12+lw/2}" y="{y+13}" fill="{c["soft"]}" font-size="7" font-family="{MONO}" '
          f'text-anchor="middle" letter-spacing="0.14em">{label}</text>')

    def node(x, y, w, h, tag, name, sub, kind):
        fill, stroke, dash = {
            "focal": (c["tint"], c["accent"], ""),
            "backend": (c["panel"], c["ink"], ""),
            "store": (a(0.05), c["muted"], ""),
            "external": (a(0.03), a(0.30), ""),
            "input": (a(0.06), c["soft"], ""),
        }[kind]
        tagc = c["accent"] if kind == "focal" else c["muted"]
        e(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{c["paper"]}"/>')
        e(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1"{dash}/>')
        tw = max(28, int(len(tag) * 7 * 0.62 + len(tag) * 0.6 + 12))
        e(f'<rect x="{x+8}" y="{y+6}" width="{tw}" height="12" rx="2" fill="none" stroke="{tagc}" stroke-opacity="0.5" stroke-width="0.8"/>')
        e(f'<text x="{x+8+tw/2}" y="{y+15}" fill="{tagc}" font-size="7" font-family="{MONO}" '
          f'text-anchor="middle" letter-spacing="0.08em">{tag}</text>')
        cx, cy = x + w / 2, y + h / 2
        e(f'<text x="{cx}" y="{cy+4}" fill="{c["ink"]}" font-size="12" font-weight="600" font-family="{SANS}" text-anchor="middle">{name}</text>')
        e(f'<text x="{cx}" y="{cy+18}" fill="{c["muted"]}" font-size="9" font-family="{MONO}" text-anchor="middle">{sub}</text>')

    def path(d, kind="muted", dashed=False):
        col, mk = {"muted": (c["muted"], "arrow"), "accent": (c["accent"], "arrow-accent"),
                   "link": (c["link"], "arrow-link")}[kind]
        sw = "1" if dashed else ("1.6" if kind == "accent" else "1.2")
        da = ' stroke-dasharray="4,3"' if dashed else ""
        e(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}"{da} marker-end="url(#{slug}-{mk})"/>')

    def label(cx, y, text, color=None):
        w = int(len(text) * 8 * 0.62 + len(text) * 0.5 + 12)
        e(f'<rect x="{cx-w/2}" y="{y}" width="{w}" height="12" rx="2" fill="{c["paper"]}"/>')
        e(f'<text x="{cx}" y="{y+9}" fill="{color or c["soft"]}" font-size="8" font-family="{MONO}" '
          f'text-anchor="middle" letter-spacing="0.06em">{text}</text>')

    # background
    e(f'<rect width="{W}" height="{H}" fill="{c["paper"]}"/>')
    # zones
    zone(40, 104, 200, 328, "CONTROL LOOP")
    zone(336, 104, 288, 328, "JOB POD · SHARED EMPTYDIR")
    zone(704, 104, 216, 328, "TARGET WORKLOAD")

    # arrows (before nodes)
    path("M 152,84 V 144", "muted")                          # kubectl -> CR
    path("M 92,216 V 312", "muted")                          # CR -> controller
    label(131, 240, "RECONCILE")
    path("M 196,312 V 216", "muted")                         # controller -> CR status
    label(166, 276, "STATUS")
    path("M 224,332 H 336", "muted")                         # controller -> job
    label(280, 312, "CREATE JOB")
    path("M 352,364 H 224", "muted", dashed=True)            # observer log -> controller
    label(280, 372, "VERDICT LOG")
    path("M 480,216 V 312", "muted", dashed=True)            # loadgen -> observer (shared volume)
    label(524, 258, "RESULT.JSON")
    path("M 608,180 H 720", "muted")                         # loadgen -> target
    label(664, 160, "H1 / H2 / GRPC")
    path("M 608,348 H 720", "accent")                        # observer -> scaling signals
    label(664, 328, "WATCH + SCRAPE", c["accent"])

    # nodes
    node(56, 28, 192, 56, "USER", "kubectl apply", "or Deployment annotation", "input")
    node(56, 144, 168, 72, "CRD", "ScaleValidation", "v1beta1 · spec + status", "store")
    node(56, 312, 168, 72, "CTRL", "Controller", "reconcile · status · Events", "backend")
    node(352, 144, 256, 72, "LOAD", "Loadgen container", "h1 · h2 · gRPC · open-loop", "backend")
    node(352, 312, 256, 72, "SIDECAR", "Observer sidecar", "request log × EndpointSlices", "focal")
    node(720, 144, 184, 72, "TARGET", "Service + Pods", "ClusterIP · Ingress · Gateway", "external")
    node(720, 312, 184, 72, "SIGNALS", "HPA + EndpointSlices", "+ kubelet cAdvisor", "external")

    # callout
    e(f'<text x="336" y="472" fill="{c["muted"]}" font-size="14" font-style="italic" font-family="{SANS}">'
      f'Errors served the instant a new pod turns Ready are cold-start leakage.</text>')

    # legend
    ly = 520
    e(f'<line x1="40" y1="{ly-16}" x2="{W-40}" y2="{ly-16}" stroke="{a(0.12)}" stroke-width="0.8"/>')
    e(f'<text x="40" y="{ly+4}" fill="{c["muted"]}" font-size="8" font-family="{MONO}" letter-spacing="0.14em">LEGEND</text>')
    items = [("accent", False, "leakage signal"), ("muted", False, "request or write"),
             ("muted", True, "file or log handoff")]
    x = 120
    for kind, dashed, text in items:
        path(f"M {x},{ly} H {x+28}", kind, dashed)
        e(f'<text x="{x+36}" y="{ly+3}" fill="{c["muted"]}" font-size="9" font-family="{MONO}">{text}</text>')
        x += 168
    e(f'<rect x="{x}" y="{ly-6}" width="20" height="12" rx="3" fill="{c["tint"]}" stroke="{c["accent"]}"/>')
    e(f'<text x="{x+28}" y="{ly+3}" fill="{c["muted"]}" font-size="9" font-family="{MONO}">where leakage is found</text>')

    def marker(mid, col):
        return (f'<marker id="{slug}-{mid}" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
                f'<polygon points="0 0, 8 3, 0 6" fill="{col}"/></marker>')

    svg = (f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-labelledby="{slug}-title {slug}-desc">\n'
           f'<title id="{slug}-title">scale-sentry validation run</title>\n'
           f'<desc id="{slug}-desc">The controller reconciles a ScaleValidation resource and creates one Job pod. '
           f'Inside it a loadgen container drives h1, h2 or gRPC traffic at the target and hands a result file '
           f'to an observer sidecar over a shared emptyDir. The observer watches HPA and EndpointSlices and '
           f'scrapes kubelet cAdvisor, correlating request errors with EndpointSlice updates to find '
           f'cold-start leakage. The controller reads the observer log and writes the verdict to the resource '
           f'status and Events.</desc>\n'
           f'<defs>{marker("arrow", c["muted"])}{marker("arrow-accent", c["accent"])}{marker("arrow-link", c["link"])}</defs>\n'
           + "\n".join(out) + "\n</svg>")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>scale-sentry architecture</title>
<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wdth,wght@0,62..125,400..700;1,62..125,400&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ font-family: {SANS}; background: {c["paper"]}; color: {c["ink"]}; min-height: 100vh;
  display: flex; align-items: center; justify-content: center; padding: 3rem 2rem; }}
.frame {{ max-width: 1000px; width: 100%; }}
.diagram-container {{ width: 100%; overflow-x: auto; }}
.eyebrow {{ font-family: {MONO}; font-size: 0.66rem; font-weight: 500; letter-spacing: 0.18em;
  text-transform: uppercase; color: {c["muted"]}; margin-bottom: 0.5rem; }}
h1 {{ font-family: {SANS}; font-stretch: 87.5%; text-transform: uppercase; font-weight: 600;
  font-size: 1.75rem; letter-spacing: 0.01em; margin-bottom: 1.5rem; }}
svg {{ width: 100%; min-width: {W}px; display: block; }}
@media print {{ .diagram-container {{ overflow-x: visible; }} svg {{ min-width: 0; }} }}
</style>
</head>
<body>
<div class="frame">
<p class="eyebrow">Architecture · scale-sentry</p>
<h1>One validation run</h1>
<div class="diagram-container">
{svg}
</div>
</div>
</body>
</html>
"""


if __name__ == "__main__":
    outdir = sys.argv[1]
    for skin in SKINS:
        slug = SLUG + ("" if skin == "light" else "-dark")
        with open(f"{outdir}/architecture-{skin}.html", "w") as f:
            f.write(render(skin, slug))
