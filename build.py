#!/usr/bin/env python3
"""Generate single-file static nav page from Dashy conf.yml backup.
No external requests: links embedded, letter avatars, inline CSS/JS.
Usage: python3 build.py [conf.yml] [out.html]
"""
import html, sys, hashlib
from pathlib import Path
import yaml

conf_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home()/"workspace/backups/dashy/conf-20261220-0051.yml"
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).with_name("index.html")
d = yaml.safe_load(conf_path.read_text(encoding="utf-8"))
info = d.get("pageInfo") or {}
title = info.get("title") or "导航"
desc = info.get("description") or ""

def esc(s): return html.escape(str(s or ""), quote=True)
def hue(s): return int(hashlib.md5(str(s).encode()).hexdigest()[:4], 16) % 360
def letter(t):
    t = str(t or "?").strip()
    return esc(t[0].upper() if t else "?")

sections_html, total = [], 0
for sec in d.get("sections") or []:
    items = sec.get("items") or []
    total += len(items)
    cards = []
    for it in items:
        t, u = it.get("title") or it.get("url") or "", it.get("url") or "#"
        de = it.get("description") or ""
        cards.append(
            f'<a class="card" href="{esc(u)}" target="_blank" rel="noopener noreferrer" '
            f'data-search="{esc((t+" "+de+" "+u).lower())}">'
            f'<span class="avatar" style="--h:{hue(t)}">{letter(t)}</span>'
            f'<span class="meta"><span class="name">{esc(t)}</span>'
            + (f'<span class="desc">{esc(de)}</span>' if de and de != t else "")
            + "</span></a>")
    sections_html.append(
        f'<section class="section"><h2>{esc(sec.get("name"))} <span class="count">{len(items)}</span></h2>'
        f'<div class="grid">{"".join(cards)}</div></section>')

page = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<style>
:root{{--bg:#0f1115;--card:#1a1e27;--card2:#222836;--text:#e8ebf2;--muted:#9aa3b5;--border:#2a3040;--accent:#6ea8fe}}
@media(prefers-color-scheme:light){{:root{{--bg:#f4f6fa;--card:#fff;--card2:#eef2f8;--text:#1c2333;--muted:#5b6577;--border:#dde3ee}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif}}
header{{max-width:1100px;margin:0 auto;padding:36px 20px 8px;text-align:center}}
h1{{margin:0 0 8px;font-size:28px}}.sub{{color:var(--muted);margin:0 0 20px}}
#search{{width:min(560px,100%);padding:12px 16px;border-radius:12px;border:1px solid var(--border);background:var(--card);color:var(--text);font-size:16px;outline:none}}
#search:focus{{border-color:var(--accent)}}
main{{max-width:1100px;margin:0 auto;padding:12px 20px 48px}}
.section h2{{font-size:17px;margin:28px 0 12px}}.count{{color:var(--muted);font-weight:400;font-size:13px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}}
.card{{display:flex;gap:12px;align-items:center;padding:14px;border:1px solid var(--border);border-radius:14px;background:var(--card);color:inherit;text-decoration:none}}
.card:hover{{background:var(--card2);border-color:var(--accent)}}
.avatar{{flex:0 0 40px;width:40px;height:40px;border-radius:10px;display:grid;place-items:center;font-weight:700;color:#fff;background:hsl(var(--h) 55% 45%)}}
.meta{{min-width:0;display:flex;flex-direction:column}}.name{{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.desc{{color:var(--muted);font-size:13px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
#empty{{display:none;text-align:center;color:var(--muted);padding:40px 0}}
footer{{text-align:center;color:var(--muted);font-size:13px;padding:0 20px 32px}}
button{{padding:9px 16px;border-radius:10px;border:1px solid var(--border);background:var(--card);color:var(--text);cursor:pointer;font-size:14px}}
button:hover{{border-color:var(--accent)}}
#addForm{{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin-top:12px}}
#addForm[hidden]{{display:none}}
#addForm input{{padding:10px 12px;border-radius:10px;border:1px solid var(--border);background:var(--card);color:var(--text);font-size:14px}}
.card{{position:relative}}.del{{position:absolute;top:6px;right:6px;padding:2px 8px;font-size:12px;border-radius:8px}}
</style></head><body>
<header><h1>{esc(title)}</h1><p class="sub">{esc(desc)}</p>
<input id="search" type="search" placeholder="搜索链接…（共 {total} 个）" autocomplete="off">
<p><button id="addBtn" type="button">＋ 添加链接</button></p>
<form id="addForm" hidden>
<input id="fTitle" placeholder="标题" required>
<input id="fUrl" placeholder="https://…" required>
<input id="fCat" placeholder="分类（可填新分类）" list="cats">
<datalist id="cats">{''.join(f'<option value="{esc(s.get("name"))}">' for s in (d.get("sections") or []))}</datalist>
<button type="submit">保存</button><button type="button" id="cancelBtn">取消</button>
</form></header>
<main id="main">{''.join(sections_html)}<p id="empty">没有匹配的链接</p></main>
<footer>静态导航 · {total} 个链接 · 单文件无外部请求</footer>
<script>
const q=document.getElementById('search'),empty=document.getElementById('empty');
q.addEventListener('input',()=>{{const v=q.value.trim().toLowerCase();let any=false;
document.querySelectorAll('.section').forEach(s=>{{let vis=false;
s.querySelectorAll('.card').forEach(c=>{{const ok=!v||c.dataset.search.includes(v);c.style.display=ok?'':'none';if(ok)vis=true;}});
s.style.display=vis?'':'none';if(vis)any=true;}});
empty.style.display=any?'none':'block';}});
document.addEventListener('keydown',e=>{{if(e.key==='/'&&document.activeElement!==q){{e.preventDefault();q.focus();}}}});
</script></body></html>
"""
out_path.write_text(page, encoding="utf-8")
print(f"wrote {out_path} {len(page.encode())} bytes, {total} links, {len(sections_html)} sections")
