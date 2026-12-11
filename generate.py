"""Builds profile.svg. Edit INFO to change the text. Add photo.jpg for an ASCII portrait."""
import json, os, urllib.request
from html import escape

USER = "Namrata-205"
HEADLINE = "Namrata Dalvi - AI/ML Engineer | Software Developer"
# (key, value) rows; a key with value None is a section heading. Keep rows under 58 characters.
INFO = [
    ("namrata@github", None),
    ("Education", "B.Tech Computer Engg, SPIT (2023-27)"),
    ("CGPA", "9.3"),
    ("Experience", "AI Eng Intern, Scholera (Sep-Dec 26)"),
    ("Experience", "SDE Intern, CreatED (May-Aug 26)"),
    ("Mentor", "Computer Science (Apr 26 - Present)"),
    ("Languages", "Python, Java, C"),
    ("AI/ML", "PyTorch, TensorFlow, OpenCV"),
    ("Web", "React, Node.js, FastAPI"),
    ("Data/DevOps", "PostgreSQL, MongoDB, Docker, K8s"),
    ("Projects", "CodeJam, Federated Pneumonia, SLM"),
    ("Contact", None),
    ("Email", "namratadalvi642@gmail.com"),
    ("LinkedIn", "namrata-dalvi-576464230"),
    ("Portfolio", "namratadalvi.vercel.app"),
    ("GitHub Stats", None),
]

def stats():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return [("Repos", "--"), ("Stars", "--"), ("Followers", "--"), ("Contributions", "--")]
    query = """query($u:String!){user(login:$u){followers{totalCount}
      repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC){totalCount nodes{stargazerCount}}
      contributionsCollection{contributionCalendar{totalContributions}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + token})
    u = json.load(urllib.request.urlopen(req, timeout=60))["data"]["user"]
    r = u["repositories"]
    return [("Repos", r["totalCount"]), ("Stars", sum(n["stargazerCount"] for n in r["nodes"])),
            ("Followers", u["followers"]["totalCount"]),
            ("Contributions", f'{u["contributionsCollection"]["contributionCalendar"]["totalContributions"]} (last year)')]

def art():
    """Returns (lines, font size)."""
    if os.path.exists("photo.jpg"):
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open("photo.jpg")).convert("L")
        cols, rows = 100, 62
        im = ImageOps.autocontrast(ImageOps.fit(im, (360, 430))).resize((cols, rows))
        ramp = " .,:;ox%#@"  # bright pixels get dense characters (dark background)
        px = list(im.getdata())
        return ["".join(ramp[p * 9 // 255] for p in px[i:i + cols]) for i in range(0, len(px), cols)], 5.8
    return [r"##    ##   ######  ", r"###   ##   ##   ## ", r"####  ##   ##    ##",
            r"## ## ##   ##    ##", r"##  ####   ##    ##", r"##   ###   ##   ## ",
            r"##    ##   ######  "], 27

def line(x, y, delay, body, extra=""):
    return f'<text x="{x}" y="{y}" class="t" style="animation-delay:{delay:.2f}s" {extra}>{body}</text>'

def span(cls, text):
    return f'<tspan class="{cls}">{escape(str(text))}</tspan>'

def row(key, value):
    if value is None:
        return span("v", key) + span("d", " " + "-" * (56 - len(key)))
    return span("d", ". ") + span("k", key) + span("d", ": " + "." * max(1, 15 - len(key)) + " ") + span("v", value)

def prompt(cmd):
    return span("p", "namrata@github") + span("d", ":~$ ") + span("c", cmd)

rows = INFO + stats()
height = 170 + len(rows) * 21 + 50
out = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="985" height="{height}" viewBox="0 0 985 {height}" font-family="Consolas,Menlo,monospace" font-size="15">
<style>text{{white-space:pre;fill:#c9d1d9}}.k{{fill:#ffa657}}.v{{fill:#a5d6ff}}.d{{fill:#616e7f}}.p{{fill:#d2a8ff}}.c{{fill:#86efac}}
@media (prefers-reduced-motion:no-preference){{.t{{opacity:0;animation:f .25s forwards}}@keyframes f{{to{{opacity:1}}}}}}</style>
<rect width="985" height="{height}" rx="15" fill="#161b22"/>
<circle cx="20" cy="17" r="6" fill="#ff5f56"/><circle cx="42" cy="17" r="6" fill="#ffbd2e"/><circle cx="64" cy="17" r="6" fill="#27c93f"/>''',
    line(15, 64, .2, prompt("whoami")), line(15, 86, .4, escape(HEADLINE)), line(15, 118, .6, prompt("fastfetch"))]

lines, size = art()
top = 150 + (len(rows) * 21 - len(lines) * size * 1.15) / 2
for i, text in enumerate(lines):
    out.append(line(25, round(top + i * size * 1.15, 1), .8 + i * .03, escape(text),
                    f'font-size="{size}" textLength="{340}" lengthAdjust="spacingAndGlyphs" xml:space="preserve"'))
for i, (k, v) in enumerate(rows):
    out.append(line(400, 150 + i * 21, .8 + i * .08, row(k, v)))
out.append(line(15, height - 20, 3, prompt("█")))
open("profile.svg", "w", encoding="utf-8").write("\n".join(out) + "\n</svg>\n")
