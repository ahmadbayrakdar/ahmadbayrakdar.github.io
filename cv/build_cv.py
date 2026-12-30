"""Build Ahmad Bayrakdar's CV as A4 PDFs from one set of facts.

    C:/Ahmad/brain-data/envs/media/Scripts/python.exe -I cv/build_cv.py [--publish]
Outputs cv/out/Ahmad-Bayrakdar-CV-<variant>.pdf (git-ignored); --publish copies the first one to public/ for the site.
Variants change emphasis, never the facts. This repository is public: no client security details, no private numbers.
"""
import html, os, shutil, subprocess, sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "cv", "out")
FONT = os.path.join(ROOT, "node_modules/@fontsource-variable/atkinson-hyperlegible-next/files/atkinson-hyperlegible-next-latin-wght-normal.woff2")
CHROME = os.path.expanduser("~/AppData/Local/ms-playwright/chromium-1234/chrome-win64/chrome.exe")

CONTACT = [
    ("ahmad.bayrakdar.eg@gmail.com", "mailto:ahmad.bayrakdar.eg@gmail.com"),
    ("+20 155 737 6129", "https://wa.me/201557376129"),
    ("ahmadbayrakdar.github.io", "https://ahmadbayrakdar.github.io/"),
    ("linkedin.com/in/ahmadbayrakdar", "https://www.linkedin.com/in/ahmadbayrakdar/"),
]
PLACE = "Cairo, Egypt. Remote worldwide, open to relocation."

AI_WORK = {
    "system": ("My agent system, 2026 to now", [
        "Designed a system where AI agents and scripts do routine work unattended, with a supervisor that schedules, retries, sets time limits and raises problems. From 11 to 29 December 2026 it started 40,711 jobs, most of them small checks; 1.2% failed, and 48 of the 50 problems it raised are cleared.",
        "Built an MCP server with 12 tools and 39 tests that gives different AI assistants the same memory and rules.",
        "Ran a team of agents that planned, built, tested and reviewed software for about three weeks: 1,229 tasks and 265 questions, 9 of which needed me. The agent that builds something never approves it.",
    ]),
    "platform": ("My agent platform, 2026 to now", [
        "Designed a supervisor that runs agents and scripts unattended: schedules, retries, time limits, a log for every run and a watch for jobs that go quiet. From 11 to 29 December 2026 it started 40,711 jobs, most of them small checks; 1.2% failed, and 48 of the 50 problems it raised are cleared.",
        "Incident, 12 December: the disk was nearly full. The supervisor held back heavy jobs and raised it; they resumed 73 minutes later.",
        "Limits in code: an agent starts only if memory and the usage budget allow it, and commits that contain keys are blocked.",
        "Built an MCP server with 12 tools and 39 tests that gives different AI assistants the same memory and rules.",
        "Ran a team of agents for about three weeks: 1,229 tasks and 265 questions, 9 of which needed me. No agent approves its own work.",
    ]),
    "support": ("Support agent for a Shopify store, 2025", [
        "Reads the inbox, looks up orders in Shopify, searches the store's documents (RAG) and writes the reply. Handles only senders on an allowed list, and flags emails that need a person. Python, FastAPI, OpenAI, ChromaDB, Docker, GitLab CI.",
    ]),
    "jobs": ("Job-market data system, 2026", [
        "Collects public job posts and answers questions through a dashboard, an API and a read-only MCP server. Python, FastAPI, SQLite.",
        "Evaluation: on 67 hand-labelled job pairs, duplicate detection scores 100% precision and 90% recall. Tests fail below 95%.",
    ]),
}

EXPERIENCE = [
    ("Full Stack Engineer", "Growger", "Hybrid", "Sep 2026 to now", [
        "Work on Dalelo, an Arabic-first marketplace with tens of thousands of listings on the web and in iOS and Android apps.",
        "Built the API behind the apps (home feed, map search, reels, saved alerts, account media) and search by area.",
        "Cut avoidable map requests, and released a full redesign in eight tested stages, in three languages.",
    ], "PHP (Flynax), MySQL, JavaScript, Google Maps Platform"),
    ("Founder and Engineer", "Builderization", "Remote", "2026 to now", [
        "My studio repairs apps and automations built with AI, and builds new ones. Visitors can test a repair on the site.",
    ], "TypeScript, React 19, Node.js, GitLab CI, Linux"),
    ("Full Stack Software Engineer", "ShrubHub", "Remote, USA", "Oct 2023 to Sep 2026", [
        "Built the shop, design orders and the portals for customers, designers and installers of an online 3D garden design company.",
        "Automated phone calls with voice AI, and email with the OpenAI and Gmail APIs.",
        "Delivered more than 30 websites for local businesses in the USA through its sister brand MonetizerEngine.",
    ], "React, Node.js, PHP, MySQL, OpenAI API"),
    ("Full Stack Engineer and Product Architect", "Proitx", "UAE", "Sep 2020 to Sep 2023", [
        "Redesigned Smart Lab, a laboratory system, and led its full-stack rebuild. More than 20 laboratories use it.",
        "Connected the analyzers so results go straight into patient files. Works in Arabic, English and Turkish.",
    ], "Vue, Electron, Node.js, Express, MySQL, Figma"),
    ("Full Stack Developer", "Evntoo", "Saudi Arabia and Egypt", "Apr 2022 to Jan 2023", [
        "Built e-learning and booking platforms, from the interface to the API.",
    ], "Laravel, Angular, MySQL"),
    ("Full Stack Developer", "Yes-Soft", "Germany, remote", "May 2019 to Aug 2020", [
        "Built websites and integrations for the company's clients.",
    ], "PHP, WordPress, MySQL"),
]

SKILLS = [
    ("AI", "AI agents, LLM integration (Claude, OpenAI, Gemini), tool calling, MCP, RAG, evaluation, structured output, human approval steps, observability, Claude Code"),
    ("Back end", "Python, FastAPI, Node.js, Express, NestJS, PHP, Laravel, REST APIs, PostgreSQL, MySQL, SQLite, Redis"),
    ("Front end", "TypeScript, JavaScript, React, Next.js, Vue, Astro, Tailwind CSS, Figma, right-to-left interfaces"),
    ("Delivery", "Linux, nginx, Docker, GitHub Actions, GitLab CI, Playwright, automated tests, monitoring, backups"),
]

HOW = "I direct AI coding agents for most of the typing, and own the design, the tests and the decision to release."
VARIANTS = {
    "ai-product-engineer": ("Full-Stack AI Product Engineer",
        "I put AI agents to work in real businesses: the agent, the software around it, and the point where it stops and asks a person. "
        "More than seven years of shipping software end to end for companies in the USA, the Gulf and Europe. " + HOW, ["system", "support", "jobs"]),
    "forward-deployed": ("Forward Deployed Engineer, AI and Full-Stack",
        "I work directly with the people who do the job today, find the step that costs them most, and ship the system that takes it over. "
        "More than seven years of shipping software for companies in the USA, the Gulf and Europe. I work in Arabic and English. " + HOW, ["support", "system", "jobs"]),
    "ai-platform": ("AI Platform Engineer",
        "I build and run the layer under AI agents: scheduling, limits, logs, evaluation, and the point where a person decides. "
        "More than seven years of shipping software for companies in the USA, the Gulf and Europe. " + HOW, ["platform", "jobs", "support"]),
    "full-stack": ("Senior Full-Stack Engineer, AI Integration",
        "More than seven years of shipping web platforms, desktop software and APIs, from the design to the server, for companies in the USA, "
        "the Gulf and Europe. I also build the AI features inside them. " + HOW, ["support", "jobs", "system"]),
}

CSS = """
@font-face { font-family: A; src: url(FONT) format("woff2"); font-weight: 200 800; }
@page { size: A4; margin: 9mm 13mm 7mm; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font: 400 8.8pt/1.3 A, "Segoe UI", sans-serif; color: #1b1266; }
a { color: inherit; text-decoration: none; }
h1 { font-size: 23pt; color: #2a1f8f; line-height: 1; font-weight: 750; letter-spacing: -0.02em; }
.role { font-size: 12.5pt; font-weight: 700; margin: 3px 0 5px; }
.contact { display: flex; flex-wrap: wrap; gap: 1px 16px; }
h2 { font-size: 12pt; font-weight: 750; letter-spacing: -0.01em; margin: 9px 0 3px; color: #2a1f8f; }
h3 { font-size: 9.6pt; font-weight: 700; }
.job { margin-top: 4.5px; break-inside: avoid; }
.head { display: flex; justify-content: space-between; gap: 10px; }
ul { padding-left: 13px; margin-top: 2px; }
li { margin-top: 0.5px; }
dl { display: grid; grid-template-columns: 22mm 1fr; gap: 1px 8px; }
dt { font-weight: 700; }
"""


def render(title, summary, lead):
    e = html.escape
    items = lambda xs: "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"
    ai = "".join(f'<div class="job"><h3>{e(AI_WORK[k][0])}</h3>{items(AI_WORK[k][1])}</div>' for k in lead)
    jobs = "".join(f'<div class="job"><div class="head"><h3>{e(r)}, {e(c)}</h3><p>{e(d)}</p></div><p>{e(w)}. {e(s)}.</p>{items(b)}</div>'
                   for r, c, w, d, b, s in EXPERIENCE)
    skills = "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in SKILLS)
    contact = "".join(f'<a href="{u}">{e(t)}</a>' for t, u in CONTACT)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Ahmad Bayrakdar, CV</title>
<style>{CSS.replace("FONT", FONT_URL)}</style></head><body>
<header><h1>Ahmad Bayrakdar</h1><p class="role">{e(title)}</p><p class="contact">{contact}</p><p>{e(PLACE)}</p></header>
<h2>Summary</h2><p>{e(summary)}</p>
<h2>AI work</h2>{ai}
<h2>Experience</h2>{jobs}
<h2>Skills</h2><dl>{skills}</dl>
<h2>Education and languages</h2><p>BSc Computer Engineering, International University for Science and Technology, Damascus, 2015 to 2021.</p>
<p>Arabic (native), English (professional).</p>
</body></html>"""


if __name__ == "__main__":
    import base64
    FONT_URL = "data:font/woff2;base64," + base64.b64encode(open(FONT, "rb").read()).decode()
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        pg = b.new_page()
        for name, v in VARIANTS.items():
            pg.set_content(render(*v), wait_until="load")
            pg.evaluate("document.fonts.ready")
            pg.pdf(path=os.path.join(OUT, f"Ahmad-Bayrakdar-CV-{name}.pdf"), format="A4", print_background=True, prefer_css_page_size=True)
            raw = open(os.path.join(OUT, f"Ahmad-Bayrakdar-CV-{name}.pdf"), "rb").read()
            print("built", name, "pages:", raw.count(b"/Type /Page") - raw.count(b"/Type /Pages"), flush=True)
        if "--publish" in sys.argv:
            shutil.copy2(os.path.join(OUT, "Ahmad-Bayrakdar-CV-ai-product-engineer.pdf"), os.path.join(ROOT, "public", "Ahmad-Bayrakdar-CV.pdf"))
            print("published", flush=True)
        # Closing this Chromium build can hang, so end the whole process tree instead.
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(os.getpid())], capture_output=True)
