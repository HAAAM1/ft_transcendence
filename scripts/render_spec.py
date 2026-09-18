"""Build the static product overview from LMS_IDEA.md (standard library only)."""
from pathlib import Path
import html
import re

ROOT = Path(__file__).resolve().parents[1]

def inline(text):
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html.escape(text))

source = (ROOT / 'LMS_IDEA.md').read_text().splitlines()
sections = []
intro = []
current = None
for line in source:
    if line.startswith('# '):
        title = line[2:]
    elif line.startswith('## '):
        current = {'title': line[3:], 'intro': [], 'features': []}
        sections.append(current)
    elif line.startswith('- '):
        current['features'].append(line[2:])
    elif line.strip():
        (current['intro'] if current else intro).append(line)

visual_source = (ROOT / 'scripts/visuals.html').read_text()
visuals = {name: content.strip() for name, content in re.findall(r'<!-- (STUDENT|JOURNEY|TUTOR|ANALYTICS) -->(.*?)(?=<!--|\Z)', visual_source, re.S)}
parts = []
for n, section in enumerate(sections):
    label = section['title']
    if ' / ' in label:
        number, label = label.split(' / ', 1)
        heading = f'<span class="number">{number}</span><h2>{inline(label)}</h2>'
    else:
        heading = f'<h2>{inline(label)}</h2>'
    features = ''.join(f'<li>{inline(item)}</li>' for item in section['features'])
    description = ''.join(f'<p>{inline(p)}</p>' for p in section['intro'])
    kind = 'roles' if n == 0 else 'journey' if n == len(sections)-1 else 'features'
    parts.append(f'<section id="section-{n}" class="{kind}"><div class="section-heading">{heading}</div>{description}<ul>{features}</ul></section>')
    if n == 0:
        parts.append(visuals['JOURNEY'])
    elif n == 4:
        parts.append(visuals['TUTOR'])
    elif n == 7:
        parts.append(visuals['ANALYTICS'])

page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="An intelligent learning platform: the product idea and detailed features for students, teachers, and administrators.">
<title>{html.escape(title)} — Idea &amp; features</title>
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="styles.css">
</head>
<body>
<a class="skip-link" href="#content">Skip to content</a>
<header class="site-header"><a href="#">Course &amp; Media</a><nav><a href="#ui-examples">UI concepts</a><a href="#section-1">Features</a><span>PRODUCT IDEA / LMS</span></nav></header>
<main id="content">
<div class="hero"><p class="eyebrow">LEARN · ASK · DISCUSS · PROGRESS</p><h1>Intelligent Course<br>&amp; Media Platform<span>.</span></h1><p class="intro">{' '.join(inline(p) for p in intro)}</p></div>
{visuals['STUDENT']}
{''.join(parts)}
</main>
<footer>Intelligent Course &amp; Media Platform <span>Idea &amp; features</span></footer>
</body>
</html>
'''
(ROOT / 'index.html').write_text(page)
print(f'Rendered {len(sections)} sections and {sum(len(s["features"]) for s in sections)} feature / journey entries.')
