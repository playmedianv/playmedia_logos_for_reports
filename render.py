# Play Media rapportsjabloon v0.6, 02/12/2026. Maten en kleuren gemeten op referentie W44-W45 (26 p.).
import os, re
A = 'file://' + os.environ.get('PM_ASSETS', '/workspace/tpl/assets/').rstrip('/') + '/'

PLAY, VTM_C, VRT_C = '#ff0033', '#ff7e0e', '#3477bf'
INK, MUTED, GRID = '#19394d', '#7d8fa9', '#e3e8ef'
Y1_GREY, W1_GREY = '#ccd3dd', '#879aaf'
GROUP_COLOR = {'Play': PLAY, 'Play-groep': PLAY, 'VTM': VTM_C, 'VTM-groep': VTM_C,
               'VRT': VRT_C, 'VRT 1': VRT_C, 'VRT-groep': VRT_C}

LOGO = {'Play': 'play', 'Play Fictie': 'play_fictie', 'Play Actie': 'play_actie', 'Play Reality': 'play_reality',
        'Play Crime': 'play_crime', 'VTM': 'vtm', 'VTM2': 'vtm2', 'VTM3': 'vtm3', 'VTM4': 'vtm4',
        'VTM Gold': 'vtmgold', 'VRT 1': 'vrt1', 'VRT Canvas': 'canvas', 'VTM GO': 'vtmgo', 'VRT MAX': 'vrtmax'}
CH_NORM = {'PLAY': 'Play', 'PLAY FICTIE': 'Play Fictie', 'PLAY ACTIE': 'Play Actie', 'PLAY REALITY': 'Play Reality',
           'PLAY CRIME': 'Play Crime', 'VTM GOLD': 'VTM Gold', 'VTM SERIES': 'VTM Series', 'VRT CANVAS': 'VRT Canvas',
           'play': 'Play', 'vtmgo': 'VTM GO', 'vrtmax': 'VRT MAX'}

def ch(c): return CH_NORM.get(c, c)
def isplay(c): return ch(c).startswith('Play')
def logo(c, w=13.6):
    f = LOGO.get(ch(c))
    return f'<img src="{A}{f}.png" style="width:{w}pt">' if f else ''
def chlogo(c, top):
    f = LOGO.get(ch(c))
    return f'<div class="chbox" style="top:{top}pt"><img src="{A}{f}.png"></div>' if f else ''

def nl(x): return 'OPEN' if x is None else f"{round(x):,}".replace(",", ".")
def pc(x, d=1): return 'OPEN' if x is None else f"{x:.{d}f}".replace(".", ",") + "%"
def kf(x): return 'OPEN' if x is None else nl(x / 1000) + 'K'
def dmin(x): return 'OPEN' if x is None else f"{x:.1f}".replace(".", ",")
def delta(x, unit='pp', d=1):
    if x is None: return '<td class="open c">OPEN</td>'
    v = round(x, d); s = f"{abs(v):.{d}f}".replace(".", ",")
    if v > 0: return f'<td class="c up">▲ +{s} {unit}</td>'
    if v < 0: return f'<td class="c dn">▼ −{s} {unit}</td>'
    return f'<td class="c eq">● {s} {unit}</td>'

def frame(n, kicker, title, sub, src, inner):
    return (f'<div class="page"><div class="topbar"></div><img class="logo-top" src="{A}playmedia.png">'
            f'<div class="kicker">{kicker}</div><div class="title">{title}</div><div class="sub">{sub}</div>{inner}'
            f'<div class="src">{src}</div><img class="logo-bot" src="{A}playmedia.png"><div class="pno">{n}</div></div>')
def body(top, html): return f'<div class="body" style="top:{top}pt">{html}</div>'
def html_doc(pages):
    return ('<!DOCTYPE html><html><head><meta charset="utf-8">'
            '<link rel="stylesheet" href="/workspace/tpl/style.css"></head><body>' + ''.join(pages) + '</body></html>')
def write_pdf(pages, path):
    from weasyprint import HTML
    HTML(string=html_doc(pages), base_url='/workspace/tpl/').write_pdf(path); return path
def open_cell(): return '<td class="open c">OPEN</td>'
def open_box(onderdeel, reden):
    return f'<div class="open-box"><h5>OPEN | {onderdeel}</h5><p><b>Niet opgenomen:</b> {reden}</p></div>'

def context_box(titel, tekst): return f'<div class="ctx"><h4>{titel}</h4><p>{tekst}</p></div>'
def lead(paragraphs, warn=None):
    return '<div class="lead">' + ''.join(f'<p>{p}</p>' for p in paragraphs) + (f'<p class="warn">{warn}</p>' if warn else '') + '</div>'
def kpi6(tiles):
    out = ''
    for lab, val, lines in tiles:
        v = 'OPEN' if val is None else val
        fs = 16.3 if len(v) <= 6 else (14 if len(v) <= 8 else 12)
        out += (f'<div class="kpi"><b>{lab}</b><span class="v{" open" if val is None else ""}" style="font-size:{fs}pt">{v}</span>'
                + ''.join(f'<i>{l}</i>' for l in lines) + '</div>')
    return f'<div class="kpis">{out}</div>'
def two_col(left, right, gap=12):
    w = (533.3 - gap) / 2
    return f'<div style="display:flex;gap:{gap}pt"><div style="width:{w}pt">{left}</div><div style="width:{w}pt">{right}</div></div>'

def _half(rows, first, cls):
    cols = ('<col style="width:13pt"><col style="width:18pt"><col style="width:110pt"><col style="width:26pt">'
            '<col style="width:12pt"><col style="width:42pt"><col style="width:39pt">')
    h = ('<th>#</th><th></th><th>Programma</th><th class="c">Datum</th><th class="c">R</th><th class="c">Kijkers 4+</th><th class="c">Rat%<br>VVA<br>18-54</th>'
         if first == 'k' else
         '<th>#</th><th></th><th>Programma</th><th class="c">Datum</th><th class="c">R</th><th class="c">Rat%<br>VVA 18-54</th><th class="c">Kijkers<br>4+</th>')
    b = ''
    for i, r in enumerate(rows, 1):
        t = f'<td class="pl">{r[0]}</td>' if isplay(r[1]) else f'<td>{r[0]}</td>'
        a, c = ((f'<td class="r b">{nl(r[4])}</td>', f'<td class="r">{pc(r[5])}</td>') if first == 'k'
                else (f'<td class="r b">{pc(r[5])}</td>', f'<td class="r">{nl(r[4])}</td>'))
        b += f'<tr><td class="c">{i}</td><td class="lg">{logo(r[1])}</td>{t}<td class="c">{r[2]}</td><td class="c">{r[3]}</td>{a}{c}</tr>'
    return f'<table class="{cls}">{cols}<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'
def mini(rows, first): return _half(rows, first, 't-mini')
def t30_dbl(rows, first): return _half(rows, first, 't-dbl')
def app_top10(rows):
    cols = '<col style="width:18pt"><col style="width:22pt"><col style="width:260pt"><col style="width:80pt"><col style="width:75pt"><col style="width:78pt">'
    h = '<th class="c">#</th><th>App</th><th>Programma</th><th class="c">Publicatie</th><th class="r">Views</th><th class="r">Rating#</th>'
    b = ''.join(f'<tr><td class="c">{i}</td><td class="lg">{logo(r[0])}</td><td>{r[1]}</td><td class="c">{r[2]}</td>'
                f'<td class="r">{nl(r[3])}</td><td class="r b">{nl(r[4])}</td></tr>' for i, r in enumerate(rows, 1))
    return f'<table class="t-app">{cols}<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

def t30(rows, first, cls='t-30'):
    cols = ('<col style="width:18pt"><col style="width:28pt"><col style="width:272pt"><col style="width:72pt">'
            '<col style="width:23pt"><col style="width:61pt"><col style="width:59pt">')
    h = ('<th class="c">#</th><th></th><th>Programma</th><th class="c">Datum</th><th class="c">R</th><th class="c">Kijkers 4+</th><th class="c">Rat%<br>VVA 18-54</th>'
         if first == 'k' else
         '<th class="c">#</th><th></th><th>Programma</th><th class="c">Datum</th><th class="c">R</th><th class="c">Rat%<br>VVA 18-54</th><th class="c">Kijkers<br>4+</th>')
    b = ''
    for i, r in enumerate(rows, 1):
        t = f'<td class="pl">{r[0]}</td>' if isplay(r[1]) else f'<td>{r[0]}</td>'
        a, c = ((f'<td class="c b">{nl(r[4])}</td>', f'<td class="c">{pc(r[5])}</td>') if first == 'k'
                else (f'<td class="c b">{pc(r[5])}</td>', f'<td class="c">{nl(r[4])}</td>'))
        b += f'<tr><td class="c">{i}</td><td class="lg" style="padding-left:4pt">{logo(r[1],19.5)}</td>{t}<td class="c">{r[2]}</td><td class="c">{r[3]}</td>{a}{c}</tr>'
    return f'<table class="{cls}">{cols}<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'

SEIZ_ROW_H, SEIZ_HEAD_H, SEIZ_TITLE_H, SEIZ_GAP = 13.0, 22, 12, 7
def seizoen_tabel(reeks, rows, avg_rows):
    cols = ('<col style="width:92pt"><col style="width:72pt"><col style="width:40pt"><col style="width:84pt">'
            '<col style="width:84pt"><col style="width:78pt"><col style="width:83pt">')
    h = ('<th>Eerste<br>uitzending</th><th class="c">Timeshift</th><th class="c">Runs</th><th class="r">Kijkers 4+<br>totaal</th>'
         '<th class="r">Rating VVA<br>18-54 totaal</th><th class="r">Kijkers 4+<br>eerste run</th><th class="r">MAD VVA 18-54<br>eerste run</th>')
    b = ''.join(f'<tr><td>{r[0]}</td><td class="c">{r[1]}</td><td class="c">{r[2]}</td><td class="r b">{kf(r[3])}</td>'
                f'<td class="r">{pc(r[4])}</td><td class="r">{kf(r[5])}</td><td class="r">{pc(r[6])}</td></tr>' for r in rows)
    b += ''.join(f'<tr class="avg"><td>{a[0]}</td><td></td><td></td><td class="r">{kf(a[1])}</td><td class="r">{pc(a[2])}</td>'
                 f'<td class="r">{kf(a[3])}</td><td class="r">{pc(a[4])}</td></tr>' for a in avg_rows)
    return f'<p class="h-sec" style="margin-top:{SEIZ_GAP}pt">{reeks}</p><table class="t-seiz">{cols}<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'
def seizoen_hoogte(n_rows, n_avg=1): return SEIZ_GAP + SEIZ_TITLE_H + SEIZ_HEAD_H + (n_rows + n_avg) * SEIZ_ROW_H
def seizoen_paginas(reeksen, beschikbaar=686):
    pages, cur, h = [], [], 0
    for r in reeksen:
        hr = seizoen_hoogte(len(r[1]), len(r[2]))
        if cur and h + hr > beschikbaar: pages.append(cur); cur, h = [], 0
        cur.append(r); h += hr
    if cur: pages.append(cur)
    return pages

def _svg(w, h, inner):
    return f'<svg width="{w}pt" height="{h}pt" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" style="font-family:DejaVu Sans">{inner}</svg>'
def _yaxis(x0, x1, top, ph, ymin, ymax, ticks=5, fmt=lambda v: f'{v:.0f}'):
    s = ''
    for i in range(ticks + 1):
        v = ymin + (ymax - ymin) * i / ticks; y = top + ph - ph * i / ticks
        s += (f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{GRID}" stroke-width="0.6"/>'
              f'<text x="{x0-4}" y="{y+2:.1f}" font-size="5.5" fill="{MUTED}" text-anchor="end">{fmt(v)}</text>')
    return s
def mad_groepsbars(groups, w=533, h=150, ymax=50):
    x0, top, bot = 30, 8, 30; pw, ph = w - x0 - 6, h - top - bot
    s = _yaxis(x0, w - 6, top, ph, 0, ymax); gw = pw / len(groups)
    for gi, (name, col, bars) in enumerate(groups):
        n = len(bars); bw = gw / (n + 1.6); gx = x0 + gi * gw + (gw - n * bw) / 2
        greys = [Y1_GREY, W1_GREY][-(n - 1):] if n > 1 else []
        for bi, (lab, v) in enumerate(bars):
            fill = col if bi == n - 1 else greys[bi]; bx = gx + bi * bw
            if v is None:
                s += f'<text x="{bx+bw/2:.1f}" y="{top+ph-4:.1f}" font-size="5" fill="{MUTED}" text-anchor="middle">OPEN</text>'
            else:
                bh = v / ymax * ph
                s += (f'<rect x="{bx+1:.1f}" y="{top+ph-bh:.1f}" width="{bw-2:.1f}" height="{bh:.1f}" fill="{fill}"/>'
                      f'<text x="{bx+bw/2:.1f}" y="{top+ph-bh-2.5:.1f}" font-size="6" fill="{INK}" text-anchor="middle">{pc(v)}</text>')
            s += f'<text x="{bx+bw/2:.1f}" y="{top+ph+8:.1f}" font-size="5" fill="{MUTED}" text-anchor="middle">{lab}</text>'
        s += f'<text x="{gx+n*bw/2:.1f}" y="{top+ph+19:.1f}" font-size="6.6" font-weight="bold" fill="{col}" text-anchor="middle">{name}</text>'
    return _svg(w, h, s)
def mad_tabel(rows, cur, w1, y1=None):
    if y1:
        cols = '<col style="width:30pt"><col style="width:170pt"><col style="width:110pt"><col style="width:112pt"><col style="width:111pt">'
        h = f'<th></th><th>Zender / groep</th><th class="c">{cur}</th><th class="c">vs {w1}</th><th class="c">vs {y1}</th>'
    else:
        cols = '<col style="width:30pt"><col style="width:200pt"><col style="width:150pt"><col style="width:153pt">'
        h = f'<th></th><th>Zender / groep</th><th class="c">{cur}</th><th class="c">vs {w1}</th>'
    b = ''
    for n, c, v, d1, d2, g in rows:
        cls = ('pl ' if n.startswith('Play') else '') + ('b' if g else '')
        b += (f'<tr class="{"grp" if g else ""}"><td class="lg">{logo(c,14) if c else ""}</td><td class="{cls}">{n}</td>'
              f'<td class="c{" b" if g else ""}">{pc(v)}</td>{delta(d1)}' + (delta(d2) if y1 else '') + '</tr>')
    return f'<table class="t-mad">{cols}<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'
def lijn(labels, series, w=533, h=150, ymin=0, ymax=50, ticks=5, colors=None, show_every=None, fmt=lambda v: f'{v:.0f}'):
    colors = colors or {}
    x0, top, bot, rgt = 30, 6, 28, 10; pw, ph = w - x0 - rgt, h - top - bot; n = len(labels)
    X = lambda i: x0 + (pw * i / (n - 1) if n > 1 else 0)
    Y = lambda v: top + ph - (v - ymin) / (ymax - ymin) * ph
    s = _yaxis(x0, w - rgt, top, ph, ymin, ymax, ticks, fmt)
    for k, (name, vals) in enumerate(series.items()):
        col = colors.get(name, GROUP_COLOR.get(name, INK)); seg = []
        for i, v in enumerate(list(vals) + [None]):
            if v is None:
                if len(seg) > 1: s += f'<polyline points="{" ".join(seg)}" fill="none" stroke="{col}" stroke-width="1.3"/>'
                seg = []
            else: seg.append(f'{X(i):.1f},{Y(v):.1f}')
        lx = x0 + k * 90
        s += f'<rect x="{lx}" y="{h-8}" width="9" height="3" fill="{col}"/><text x="{lx+12}" y="{h-5.5}" font-size="5.5" fill="{INK}">{name}</text>'
    step = show_every or max(1, (n - 1) // 4)
    idx = sorted(set(list(range(0, n - 1, step)) + [n - 1]))
    if len(idx) > 1 and (idx[-1] - idx[-2]) < step * 0.5: idx.pop(-2)
    for i in idx:
        anc = 'end' if i == n - 1 else ('start' if i == 0 else 'middle')
        s += f'<text x="{X(i):.1f}" y="{top+ph+9:.1f}" font-size="5.5" fill="{MUTED}" text-anchor="{anc}">{labels[i]}</text>'
    return _svg(w, h, s)
def bars13(labels, values, w=533, h=150, ymax=None, label_fmt=kf, ticks=5):
    vals = [v for v in values if v is not None]; ymax = ymax or max(vals) * 1.15
    x0, top, bot = 30, 12, 14; pw, ph = w - x0 - 6, h - top - bot
    s = _yaxis(x0, w - 6, top, ph, 0, ymax / 1000, ticks); bw = pw / len(values)
    for i, (lab, v) in enumerate(zip(labels, values)):
        bx = x0 + i * bw; last = i == len(values) - 1
        if v is not None:
            bh = v / ymax * ph
            s += f'<rect x="{bx+bw*0.14:.1f}" y="{top+ph-bh:.1f}" width="{bw*0.72:.1f}" height="{bh:.1f}" fill="{PLAY if last else W1_GREY}"/>'
            if last: s += f'<text x="{bx+bw/2:.1f}" y="{top+ph-bh-3:.1f}" font-size="6.6" font-weight="bold" fill="{PLAY}" text-anchor="middle">{label_fmt(v)}</text>'
        s += f'<text x="{bx+bw/2:.1f}" y="{top+ph+9:.1f}" font-size="5.5" fill="{MUTED}" text-anchor="middle">{lab}</text>'
    return _svg(w, h, s)
def profiel_scatter(points, w=533, h=330, xmax=1300, ymin=45, ymax=75):
    x0, top, bot, rgt = 34, 8, 40, 8; pw, ph = w - x0 - rgt, h - top - bot
    X = lambda v: x0 + v / xmax * pw
    Y = lambda v: top + ph - (v - ymin) / (ymax - ymin) * ph
    s = _yaxis(x0, w - rgt, top, ph, ymin, ymax, 6)
    for i in range(0, xmax + 1, 200):
        s += f'<text x="{X(i):.1f}" y="{top+ph+9}" font-size="5.5" fill="{MUTED}" text-anchor="middle">{i}</text>'
    s += f'<text x="{x0+pw/2}" y="{top+ph+18}" font-size="5.8" fill="{MUTED}" text-anchor="middle">Kijkers 4+ (K)</text>'
    s += f'<text x="8" y="{top+ph/2}" font-size="5.8" fill="{MUTED}" text-anchor="middle" transform="rotate(-90 8 {top+ph/2})">Gemiddelde leeftijd 4+</text>'
    placed = [(X(p[1]) - 3.5, Y(p[2]) - 3.5, X(p[1]) + 3.5, Y(p[2]) + 3.5) for p in points]; failed = []
    free = lambda r: (all(r[2] < p[0] or r[0] > p[2] or r[3] < p[1] or r[1] > p[3] for p in placed)
                      and r[0] >= x0 and r[2] <= w - rgt and r[1] >= top and r[3] <= top + ph)
    for lab, xv, yv, g in points:
        cx, cy = X(xv), Y(yv)
        s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.4" fill="{GROUP_COLOR.get(g, INK)}"/>'
        tw, th = len(lab) * 3.25, 6.5
        cands = [(cx + 5, cy - th / 2), (cx - 5 - tw, cy - th / 2), (cx - tw / 2, cy - 5 - th), (cx - tw / 2, cy + 5),
                 (cx + 5, cy - th * 1.6), (cx + 5, cy + th * 0.6), (cx - 5 - tw, cy - th * 1.6), (cx - 5 - tw, cy + th * 0.6)]
        for k, (lx, ly) in enumerate(cands):
            r = (lx, ly, lx + tw, ly + th)
            if free(r):
                placed.append(r)
                if k >= 4: s += f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{lx if lx > cx else lx+tw:.1f}" y2="{ly+th/2:.1f}" stroke="{MUTED}" stroke-width="0.4"/>'
                s += f'<text x="{lx:.1f}" y="{ly+th-1.3:.1f}" font-size="5.6" fill="{INK}">{lab}</text>'
                break
        else: failed.append(lab)
    lx = x0
    for g in ('Play', 'VTM', 'VRT'):
        s += f'<circle cx="{lx+3}" cy="{h-6}" r="3" fill="{GROUP_COLOR[g]}"/><text x="{lx+9}" y="{h-4}" font-size="5.8" fill="{INK}">{g}</text>'; lx += 50
    return _svg(w, h, s), failed

def kijktijd_tabel(rows, cur, w1, y1=None):
    if y1:
        cols = '<col style="width:120pt"><col style="width:100pt"><col style="width:100pt"><col style="width:106pt"><col style="width:107pt">'
        h = f'<th>Doelgroep</th><th>KPI</th><th class="c">{cur}</th><th class="c">{w1}</th><th class="c">{y1}</th>'
    else:
        cols = '<col style="width:130pt"><col style="width:120pt"><col style="width:140pt"><col style="width:143pt">'
        h = f'<th>Doelgroep</th><th>KPI</th><th class="c">{cur}</th><th class="c">{w1}</th>'
    b = ''.join(f'<tr><td>{d}</td><td>{k}</td>' + (open_cell() if v is None else f'<td class="c b">{dmin(v)}</td>')
                + delta(a, 'min') + (delta(c, 'min') if y1 else '') + '</tr>' for d, k, v, a, c in rows)
    return f'<table class="t-kt">{cols}<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'
def vergelijk_tabel(headers, rows):
    if len(headers) == 6:
        cols = '<col style="width:190pt"><col style="width:68pt"><col style="width:68pt"><col style="width:68pt"><col style="width:69pt"><col style="width:70pt">'
        b = ''.join(f'<tr><td>{r[0]}</td><td class="c b">{nl(r[1])}</td><td class="c">{nl(r[2])}</td><td class="c">{nl(r[3])}</td>'
                    f'{delta(r[4],"%")}{delta(r[5],"%")}</tr>' for r in rows)
    else:
        cols = '<col style="width:230pt"><col style="width:100pt"><col style="width:100pt"><col style="width:103pt">'
        b = ''.join(f'<tr><td>{r[0]}</td><td class="c b">{nl(r[1])}</td><td class="c">{nl(r[2])}</td>{delta(r[3],"%")}</tr>' for r in rows)
    h = ''.join(f'<th class="{"c" if i else ""}">{x}</th>' for i, x in enumerate(headers))
    return f'<table class="t-cmp">{cols}<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'
def open_punten(rows):
    cols = '<col style="width:60pt"><col style="width:190pt"><col style="width:283pt">'
    b = ''.join(f'<tr><td>{p}</td><td>{o}</td><td style="white-space:normal">{r}</td></tr>' for p, o, r in rows)
    return f'<table class="t-op">{cols}<thead><tr><th>Pagina</th><th>Onderdeel</th><th>Reden</th></tr></thead><tbody>{b}</tbody></table>'
def bvod30(rows):
    cols = '<col style="width:18pt"><col style="width:30pt"><col style="width:300pt"><col style="width:68pt"><col style="width:58pt"><col style="width:59pt">'
    h = '<th class="c">#</th><th></th><th>Programma</th><th class="c">Publicatie</th><th class="r">Views</th><th class="r">Rating#</th>'
    b = ''
    for i, r in enumerate(rows, 1):
        t = f'<td class="pl">{r[1]}</td>' if ch(r[0]) == 'Play' else f'<td>{r[1]}</td>'
        b += f'<tr><td class="c">{i}</td><td class="lg">{logo(r[0],22)}</td>{t}<td class="c">{r[2]}</td><td class="r">{nl(r[3])}</td><td class="r b">{nl(r[4])}</td></tr>'
    return f'<table class="t-30">{cols}<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'
def hbars(rows):
    mx = max(v for _, v in rows) or 1
    return ''.join(f'<div class="hbar"><div class="lbl">{n}</div><div class="bar"><span style="width:{v/mx*100:.1f}%"></span></div>'
                   f'<div class="val">{nl(v)}</div></div>' for n, v in rows)
def sessie_tabel(rows):
    b = ''.join(f'<tr><td>{n}</td><td class="c">{nl(v)}</td></tr>' for n, v in rows)
    return f'<table class="t-cmp"><col style="width:180pt"><col style="width:80pt"><thead><tr><th>Programma</th><th class="c">Play-sessies</th></tr></thead><tbody>{b}</tbody></table>'

def det_tabel(rows, first, n):
    cols = ('<col style="width:14pt"><col style="width:114pt"><col style="width:28pt"><col style="width:26pt">'
            '<col style="width:11pt"><col style="width:38pt"><col style="width:33pt">')
    h = ('<th>#</th><th>Programma</th><th>Datum</th><th>TS</th><th>R</th><th class="c">Kijkers<br>4+</th><th class="c">Rat%<br>VVA<br>18-54</th>'
         if first == 'k' else
         '<th>#</th><th>Programma</th><th>Datum</th><th>TS</th><th>R</th><th class="c">Rat%<br>VVA<br>18-54</th><th class="c">Kijkers<br>4+</th>')
    b = ''
    for i, r in enumerate(rows[:n], 1):
        a, c = ((f'<td class="r b">{nl(r[5])}</td>', f'<td class="r">{pc(r[6])}</td>') if first == 'k'
                else (f'<td class="r b">{pc(r[6])}</td>', f'<td class="r">{nl(r[5])}</td>'))
        b += (f'<tr><td class="c">{i}</td><td class="tt{" pl" if isplay(r[1]) else ""}">{r[0]}</td><td>{r[2]}</td>'
              f'<td>{r[3]}</td><td class="c">{r[4]}</td>{a}{c}</tr>')
    return f'<table class="t-det {"r20" if n == 20 else "r10"}" style="width:264pt">{cols}<thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>'
def detail_blok(zender, top, k_rows, v_rows, n):
    row_h = 13 if n == 20 else 15.7
    html = (chlogo(zender, top) + f'<div class="sec-lbl" style="left:95pt;top:{top+11}pt">KIJKERS 4+</div>'
            f'<div class="sec-lbl" style="left:300pt;top:{top+11}pt">RAT% VVA 18-54</div>'
            f'<div class="body" style="top:{top+30}pt;display:flex;gap:5pt">{det_tabel(k_rows,"k",n)}{det_tabel(v_rows,"v",n)}</div>')
    return html, 30 + 26 + n * row_h
DETAIL_PLAN = [
    ('Play en Play Fictie', [('Play', 20), ('Play Fictie', 20)]),
    ('Play Actie, Play Reality en Play Crime', [('Play Actie', 10), ('Play Reality', 10), ('Play Crime', 10)]),
    ('VTM en VTM2', [('VTM', 20), ('VTM2', 20)]),
    ('VTM3, VTM4 en VTM Gold', [('VTM3', 10), ('VTM4', 10), ('VTM Gold', 10)]),
    ('VRT 1 en VRT Canvas', [('VRT 1', 20), ('VRT Canvas', 20)])]

SEASON = 'NAJAAR|VOORJAAR|ZOMER|WINTER'
PLAN = ([('KIJKCIJFERS', r'^(W\d{2}(-W\d{2})? · |[A-Z][a-z]+ \d{4}$)'),
         ("TOP 30 PLAY-PROGRAMMA'S", r'^Top 30 op kijkers 4\+$'), ("TOP 30 PLAY-PROGRAMMA'S", r'^Top 30 op rating% VVA 18-54$'),
         ("TOP 15 PLAY-PROGRAMMA'S", r"^De best scorende Play-programma's$"),
         (SEASON, r"^Totaalcijfers Play-programma's$")]
        + [(SEASON, r"^Totaalcijfers Play-programma's · vervolg$")] * 4
        + [('MARKTAANDEEL', r'^Marktaandeel VVA 18-54, 17-24u$'), ('KIJKTIJD', r'^Schermtijd en historiek$'),
           (r'BEREIK \| LIVE\+7', r'^(Week|Maand)bereik'), (r'BEREIK \| LIVE\+PLAYBACK', r'^(Week|Maand)bereik'),
           ('TOP 30 TV', r"^De best scorende programma's$"), ('TOP 30 TV', r"^Programma's \| gededupliceerd$"),
           ('PROFIEL', r'^Kijkersvolume en gemiddelde leeftijd$'), ('BVOD TOP 30', r"^De best scorende BVOD-programma's$"),
           ('BVOD TOP 30', r'^Top 30 per programma \| gededupliceerd$'), ('PLAY-BVOD TOP 30', r'^De best scorende Play-titels in BVOD$'),
           ('PLAY-APP', r'^Evolutie en vergelijking met '), ('PLAY PODCASTS', r'^Downloads en Play-sessies$')]
        + [('DETAIL PER ZENDER', '^' + re.escape(t) + '$') for t, _ in DETAIL_PLAN])

def _kicker_title(page):
    sp = [(s['bbox'][1], s['text'].strip(), s['size'], s['color'])
          for b in page.get_text('dict')['blocks'] for l in b.get('lines', []) for s in l['spans']]
    k = ' '.join(t for y, t, sz, c in sp if 28 < y < 40 and c == 0xff0033)
    t = ' '.join(t for y, t, sz, c in sp if 50 < y < 75 and sz > 17)
    return k, t
def check_structure(pdf_path, plan=PLAN):
    import pymupdf as fitz
    doc = fitz.open(pdf_path); bad = []
    if len(doc) != len(plan): bad.append(("aantal pagina's", len(doc), len(plan)))
    for i, (page, (kp, tp)) in enumerate(zip(doc, plan), 1):
        k, t = _kicker_title(page)
        if not re.search(kp, k.upper()): bad.append((i, 'kicker', k, kp))
        if not re.search(tp, t): bad.append((i, 'titel', t, tp))
    return bad
def check_standalone(pdf_path, own_weeks=()):
    import pymupdf as fitz
    bad = []
    for i, p in enumerate(fitz.open(pdf_path), 1):
        t = p.get_text()
        for pat in [r'[Rr]eferentie', r'dagrapport', r'programmarapport', r'getoetst', r'goedgekeurd',
                    r'QUERY', r'data-eigenaar', r'niet gevalideerd', r'LOGO OPEN']:
            bad += [(i, pat) for _ in re.finditer(pat, t)]
        if own_weeks:
            for w in set(re.findall(r'(?<![\dA-Za-z])W\d{2}(?!\d)', t)) - set(own_weeks): bad.append((i, w))
    return bad
def render_pngs(pdf_path, outdir, dpi=100):
    import pymupdf as fitz
    os.makedirs(outdir, exist_ok=True); out = []
    for i, p in enumerate(fitz.open(pdf_path), 1):
        f = f'{outdir}/p{i:02d}.png'; p.get_pixmap(dpi=dpi).save(f); out.append(f)
    return out
def merge(pdf_paths, out_path):
    import pymupdf as fitz
    doc = fitz.open()
    for p in pdf_paths:
        d = fitz.open(p); doc.insert_pdf(d); d.close()
    doc.save(out_path, garbage=4, deflate=True, clean=True); return out_path
