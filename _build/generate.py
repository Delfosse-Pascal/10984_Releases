#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Générateur statique idempotent pour F:/Public_Folder/10984_Releases.
Lance: python _build/generate.py
"""
import hashlib
import html
import json
import os
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "_build"
MENU_FILE = BUILD / "_menu_targets.json"

EXT_IMG = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp"}
EXT_AUDIO = {".mp3", ".ogg", ".wav", ".m4a", ".flac", ".aac", ".opus"}
EXT_VIDEO = {".mp4", ".webm", ".mov", ".ogv"}
EXT_3D = {".gltf", ".glb", ".obj", ".stl", ".fbx"}
EXT_CUR = {".cur", ".ani"}
EXT_ICO = {".ico"}
EXT_MEDIA = EXT_IMG | EXT_AUDIO | EXT_VIDEO | EXT_3D | EXT_CUR | EXT_ICO

PAGE_SIZE = 50
EXCLUDED_DIRS = {"_build", ".git", ".idea", "__pycache__"}

# ---------------------------------------------------------------- helpers ----

def media_kind(ext: str) -> str:
    e = ext.lower()
    if e in EXT_IMG: return "image"
    if e in EXT_AUDIO: return "audio"
    if e in EXT_VIDEO: return "video"
    if e in EXT_3D: return "3d"
    if e in EXT_CUR: return "cursor"
    if e in EXT_ICO: return "icon"
    return "other"

def human_size(n: int) -> str:
    if n < 1024: return f"{n} o"
    if n < 1024 * 1024: return f"{n/1024:.1f} Ko"
    return f"{n/(1024*1024):.2f} Mo"

def stable_hash(s: str) -> int:
    return int(hashlib.md5(s.encode("utf-8")).hexdigest(), 16)

def label_from(name: str) -> str:
    return name.replace("_", " ").strip()

def url_quote_path(parts):
    return "/".join(quote(p, safe="") for p in parts)

def rel_url(from_file: Path, to: Path) -> str:
    rel = os.path.relpath(to, from_file.parent)
    parts = rel.replace("\\", "/").split("/")
    return url_quote_path(parts)

def is_excluded(p: Path) -> bool:
    return any(part in EXCLUDED_DIRS or part.startswith("_") for part in p.relative_to(ROOT).parts)

def list_subdirs(d: Path):
    return sorted(
        [c for c in d.iterdir() if c.is_dir() and not is_excluded(c)],
        key=lambda p: p.name.lower(),
    )

def list_media_files(d: Path):
    return sorted(
        [c for c in d.iterdir() if c.is_file() and c.suffix.lower() in EXT_MEDIA],
        key=lambda p: (p.name.lower(), p.name),
    )

def has_any_media(d: Path) -> bool:
    if not d.is_dir() or is_excluded(d):
        return False
    for c in d.iterdir():
        if c.is_file() and c.suffix.lower() in EXT_MEDIA:
            return True
        if c.is_dir() and has_any_media(c):
            return True
    return False

# ---------------------------------------------------------------- palettes ----

PALETTES = [
    ("#1a2c5b", "#5a6890", "#c0c5cc", "#f5f7fa"),
    ("#0c1a3d", "#3a4a6b", "#a8b0c0", "#e8ecf2"),
    ("#15234a", "#4a5a7a", "#c8ccd6", "#ffffff"),
    ("#0e1838", "#2c3c64", "#a0a8b8", "#dde2ea"),
    ("#1d2e58", "#6a7898", "#cfd4dc", "#f8faff"),
    ("#08122c", "#243460", "#9aa4b8", "#eef1f7"),
    ("#162446", "#3e4e72", "#b4bbc8", "#f0f3fa"),
    ("#0a1530", "#1e2e54", "#8a93a8", "#d8dde6"),
]
SHAPES = ["rect", "carre", "rond", "hexa", "losange", "trapeze"]

def palette_for(path: Path):
    return PALETTES[stable_hash("p|" + str(path)) % len(PALETTES)]

def shape_for(path: Path):
    return SHAPES[stable_hash("s|" + str(path)) % len(SHAPES)]

# ---------------------------------------------------------------- templates ----

EXTERNAL_HEAD = '''<link rel="canonical" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.png" type="image/png">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.ico" type="image/x-icon">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/style.css" onerror="this.remove()">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/basedusite.css" onerror="this.remove()">
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/script.js" defer onerror="this.remove()"></script>'''

SOCIAL_LINKS = [
    ("https://fr.pinterest.com/pascal509/mes-tableaux-tous-genre/", "Pinterest"),
    ("https://www.flickr.com/photos/delfossepascal", "Flickr"),
    ("https://www.tumblr.com/lestoilesdepascal", "Tumblr"),
    ("https://x.com/PascalDelfossee", "X"),
    ("https://www.youtube.com/c/DelfossePascal", "YouTube"),
]

def menu_html(menu_targets):
    items = []
    for i, e in enumerate(menu_targets["entries"]):
        cls = ' class="active"' if i == 0 else ""
        items.append(
            f'<li{cls}><a href="{html.escape(e["href"])}" target="_blank" rel="noopener">{html.escape(e["label"])}</a></li>'
        )
    return (
        '<nav class="main-menu" style="display:flex !important;justify-content:center !important;'
        'align-items:center !important;width:100% !important;margin:0 auto !important;float:none !important;">'
        '<ul style="display:flex !important;flex-wrap:wrap !important;justify-content:center !important;'
        'align-items:center !important;list-style:none !important;padding:0 !important;margin:0 auto !important;'
        'gap:6px !important;width:auto !important;">'
        + "".join(items)
        + "</ul></nav>"
    )

def social_html():
    items = "".join(
        f'<li><a href="{html.escape(href)}" target="_blank" rel="noopener">{html.escape(label)}</a></li>'
        for href, label in SOCIAL_LINKS
    )
    return (
        '<nav class="social-menu" style="display:flex !important;justify-content:center !important;'
        'align-items:center !important;width:100% !important;margin:0 auto !important;float:none !important;">'
        '<ul style="display:flex !important;flex-wrap:wrap !important;justify-content:center !important;'
        'align-items:center !important;list-style:none !important;padding:0 !important;margin:0 auto !important;'
        'gap:8px !important;width:auto !important;">'
        + items
        + "</ul></nav>"
    )

def toolbar_html(home_url: str, musique_url: str):
    return (
        '<header class="toolbar" style="display:flex !important;justify-content:center !important;'
        'align-items:center !important;width:100% !important;margin:0 auto !important;float:none !important;'
        'flex-wrap:wrap !important;gap:8px !important;padding:10px !important;">'
        '<a id="btn-musique" class="btn btn-musique" '
        'href="' + html.escape(musique_url) + '" '
        'target="lecteurMusique" '
        'rel="noopener" '
        'data-musique-url="' + html.escape(musique_url) + '">Musique</a>'
        '<button type="button" id="btn-police" class="btn btn-police">Police</button>'
        '<a class="btn btn-accueil" href="' + html.escape(home_url) + '">Accueil</a>'
        '<button type="button" id="btn-theme" class="btn btn-theme">Mode</button>'
        '</header>'
    )

INLINE_JS = r"""
(function(){
  function setStyle(el,styles){if(!el)return;for(var k in styles){el.style.setProperty(k,styles[k],'important');}}
  function $(s,r){return (r||document).querySelector(s);}
  function $all(s,r){return (r||document).querySelectorAll(s);}

  // ---- triple-verrou centrage (one-shot, idempotent) -----------------------
  function centerMenus(){
    var sels=['nav.main-menu','nav.social-menu','header.toolbar'];
    sels.forEach(function(s){
      var el=document.querySelector(s);
      setStyle(el,{display:'flex',
                   'justify-content':'center',
                   'align-items':'center',
                   'width':'100%',
                   'margin':'0 auto',
                   'float':'none'});
      var ul=el && el.querySelector('ul');
      setStyle(ul,{display:'flex',
                   'flex-wrap':'wrap',
                   'justify-content':'center',
                   'align-items':'center',
                   'list-style':'none',
                   'padding':'0',
                   'margin':'0 auto',
                   'gap':'6px'});
    });
  }
  if(document.readyState==='loading'){
    document.addEventListener('DOMContentLoaded',centerMenus,{once:true});
  }else{ centerMenus(); }

  // ---- storage helpers -----------------------------------------------------
  function lsGet(k){ try{return localStorage.getItem(k);}catch(e){return null;} }
  function lsSet(k,v){ try{localStorage.setItem(k,v);}catch(e){} }

  // ---- police cycle --------------------------------------------------------
  var FONTS=[
    {n:"Calligraphie", v:"'Special Elite', Georgia, serif"},
    {n:"Courier",      v:"'Courier New', Courier, monospace"},
    {n:"Georgia",      v:"Georgia, serif"},
    {n:"Trebuchet",    v:"'Trebuchet MS', sans-serif"},
    {n:"Verdana",      v:"Verdana, Geneva, sans-serif"}
  ];
  function applyFont(idx){
    var f=FONTS[idx % FONTS.length];
    document.documentElement.style.setProperty('--app-font', f.v);
    document.body.style.fontFamily = f.v;
    var btn=document.getElementById('btn-police');
    if(btn) btn.textContent='Police: '+f.n;
  }
  var fidx=parseInt(lsGet('font-idx')||'0',10);
  if(isNaN(fidx)||fidx<0||fidx>=FONTS.length) fidx=0;
  applyFont(fidx);

  // ---- theme ---------------------------------------------------------------
  function applyTheme(t){
    document.documentElement.setAttribute('data-theme',t);
    var b=document.getElementById('btn-theme');
    if(b) b.textContent = (t==='dark'?'☼ Mode jour':'☾ Mode nuit');
  }
  applyTheme(lsGet('theme')||'dark');

  // ---- lightbox ------------------------------------------------------------
  var lb=null, lbImg=null, lbCap=null, lbIdx=0, images=[];
  function buildLightbox(){
    if(lb) return;
    lb=document.createElement('div');
    lb.className='lightbox hidden';
    lb.id='lightbox';
    setStyle(lb,{position:'fixed',inset:'0',background:'rgba(0,0,0,0.92)',
                 display:'none','justify-content':'center','align-items':'center','z-index':'9999'});
    lb.innerHTML='<button type="button" class="lb-close" aria-label="Fermer" '+
      'style="position:absolute;top:18px;right:18px;font-size:36px;line-height:1;'+
      'background:linear-gradient(135deg,#f5f7fa,#c0c5cc);color:#0a0e1f;border:2px solid #f5f7fa;'+
      'border-radius:50%;width:60px;height:60px;cursor:pointer;font-weight:700;'+
      'box-shadow:0 0 22px rgba(245,247,250,0.65)">&times;</button>'+
      '<button type="button" class="lb-prev" aria-label="Précédent" '+
      'style="position:absolute;left:18px;top:50%;transform:translateY(-50%);font-size:34px;line-height:1;'+
      'background:linear-gradient(135deg,#f5f7fa,#c0c5cc);color:#0a0e1f;border:2px solid #f5f7fa;'+
      'border-radius:50%;width:64px;height:64px;cursor:pointer;font-weight:700;'+
      'box-shadow:0 0 22px rgba(245,247,250,0.65)">&#9664;</button>'+
      '<button type="button" class="lb-next" aria-label="Suivant" '+
      'style="position:absolute;right:18px;top:50%;transform:translateY(-50%);font-size:34px;line-height:1;'+
      'background:linear-gradient(135deg,#f5f7fa,#c0c5cc);color:#0a0e1f;border:2px solid #f5f7fa;'+
      'border-radius:50%;width:64px;height:64px;cursor:pointer;font-weight:700;'+
      'box-shadow:0 0 22px rgba(245,247,250,0.65)">&#9654;</button>'+
      '<figure style="margin:0;text-align:center;max-width:92vw;max-height:92vh;display:flex;'+
      'flex-direction:column;align-items:center;justify-content:center;gap:8px">'+
      '<img alt="" style="max-width:92vw;max-height:80vh;object-fit:contain;background:#fff;border-radius:8px">'+
      '<figcaption style="color:#fff;font-size:14px;word-break:break-all;max-width:90vw"></figcaption>'+
      '</figure>';
    document.body.appendChild(lb);
    lbImg=lb.querySelector('img');
    lbCap=lb.querySelector('figcaption');
  }
  function refreshImages(){
    images=[].slice.call($all('.tile-image img[data-full]'));
  }
  function openLb(i){
    buildLightbox(); refreshImages();
    if(!images.length) return;
    lbIdx=((i%images.length)+images.length)%images.length;
    var img=images[lbIdx];
    lbImg.src=img.getAttribute('data-full');
    lbImg.alt=img.alt||'';
    lbCap.textContent=img.alt||'';
    setStyle(lb,{display:'flex'}); lb.classList.remove('hidden');
  }
  function closeLb(){ if(!lb)return; setStyle(lb,{display:'none'}); lb.classList.add('hidden'); }
  function navLb(d){ if(!images.length)return; openLb(lbIdx+d); }

  // ---- single delegated click handler --------------------------------------
  document.addEventListener('click', function(e){
    var t=e.target;
    // walk up chain
    var btnTheme=t.closest && t.closest('#btn-theme');
    if(btnTheme){
      var cur=document.documentElement.getAttribute('data-theme')||'light';
      var nxt= cur==='light'?'dark':'light';
      applyTheme(nxt); lsSet('theme',nxt); e.preventDefault(); return;
    }
    var btnFont=t.closest && t.closest('#btn-police');
    if(btnFont){
      fidx=(fidx+1)%FONTS.length; applyFont(fidx); lsSet('font-idx',String(fidx));
      e.preventDefault(); return;
    }
    var btnMus=t.closest && t.closest('#btn-musique');
    if(btnMus){
      var u=btnMus.getAttribute('data-musique-url') || btnMus.getAttribute('href');
      try {
        var w=window.open(u,'lecteurMusique','width=520,height=620,scrollbars=yes,resizable=yes');
        if(w){ try{ w.focus(); }catch(_){} e.preventDefault(); }
      } catch(_) { /* laisse l'ancre s'ouvrir via target=lecteurMusique */ }
      return;
    }
    var lbCl=t.closest && t.closest('.lb-close');
    if(lbCl){ closeLb(); e.preventDefault(); return; }
    var lbPv=t.closest && t.closest('.lb-prev');
    if(lbPv){ navLb(-1); e.preventDefault(); return; }
    var lbNx=t.closest && t.closest('.lb-next');
    if(lbNx){ navLb(1); e.preventDefault(); return; }
    if(lb && t===lb){ closeLb(); e.preventDefault(); return; }
    var tile=t.closest && t.closest('.tile-image');
    if(tile){
      refreshImages();
      var img=tile.querySelector('img[data-full]');
      var i=images.indexOf(img);
      if(i>=0){ openLb(i); e.preventDefault(); }
      return;
    }
  });

  document.addEventListener('keydown', function(e){
    if(!lb || lb.classList.contains('hidden')) return;
    if(e.key==='Escape'){ closeLb(); }
    else if(e.key==='ArrowLeft'){ navLb(-1); }
    else if(e.key==='ArrowRight'){ navLb(1); }
  });
})();
"""

def page_skeleton(title, head_extra_css, body_inner, home_rel, musique_rel, menu_targets, accent):
    a, b, c, d = accent
    css = f"""
:root {{
  --c1: {a}; --c2: {b}; --c3: {c}; --c4: {d};
  --app-font: 'Special Elite', Georgia, serif;
  --bg: #0a0e1f; --fg: #e8ecf2; --card: #131a2e; --border: #2a3450;
  --moon-glow: #c0c5cc;
}}
html[data-theme="light"] {{
  --bg: #e6ecf5; --fg: #0a0e1f; --card: #f5f7fa; --border: #8a93a8;
  --moon-glow: #1a2c5b;
}}
* {{ box-sizing: border-box; }}
html, body {{ margin:0; padding:0; color: var(--fg);
  font-family: var(--app-font); transition: background .25s, color .25s; }}
body {{
  background:
    radial-gradient(2px 2px at 12% 18%, #f5f7fa, transparent 60%),
    radial-gradient(1px 1px at 27% 42%, #c0c5cc, transparent 60%),
    radial-gradient(1.5px 1.5px at 44% 12%, #ffffff, transparent 60%),
    radial-gradient(1px 1px at 62% 26%, #c0c5cc, transparent 60%),
    radial-gradient(2px 2px at 78% 8%, #f5f7fa, transparent 60%),
    radial-gradient(1px 1px at 88% 36%, #c0c5cc, transparent 60%),
    radial-gradient(1.5px 1.5px at 18% 64%, #ffffff, transparent 60%),
    radial-gradient(1px 1px at 35% 82%, #c0c5cc, transparent 60%),
    radial-gradient(2px 2px at 56% 70%, #f5f7fa, transparent 60%),
    radial-gradient(1px 1px at 72% 88%, #c0c5cc, transparent 60%),
    radial-gradient(1.5px 1.5px at 92% 76%, #ffffff, transparent 60%),
    radial-gradient(ellipse at 80% 14%, rgba(192,197,204,0.18), transparent 40%),
    linear-gradient(180deg, #050812 0%, #0a1430 35%, #0e1a3d 70%, #07101f 100%);
  background-attachment: fixed;
  min-height: 100vh;
}}
html[data-theme="light"] body {{
  background:
    radial-gradient(ellipse at 80% 14%, rgba(26,44,91,0.10), transparent 40%),
    linear-gradient(180deg, #e6ecf5 0%, #cfd6e4 60%, #b8c2d4 100%);
  background-attachment: fixed;
}}
a {{ color: inherit; }}
.main-menu a, .social-menu a, .toolbar .btn {{
  display:inline-block; padding:7px 14px; border-radius:10px;
  background: linear-gradient(135deg, var(--c1), var(--c2));
  color: var(--c4); text-decoration:none; font-size:14px; border:1px solid rgba(192,197,204,0.18); cursor:pointer;
  box-shadow: 0 2px 6px rgba(0,0,0,0.30), 0 0 0 1px rgba(192,197,204,0.05) inset;
  transition: transform .15s, box-shadow .2s;
}}
.main-menu a:hover, .social-menu a:hover, .toolbar .btn:hover {{
  transform: translateY(-2px);
  box-shadow: 0 4px 14px rgba(192,197,204,0.25), 0 0 0 1px rgba(192,197,204,0.15) inset;
}}
.main-menu li.active a {{ outline: 2px solid var(--c3); outline-offset: 1px; }}
.toolbar .btn-musique {{
  background: linear-gradient(90deg, #0a1530, #5a6890, #c0c5cc, #5a6890, #0a1530);
  background-size: 300% 100%;
  color: #f5f7fa;
  animation: musiqueGrad 7s linear infinite;
  box-shadow: 0 0 14px rgba(192,197,204,0.35);
}}
@keyframes musiqueGrad {{ from {{background-position:0% 0;}} to {{background-position:300% 0;}} }}
.page-header {{
  position: relative; overflow: hidden;
  background: linear-gradient(135deg, var(--c1) 0%, var(--c2) 40%, #2a3a6b 100%);
  padding: 32px 16px; margin: 12px auto; border-radius: 14px; max-width: 1400px;
  text-align:center; color: var(--c4);
  box-shadow: 0 8px 28px rgba(0,0,0,0.35), inset 0 0 60px rgba(192,197,204,0.06);
  border: 1px solid rgba(192,197,204,0.12);
  animation: headerIn .55s cubic-bezier(.2,.7,.2,1.1) both;
}}
@keyframes headerIn {{ from {{opacity:0; transform:translateY(-12px) scale(.98);}} to {{opacity:1; transform:none;}} }}
.page-header::before {{
  content:""; position:absolute; top:14px; right:24px; width:64px; height:64px;
  border-radius:50%;
  background:
    radial-gradient(circle at 30% 28%, rgba(0,0,0,0.15) 0 5%, transparent 6%),
    radial-gradient(circle at 62% 48%, rgba(0,0,0,0.18) 0 4%, transparent 5%),
    radial-gradient(circle at 44% 72%, rgba(0,0,0,0.12) 0 3%, transparent 4%),
    radial-gradient(circle at 70% 22%, rgba(0,0,0,0.10) 0 2.5%, transparent 3.5%),
    radial-gradient(circle at 35% 60%, rgba(0,0,0,0.10) 0 2%, transparent 3%),
    radial-gradient(circle at 35% 35%, #ffffff 0%, #c0c5cc 50%, #6a7898 100%);
  box-shadow: 0 0 32px rgba(200,210,230,0.55), 0 0 60px rgba(150,170,200,0.30),
              inset -10px -10px 18px rgba(10,14,31,0.45);
  pointer-events:none;
}}
.page-header::after {{
  content:""; position:absolute; top:0; left:-40%; width:40%; height:100%;
  background: linear-gradient(90deg, transparent, rgba(245,247,250,0.30), transparent);
  animation: headerShimmer 2.6s ease-out 1; pointer-events:none;
}}
@keyframes headerShimmer {{ from {{left:-40%;}} to {{left:120%;}} }}
.page-header h1 {{ margin:0 0 8px; font-size: clamp(22px, 4vw, 38px); position:relative; z-index:1;
  text-shadow: 0 1px 4px rgba(0,0,0,0.45); }}
.page-header p {{ position:relative; z-index:1; color: var(--c3); }}
.intro {{ max-width: 900px; margin: 8px auto; line-height: 1.5; padding: 0 16px; }}
main {{ max-width: 1400px; margin: 0 auto; padding: 8px 16px 40px; }}
.grid {{
  display:grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 14px; margin-top: 16px;
}}
.tile, .card {{
  background: var(--card); border: 1px solid var(--border);
  border-radius: 12px; padding: 8px; text-align:center; overflow:hidden;
  transition: transform .2s, box-shadow .2s, border-color .2s;
  animation: fadeIn .3s ease-in both;
  box-shadow: 0 2px 6px rgba(0,0,0,0.30);
}}
@keyframes fadeIn {{ from {{opacity:0; transform:translateY(6px);}} to {{opacity:1; transform:none;}} }}
.tile:hover, .card:hover {{
  transform: translateY(-3px);
  box-shadow: 0 8px 22px rgba(0,0,0,0.45), 0 0 14px rgba(192,197,204,0.18);
  border-color: var(--c3);
}}
.tile-image {{ cursor: zoom-in; }}
.tile img, .tile audio, .tile video {{
  max-width:100%; height: 140px; object-fit: contain; display:block; margin:auto;
  background: linear-gradient(135deg, #c0c5cc 0%, #f5f7fa 50%, #c0c5cc 100%);
  border-radius: 8px;
}}
.tile audio, .tile video {{ height: auto; background: transparent; }}
.tile .meta {{ font-size: 11px; margin-top: 6px; opacity:.85; word-break: break-all; color: var(--fg); }}
.hub-tile {{
  position: relative; overflow: hidden;
  background: linear-gradient(135deg, var(--c1), var(--c2), #2a3a6b);
  color: var(--c4); padding: 18px 10px; text-decoration:none;
  display: flex; flex-direction:column; align-items:center; justify-content:center;
  min-height: 180px; font-weight:600; isolation: isolate;
  border: 1px solid rgba(192,197,204,0.18);
  box-shadow: 0 4px 14px rgba(0,0,0,0.40), 0 0 0 1px rgba(192,197,204,0.08) inset,
              0 0 22px rgba(192,197,204,0.10);
  transition: transform .35s cubic-bezier(.2,.7,.2,1.1), box-shadow .3s, border-color .3s;
  animation: tileIn .4s ease-out both;
}}
@keyframes tileIn {{ from {{opacity:0; transform:scale(.88) translateY(8px);}} to {{opacity:1; transform:none;}} }}
.hub-tile:hover {{
  transform: translateY(-6px) scale(1.04) rotate(-1.2deg);
  box-shadow: 0 14px 32px rgba(0,0,0,0.55), 0 0 28px rgba(192,197,204,0.35),
              0 0 0 1px rgba(245,247,250,0.25) inset;
  border-color: rgba(245,247,250,0.5);
}}
.hub-tile .thumb {{
  position:absolute; inset:0; z-index:-1;
  background-size: cover; background-position: center;
  filter: brightness(.55) saturate(0.7) contrast(1.1);
  transition: transform .5s ease, filter .3s;
}}
.hub-tile:hover .thumb {{ transform: scale(1.08); filter: brightness(.75) saturate(0.9) contrast(1.15); }}
.hub-tile .label, .hub-tile .count {{
  background: rgba(10,14,31,0.62);
  color: var(--c4);
  padding: 5px 12px; border-radius: 10px;
  backdrop-filter: blur(3px);
  border: 1px solid rgba(192,197,204,0.20);
  text-shadow: 0 1px 3px rgba(0,0,0,0.6);
}}
.hub-tile .label {{ font-size: 15px; }}
.hub-tile .count {{ display:inline-block; font-size:12px; opacity:.9; margin-top:6px; }}
.hub-tile.shape-rect {{ border-radius:14px; }}
.hub-tile.shape-carre {{ border-radius:4px; aspect-ratio:1/1; }}
.hub-tile.shape-rond {{ border-radius:50%; aspect-ratio:1/1; }}
.hub-tile.shape-hexa {{ clip-path: polygon(25% 5%, 75% 5%, 100% 50%, 75% 95%, 25% 95%, 0 50%); }}
.hub-tile.shape-losange {{ clip-path: polygon(50% 0, 100% 50%, 50% 100%, 0 50%); }}
.hub-tile.shape-trapeze {{ clip-path: polygon(15% 0, 85% 0, 100% 100%, 0 100%); }}
.crumbs {{ font-size: 13px; margin: 8px 16px; }}
.crumbs a {{ text-decoration:none; padding: 3px 8px; border-radius: 6px;
  background: var(--card); border: 1px solid var(--border); color: var(--fg); }}
.crumbs a:hover {{ border-color: var(--c3); }}
.pagination {{ display:flex; flex-wrap:wrap; gap:8px; justify-content:center;
  margin: 28px 0 12px; padding: 14px;
  background: rgba(10,14,31,0.55); border-radius: 14px;
  border: 1px solid var(--border);
  box-shadow: 0 0 18px rgba(192,197,204,0.10) inset; }}
.pagination a, .pagination span {{
  padding: 9px 14px; border-radius: 10px; text-decoration:none;
  border: 1px solid #c0c5cc; background: #1a2c5b;
  font-size: 14px; font-weight: 600; color: #f5f7fa;
  min-width: 38px; text-align: center; display: inline-block;
  transition: border-color .15s, transform .15s, background .2s, box-shadow .2s;
}}
.pagination a:hover {{
  border-color: #f5f7fa; transform: translateY(-2px);
  background: #2a3a6b;
  box-shadow: 0 4px 14px rgba(192,197,204,0.40);
}}
.pagination .prev, .pagination .next {{
  background: linear-gradient(135deg, #c0c5cc, #f5f7fa);
  color: #0a0e1f; border-color: #f5f7fa; font-weight: 700;
  padding: 9px 18px; letter-spacing: .3px;
  box-shadow: 0 0 14px rgba(192,197,204,0.45);
}}
.pagination .prev:hover, .pagination .next:hover {{
  background: linear-gradient(135deg, #f5f7fa, #ffffff);
  box-shadow: 0 0 22px rgba(245,247,250,0.65);
}}
.pagination .prev::before {{ content: "◀  "; }}
.pagination .next::after  {{ content: "  ▶"; }}
.pagination .current {{ background: linear-gradient(135deg, var(--c2), var(--c3));
  color: #0a0e1f; font-weight:bold; border-color: var(--c4);
  box-shadow: 0 0 14px rgba(192,197,204,0.45); }}
.pagination .ellipsis {{ border-color: transparent; background: transparent; color: #c0c5cc; }}
.hidden {{ display:none !important; }}
.cursor-list {{ list-style: none; padding:0; }}
.cursor-list li {{ background: var(--card); border: 1px solid var(--border);
  padding: 8px 12px; margin: 4px 0; border-radius: 8px;
  display:flex; justify-content:space-between; align-items:center; gap: 12px; }}
.note {{ background: var(--card); border-left: 4px solid var(--c3);
  padding: 12px 16px; border-radius: 8px; margin: 12px 0; color: var(--fg);
  box-shadow: 0 2px 8px rgba(0,0,0,0.30); }}
.intro {{ color: var(--fg); }}
h2 {{ color: var(--c4); }}
{head_extra_css}
"""
    return (
        '<!DOCTYPE html>\n<html lang="fr">\n<head>\n'
        '<meta charset="UTF-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
        f'<title>{html.escape(title)}</title>\n'
        + EXTERNAL_HEAD + '\n'
        f'<style>{css}</style>\n'
        '</head>\n<body>\n'
        + menu_html(menu_targets) + '\n'
        + social_html() + '\n'
        + toolbar_html(home_rel, musique_rel) + '\n'
        + body_inner + '\n'
        f'<script>{INLINE_JS}</script>\n'
        '</body>\n</html>\n'
    )

# ---------------------------------------------------------------- builders ----

def first_image_in(d: Path):
    for f in sorted(d.iterdir(), key=lambda p: (p.name.lower(), p.name)):
        if f.is_file() and f.suffix.lower() in EXT_IMG:
            return f
    for sub in sorted([c for c in d.iterdir() if c.is_dir() and not is_excluded(c)],
                      key=lambda p: p.name.lower()):
        r = first_image_in(sub)
        if r: return r
    return None

def count_media_recursive(d: Path) -> int:
    n = 0
    for c in d.iterdir():
        if c.is_file() and c.suffix.lower() in EXT_MEDIA:
            n += 1
        elif c.is_dir() and not is_excluded(c):
            n += count_media_recursive(c)
    return n

def page_count(total: int) -> int:
    return max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)

def pagination_html(out_file: Path, dir_path: Path, total_pages: int, cur: int):
    if total_pages <= 1: return ""
    items = []
    def page_link(n, label=None, cls=""):
        if n == cur:
            return f'<span class="current">{label or n}</span>'
        target = dir_path / ("index.html" if n == 1 else f"page-{n}.html")
        return f'<a class="{cls}" href="{rel_url(out_file, target)}">{label or n}</a>'

    if cur > 1:
        items.append(page_link(cur - 1, "Précédent", "prev"))
    visible = set([1, total_pages, cur, cur-1, cur+1, cur-2, cur+2])
    visible = sorted(p for p in visible if 1 <= p <= total_pages)
    prev = 0
    for p in visible:
        if prev and p - prev > 1:
            items.append('<span class="ellipsis">…</span>')
        items.append(page_link(p))
        prev = p
    if cur < total_pages:
        items.append(page_link(cur + 1, "Suivant", "next"))
    return '<nav class="pagination">' + "".join(items) + '</nav>'

def crumbs_html(out_file: Path, current_dir: Path):
    parts = [(ROOT, "Accueil")]
    cur = current_dir
    chain = []
    while cur != ROOT:
        chain.append(cur)
        cur = cur.parent
    for d in reversed(chain):
        parts.append((d, label_from(d.name)))
    items = []
    for i, (p, lbl) in enumerate(parts):
        target = p / "index.html"
        if i == len(parts) - 1:
            items.append(f'<span>{html.escape(lbl)}</span>')
        else:
            items.append(f'<a href="{rel_url(out_file, target)}">{html.escape(lbl)}</a>')
    return '<div class="crumbs">' + ' › '.join(items) + '</div>'

def tile_for_media(out_file: Path, f: Path) -> str:
    kind = media_kind(f.suffix)
    size = human_size(f.stat().st_size)
    fname = f.name
    src = rel_url(out_file, f)
    label = html.escape(fname)
    meta = f'<div class="meta">{label}<br>{size}</div>'
    if kind == "image":
        return (f'<div class="tile tile-image" data-name="{label}">'
                f'<img loading="lazy" src="{src}" data-full="{src}" alt="{label}">'
                f'{meta}</div>')
    if kind == "audio":
        return (f'<div class="tile"><audio controls preload="none" src="{src}"></audio>{meta}</div>')
    if kind == "video":
        return (f'<div class="tile"><video controls preload="none" src="{src}"></video>{meta}</div>')
    if kind == "cursor":
        return (f'<div class="tile"><a href="{src}" download>📥 {label}</a>{meta}</div>')
    if kind == "icon":
        return (f'<div class="tile tile-image" data-name="{label}">'
                f'<img loading="lazy" src="{src}" data-full="{src}" alt="{label}">'
                f'{meta}</div>')
    return (f'<div class="tile"><a href="{src}">{label}</a>{meta}</div>')

def hub_tile(out_file: Path, sub: Path, count: int) -> str:
    target = sub / "index.html"
    href = rel_url(out_file, target)
    label = html.escape(label_from(sub.name))
    shape = shape_for(sub)
    thumb = first_image_in(sub)
    if thumb is not None:
        thumb_url = rel_url(out_file, thumb)
        thumb_html = f'<span class="thumb" style="background-image:url(\'{thumb_url}\')"></span>'
    else:
        thumb_html = ''
    return (f'<a class="hub-tile shape-{shape}" href="{href}">'
            f'{thumb_html}'
            f'<span class="label">{label}</span>'
            f'<span class="count">{count} média{"s" if count>1 else ""}</span></a>')

def build_gallery_pages(d: Path, files, menu_targets):
    pages = page_count(len(files))
    for p in range(1, pages + 1):
        out = d / ("index.html" if p == 1 else f"page-{p}.html")
        chunk = files[(p-1)*PAGE_SIZE : p*PAGE_SIZE]
        accent = palette_for(d)
        home_rel = rel_url(out, ROOT / "index.html")
        musique_rel = rel_url(out, ROOT / "musique" / "index.html")
        title_lbl = label_from(d.name)
        body = (
            '<header class="page-header"><h1>' + html.escape(title_lbl) + '</h1>'
            f'<p>Page {p} sur {pages} — {len(files)} média{"s" if len(files)>1 else ""}.</p>'
            '</header>'
            + crumbs_html(out, d)
            + intro_for(d, len(files))
            + (cursor_note() if any(f.suffix.lower() in EXT_CUR for f in chunk) else "")
            + '<div class="grid">'
            + "".join(tile_for_media(out, f) for f in chunk)
            + '</div>'
            + pagination_html(out, d, pages, p)
        )
        out.write_text(
            page_skeleton(title_lbl + (f" – Page {p}" if p>1 else ""),
                          "", body, home_rel, musique_rel, menu_targets, accent),
            encoding="utf-8"
        )

def intro_for(d: Path, n: int) -> str:
    name = label_from(d.name)
    return (
        f'<p class="intro">Bienvenue dans la collection <strong>{html.escape(name)}</strong>. '
        f'Cette page regroupe <strong>{n}</strong> ressource{"s" if n>1 else ""} prête{"s" if n>1 else ""} '
        f'à être consultée{"s" if n>1 else ""} hors-ligne. Cliquez sur une image pour ouvrir la visionneuse. '
        f'Utilisez les flèches du clavier ou les boutons pour naviguer ; Échap referme la visionneuse.</p>'
    )

def cursor_note() -> str:
    return ('<div class="note"><strong>Curseurs Windows :</strong> '
            'clic droit → <em>Enregistrer la cible sous…</em> pour télécharger un <code>.cur</code> ou <code>.ani</code>. '
            'Installation : Paramètres → Périphériques → Souris → Options de souris supplémentaires → '
            'onglet Pointeurs → Parcourir.</div>')

def build_hub_page(d: Path, subdirs, stray_files, menu_targets):
    out = d / "index.html"
    accent = palette_for(d)
    home_rel = rel_url(out, ROOT / "index.html")
    musique_rel = rel_url(out, ROOT / "musique" / "index.html")
    title_lbl = label_from(d.name) if d != ROOT else "Accueil — 10984 Releases"
    blocks = []
    blocks.append('<header class="page-header"><h1>' + html.escape(title_lbl) + '</h1>'
                  '<p>' + html.escape(f"{len(subdirs)} sous-collection" + ("s" if len(subdirs)>1 else ""))
                  + (f' · {len(stray_files)} média' + ('s' if len(stray_files)>1 else '') if stray_files else '')
                  + '</p></header>')
    if d != ROOT:
        blocks.append(crumbs_html(out, d))
    blocks.append(hub_intro(d))
    if subdirs:
        items = []
        for sub in subdirs:
            cnt = count_media_recursive(sub)
            items.append(hub_tile(out, sub, cnt))
        blocks.append('<div class="grid">' + "".join(items) + '</div>')
    if stray_files:
        blocks.append('<h2 style="text-align:center;margin-top:24px">Fichiers du dossier</h2>')
        blocks.append('<div class="grid">'
                      + "".join(tile_for_media(out, f) for f in stray_files)
                      + '</div>')
    out.write_text(
        page_skeleton(title_lbl, "", "".join(blocks), home_rel, musique_rel, menu_targets, accent),
        encoding="utf-8"
    )

def hub_intro(d: Path) -> str:
    if d == ROOT:
        return ('<p class="intro">Ce site répertorie hors-ligne <strong>10984 ressources médias</strong> '
                'organisées par année et par type. Sélectionnez une collection ci-dessous pour explorer ses fichiers. '
                'Les trois menus en haut donnent accès au site distant de Pascal Delfosse et à ses réseaux. '
                'La barre d’outils permet d’activer le lecteur musical, de changer la police, '
                'et de basculer entre les modes clair et sombre.</p>')
    return (f'<p class="intro">Le dossier <strong>{html.escape(label_from(d.name))}</strong> '
            'contient les ressources classées ci-dessous. Cliquez sur une tuile pour explorer.</p>')

# ---------------------------------------------------------------- crawl ----

MUSIC_PLAYER_CSS = """
.player-shell { max-width: 740px; margin: 16px auto; background: var(--card);
  border: 1px solid var(--border); border-radius: 18px; padding: 20px;
  box-shadow: 0 6px 22px rgba(0,0,0,0.12);
  animation: tileIn .45s ease-out both; }
.player-shell audio { width: 100%; margin: 12px 0; outline: none; }
.now-playing { font-size: 17px; font-weight: 700; text-align:center; padding: 10px 14px;
  background: linear-gradient(90deg, var(--c1), var(--c3), var(--c4), var(--c2));
  background-size: 300% 100%;
  animation: musiqueGrad 8s linear infinite;
  color:#1a1a1a; border-radius: 10px; margin-bottom: 10px; word-break: break-word; }
.playlist { list-style:none; padding: 0; margin: 12px 0 0; max-height: 56vh; overflow-y: auto;
  border-radius: 10px; }
.playlist li { padding: 10px 12px; border-radius: 8px; cursor: pointer;
  display:flex; justify-content:space-between; align-items:center; gap: 12px;
  border: 1px solid transparent; transition: background .15s, transform .15s; }
.playlist li:hover { background: rgba(0,0,0,0.06); transform: translateX(3px); }
.playlist li.active { background: linear-gradient(90deg, var(--c1), var(--c3));
  color:#1a1a1a; font-weight:700; border-color: var(--c4); }
.playlist li .num { font-size: 12px; opacity:.85; min-width: 30px; }
.playlist li .t-name { flex:1; text-align:left; word-break: break-all; }
.playlist li .t-size { font-size: 11px; opacity:.75; }
.player-controls { display:flex; flex-wrap:wrap; gap:8px; justify-content:center; margin: 10px 0; }
.player-controls button { padding: 9px 16px; border-radius: 8px; border:0;
  background: linear-gradient(135deg, var(--c1), var(--c2)); cursor: pointer; font-weight:600;
  transition: transform .15s; }
.player-controls button:hover { transform: translateY(-2px); }
"""

MUSIC_PLAYER_JS = """
<script>
(function(){
  var T = window.MUSIC_TRACKS||[];
  if(!T.length) return;
  var aud = document.getElementById('player');
  var np = document.getElementById('np');
  var list = document.getElementById('playlist');
  if(!aud || !np || !list) return;
  function lsg(k){try{return localStorage.getItem(k);}catch(_){return null;}}
  function lss(k,v){try{localStorage.setItem(k,v);}catch(_){}}
  var saved = parseInt(lsg('music-idx')||'0',10);
  if(isNaN(saved) || saved<0 || saved>=T.length) saved=0;
  var idx = saved;
  var savedPos = parseFloat(lsg('music-pos')||'0') || 0;

  function highlight(){
    [].forEach.call(list.querySelectorAll('li'), function(li,i){
      li.classList.toggle('active', i===idx);
      if(i===idx){ try{ li.scrollIntoView({block:'nearest', behavior:'smooth'}); }catch(_){} }
    });
    np.textContent = '♫  ' + (idx+1) + '. ' + T[idx].name;
  }
  function load(i, autoplay){
    idx = ((i%T.length)+T.length)%T.length;
    aud.src = T[idx].src;
    lss('music-idx', String(idx));
    lss('music-pos','0');
    highlight();
    if(autoplay){ aud.play().catch(function(){}); }
  }
  function next(){ load(idx+1, true); }
  function prev(){ load(idx-1, true); }
  function shuffle(){
    if(T.length<2) return;
    var n; do { n = Math.floor(Math.random()*T.length); } while(n===idx);
    load(n, true);
  }

  aud.src = T[idx].src;
  aud.addEventListener('loadedmetadata', function(){
    if(savedPos && savedPos < aud.duration){ aud.currentTime = savedPos; }
    savedPos = 0;
  }, {once:true});
  aud.addEventListener('timeupdate', function(){
    lss('music-pos', String(aud.currentTime));
  });
  aud.addEventListener('ended', next);
  highlight();

  list.addEventListener('click', function(e){
    var li = e.target.closest && e.target.closest('li[data-idx]');
    if(!li) return;
    load(parseInt(li.getAttribute('data-idx'),10), true);
  });
  var pn = document.getElementById('ply-next'); if(pn) pn.addEventListener('click', next);
  var pp = document.getElementById('ply-prev'); if(pp) pp.addEventListener('click', prev);
  var ps = document.getElementById('ply-shuffle'); if(ps) ps.addEventListener('click', shuffle);
})();
</script>
"""

def build_music_player(d: Path, files, menu_targets):
    audio_files = [f for f in files if f.suffix.lower() in EXT_AUDIO]
    if not audio_files:
        build_gallery_pages(d, files, menu_targets)
        return
    out = d / "index.html"
    accent = palette_for(d)
    home_rel = rel_url(out, ROOT / "index.html")
    musique_rel = rel_url(out, ROOT / "musique" / "index.html")
    title_lbl = "Lecteur musical"
    tracks = [
        {"name": f.stem.replace("_"," "),
         "src": rel_url(out, f),
         "size": human_size(f.stat().st_size)}
        for f in audio_files
    ]
    tracks_json = json.dumps(tracks, ensure_ascii=False)
    body = (
        '<header class="page-header"><h1>' + html.escape(title_lbl) + '</h1>'
        f'<p>{len(audio_files)} piste{"s" if len(audio_files)>1 else ""} en lecture libre. '
        'Piste et position mémorisées entre visites.</p></header>'
        + crumbs_html(out, d)
        + '<section class="player-shell">'
        + '<div class="now-playing" id="np">—</div>'
        + '<audio id="player" controls preload="metadata"></audio>'
        + '<div class="player-controls">'
        + '<button type="button" id="ply-prev">◀ Précédent</button>'
        + '<button type="button" id="ply-next">Suivant ▶</button>'
        + '<button type="button" id="ply-shuffle">⤮ Aléatoire</button>'
        + '</div>'
        + '<ol class="playlist" id="playlist">'
        + "".join(
            f'<li data-idx="{i}"><span class="num">{i+1}.</span>'
            f'<span class="t-name">{html.escape(t["name"])}</span>'
            f'<span class="t-size">{t["size"]}</span></li>'
            for i, t in enumerate(tracks)
        )
        + '</ol>'
        + '</section>'
        + '<script>window.MUSIC_TRACKS=' + tracks_json + ';</script>'
    )
    skel = page_skeleton(title_lbl, MUSIC_PLAYER_CSS, body, home_rel, musique_rel, menu_targets, accent)
    skel = skel.replace('</body>', MUSIC_PLAYER_JS + '\n</body>')
    out.write_text(skel, encoding="utf-8")

def aggregate_root_tiles():
    """Pour la racine: aplatir les sous-dossiers (années) + ajouter musique."""
    out = []
    for top in list_subdirs(ROOT):
        if not has_any_media(top): continue
        deeper = [s for s in list_subdirs(top) if has_any_media(s)]
        if deeper:
            out.extend(deeper)
            if list_media_files(top):
                out.append(top)
        else:
            out.append(top)
    return sorted(out, key=lambda p: p.name.lower())

def build_tree(d: Path, menu_targets):
    if is_excluded(d):
        return
    subdirs = list_subdirs(d)
    files = list_media_files(d)
    subdirs_with_media = [s for s in subdirs if has_any_media(s)]

    if d == ROOT / "musique" and files:
        build_music_player(d, files, menu_targets)
    elif d == ROOT:
        aggregated = aggregate_root_tiles()
        build_hub_page(d, aggregated, [], menu_targets)
    elif subdirs_with_media and files:
        build_hub_page(d, subdirs_with_media, files, menu_targets)
    elif subdirs_with_media:
        build_hub_page(d, subdirs_with_media, [], menu_targets)
    elif files:
        build_gallery_pages(d, files, menu_targets)
    else:
        return
    for sub in subdirs_with_media:
        build_tree(sub, menu_targets)

# ---------------------------------------------------------------- cleanup ----

def cleanup_generated():
    """Remove old generated index.html / page-N.html so re-runs are clean."""
    for p in ROOT.rglob("*.html"):
        if is_excluded(p): continue
        name = p.name
        if name == "index.html" or (name.startswith("page-") and name.endswith(".html")):
            try: p.unlink()
            except OSError: pass

# ---------------------------------------------------------------- README ----

def build_readme(menu_targets, stats):
    out = ROOT / "README.md"
    rows = "\n".join(
        f"| {html.escape(e['label'])} | <{e['href']}> | {e['status']} | {e['source']} |"
        for e in menu_targets["entries"]
    )
    txt = (
        "# 10984 Releases — Site statique hors-ligne\n\n"
        "Site statique généré automatiquement. Tout est navigable hors-ligne depuis le système de fichiers.\n\n"
        "## Ouverture locale\n\n"
        "Double-cliquez sur `index.html` à la racine du dossier.\n\n"
        "## Structure\n\n"
        "```\n"
        "/index.html                    — accueil racine\n"
        "/image/index.html              — hub des années\n"
        "/image/<année>/index.html      — hub de l'année (240 / 96 + stray)\n"
        "/image/<année>/240/            — galerie paginée (icônes 240×240)\n"
        "/image/<année>/96/             — galerie paginée (icônes 96×96)\n"
        "/image/2024_Releases766/       — galerie paginée plate\n"
        "/musique/index.html            — lecteur audio\n"
        "```\n\n"
        "## Fonctionnalités\n\n"
        "- **Trois menus centrés** : menu principal (11 entrées vers le site Pascal Delfosse), menu social (5 réseaux), barre d’outils (4 boutons).\n"
        "- **Lightbox** : clic sur une image, navigation ←/→, fermeture Échap.\n"
        "- **Lecteur musical** persistant : ouvre `/musique/index.html` dans une fenêtre 480×380.\n"
        "- **Mode clair / sombre** persisté dans `localStorage`.\n"
        "- **Cycle 5 polices** (Calligraphie, Courier, Georgia, Trebuchet, Verdana) persisté dans `localStorage`.\n"
        "- **Pagination** : 50 médias par page, navigation Précédent / numéros / Suivant.\n\n"
        "## Ressources externes\n\n"
        "Les CSS/JS distants de `filedn.eu` enrichissent le rendu, mais leur échec est silencieux (`onerror=\"this.remove()\"`). Le site reste fonctionnel hors-ligne.\n\n"
        "## Table de mapping du menu principal\n\n"
        "Vérification HTTP effectuée au moment de la génération.\n\n"
        "| Label | URL retenue | Statut HTTP | Source |\n"
        "|-------|-------------|-------------|--------|\n"
        + rows + "\n\n"
        "## Curseurs Windows\n\n"
        "Pour les fichiers `.cur` et `.ani` : clic droit → *Enregistrer la cible sous…* puis installation via Paramètres Windows → Périphériques → Souris → Options supplémentaires → Pointeurs → Parcourir.\n\n"
        "## Récapitulatif chiffré\n\n"
        f"- Pages HTML produites : **{stats['html']}**\n"
        f"- Médias indexés : **{stats['media']}**\n"
        f"- Collections (dossiers indexés) : **{stats['collections']}**\n"
    )
    out.write_text(txt, encoding="utf-8")

# ---------------------------------------------------------------- main ----

def count_html():
    return sum(1 for _ in ROOT.rglob("*.html") if not is_excluded(_))

def count_media_total():
    n = 0
    for p in ROOT.rglob("*"):
        if p.is_file() and not is_excluded(p) and p.suffix.lower() in EXT_MEDIA:
            n += 1
    return n

def count_collections():
    n = 0
    for p in ROOT.rglob("index.html"):
        if not is_excluded(p):
            n += 1
    return n

def main():
    if not MENU_FILE.exists():
        print("ERREUR: _menu_targets.json manquant; lancer pré-flight d'abord.", file=sys.stderr)
        sys.exit(1)
    menu = json.loads(MENU_FILE.read_text(encoding="utf-8"))
    print("Nettoyage anciens fichiers générés…")
    cleanup_generated()
    print("Crawl + génération…")
    build_tree(ROOT, menu)
    stats = {
        "html": count_html(),
        "media": count_media_total(),
        "collections": count_collections(),
    }
    print("README…")
    build_readme(menu, stats)
    print(f"OK. HTML={stats['html']}, médias={stats['media']}, collections={stats['collections']}")

if __name__ == "__main__":
    main()
