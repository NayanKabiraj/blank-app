"""One HTML page that compares the five thumbnails and shows what the research found. Pictures are linked, so the folder can be moved as a whole."""
import json
import os
from pathlib import Path

from jinja2 import Environment

T = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{{p.title}}: thumbnails</title>
<style>body{margin:0;background:#0f1512;color:#e9ece6;font:16px/1.5 system-ui,sans-serif}main{max-width:1180px;margin:auto;padding:16px}h1,h2{line-height:1.2;text-wrap:balance}
.g{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr))}.c{background:#1a231d;border-radius:8px;overflow:hidden}.c img{width:100%;display:block}.c>div{padding:12px}
.m{color:#a8b5a7;font-size:14px}.b{height:6px;background:#2c3a30;border-radius:3px}.b i{display:block;height:6px;border-radius:3px;background:#e0a53b}.j i{background:#6fa3c8}table{width:100%;border-collapse:collapse;font-size:14px}
td,th{padding:4px 8px;text-align:left;border-bottom:1px solid #2c3a30;font-variant-numeric:tabular-nums}.w{overflow-x:auto}.ph{display:flex;gap:8px;flex-wrap:wrap}.ph img{width:168px}summary{cursor:pointer}pre{white-space:pre-wrap}.bad{color:#f0a48c}a{color:#e0c27b}</style>
<main><h1>{{p.title}}</h1><p class="m">{{p.animal}}, {{p.location}}. Pictures: {{backend}}.{% if dry %} <b class="bad">Test run: these are test cards, not generated pictures.</b>{% endif %}</p>
<h2>The five, best first</h2><div class="g">{% for t in thumbs %}<div class="c"><a href="{{t.rel}}"><img src="{{t.rel}}" alt="{{t.headline}}"></a><div><b>{{t.rank}}. {{t.name}}: {{t.total}} of 100</b><br><span class="m">"{{t.headline}}". {{t.source}}</span>
{% for k,v in t.scores.items() %}<div class="m">{{k.replace('_',' ')}} {{v}} / {{weights[k]}}{{' (judged by a model)' if k in judged}}</div><div class="b {{'j' if k in judged}}"><i style="width:{{100*v/weights[k]}}%"></i></div>{% endfor %}
{% if t.problems %}<p class="bad">{{t.problems|join('; ')}}</p>{% endif %}<details><summary>Fact, prompt and measurements</summary><p>From the script: {{t.fact}}</p>{% if t.note %}<p class="bad">{{t.note}}</p>{% endif %}<p>{{t.prompt}}</p><p class="m">Not wanted: {{t.negative}}</p><pre class="m">{{t.metrics|tojson(indent=1)}}</pre></details></div></div>{% endfor %}</div>
<h2>On a phone</h2><div class="ph">{% for t in thumbs %}<img src="{{t.rel}}" alt="">{% endfor %}</div>
<p class="m">Yellow bars are measured in the picture. Blue bars are a model's opinion. Neither predicts click-through rate.</p>
{% if errors %}<h2>What went wrong</h2><ul class="bad">{% for e in errors %}<li>{{e}}</li>{% endfor %}</ul>{% endif %}
<h2>The story</h2><table>{% for k in ['conflict','mystery','history','tension','visual'] %}<tr><th>{{k}}</th><td>{{story[k] or 'not in the script'}}</td></tr>{% endfor %}<tr><th>other animals</th><td>{{story.secondary|join(', ') or 'none'}}</td></tr></table>
<h2>Other videos on this subject</h2><p>{{research.found}} videos, source: {{research.source}}. {{research.analysis.note}}.</p>{% for e in research.errors %}<p class="bad">{{e}}</p>{% endfor %}<ul>{% for a in research.analysis.advice %}<li>{{a}}</li>{% endfor %}</ul>
{% if research.text %}<h3>Words</h3><p>{{research.text.note}}. {{research.text.sample}} videos. Words on the thumbnails that ran ahead: {{research.text.words_on_thumbnail}}.</p><table><tr><th>in title or thumbnail</th><th>ran ahead</th><th>others</th></tr>{% for k,v in research.text.hooks.items() %}<tr><td>{{k}}</td><td>{{v.ahead}}</td><td>{{v.others}}</td></tr>{% endfor %}</table><p class="m">People type: {{research.text.searches[:12]|join(', ') or 'no suggestions'}}</p><p class="m">Ran ahead: {% for v in research.text.ahead %}{{v.title}} ({{v.ahead}}x){{'; ' if not loop.last}}{% endfor %}</p>{% endif %}
<div class="w"><table><tr><th></th><th>title</th><th>views</th><th>a day</th><th>per subscriber</th><th>against this set</th></tr>{% for v in videos[:24] %}<tr><td><img src="{{v.thumbnail_url}}" width="120" loading="lazy" alt=""></td><td><a href="{{v.url}}">{{v.title}}</a><br><span class="m">{{v.channel}}</span></td>
<td>{{'{:,}'.format(v.views) if v.views is not none else '-'}}</td><td>{{v.views_per_day or '-'}}</td><td>{{v.views_per_sub or '-'}}</td><td>{{v.relative or '-'}}</td></tr>{% endfor %}</table></div><p class="m">Thumbnails of others are shown for comparison only and are never used as material. Views are not click-through rate.</p></main></html>"""


def write(folder: Path, project: dict, story: dict, thumbs: list[dict], videos: list[dict], research: dict, errors: list[str], cfg: dict, backend: str) -> Path:
    from analysis.scoring import JUDGED
    for t in thumbs:
        t["rel"] = os.path.relpath(t["path"], folder).replace("\\", "/")
    f = folder / "report.html"
    f.write_text(Environment(autoescape=True).from_string(T).render(p=project, story=story, thumbs=thumbs, videos=videos, research=research, errors=errors, weights=cfg["scoring"], judged=JUDGED, backend=backend, dry=backend == "dry-run"), encoding="utf-8")
    keep = ("rank", "concept", "name", "headline", "total", "scores", "problems", "source", "prompt", "negative", "seed", "backend", "path", "fact", "note", "attempt", "metrics")
    (folder / "result.json").write_text(json.dumps({"project": project, "story": {k: v for k, v in story.items() if k != "text"}, "research": research, "errors": errors, "thumbnails": [{k: t.get(k) for k in keep} for t in thumbs]}, ensure_ascii=False, indent=1), encoding="utf-8")
    return f
