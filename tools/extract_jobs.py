#!/usr/bin/env python3
"""公開中の求人詳細ページから、原稿を「そのまま」構造化して取り出す。
要約・言い換えは一切しない。HTMLの装飾タグ（b / br / a）は原文のまま保持する。"""
import re, json, os, sys

def _opt(name, default):
    if name in sys.argv:
        i = sys.argv.index(name)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


SITE = os.path.abspath(_opt('--root', os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site', 'redesign')))

def inner(tag_html):
    return re.sub(r'^<[^>]+>|</[^>]+>$', '', tag_html.strip())

def txt(h):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip()

def parse_spec(block):
    """<div class="jdspec"><dl><dt>..</dt><dd>..</dd>...</dl></div> → [[dt,dd],...]"""
    return [[txt(dt), dd.strip()] for dt, dd in
            re.findall(r'<dt>(.*?)</dt>\s*<dd>(.*?)</dd>', block, re.S)]

def parse_openings(path):
    s = open(path, encoding='utf-8').read()
    main = re.search(r'<main id="main">(.*?)</main>', s, re.S).group(1)
    out = {'template': 'openings'}

    out['crumb'] = txt(re.search(r'<span aria-current="page">(.*?)</span>', main, re.S).group(1))
    out['slabel'] = txt(re.search(r'class="slabel">(.*?)</p>', main, re.S).group(1))
    out['title'] = txt(re.search(r'jdh__t">(.*?)</h1>', main, re.S).group(1))
    lv = re.search(r'jdh__lv">(.*?)</p>', main, re.S)
    out['level_label'] = txt(lv.group(1)) if lv else ''
    st = re.search(r'<p class="jdh__st">(.*?)</p>', main, re.S)
    if st: out['status_note'] = st.group(1).strip()
    cm = re.search(r'</nav>\s*(<!--.*?-->)\s*<section class="jdh', main, re.S)
    if cm: out['head_comment'] = cm.group(1)
    hn = re.search(r'</dl>\s*<p class="note">(.*?)</p>', main, re.S)
    if hn: out['header_note'] = hn.group(1).strip()

    # 冒頭のサマリー
    summary = []
    for i in re.findall(r'<div class="jdsum__i">(.*?)</div>', re.search(
            r'<dl class="jdsum">(.*?)</dl>', main, re.S).group(1), re.S):
        dt = txt(re.search(r'<dt>(.*?)</dt>', i, re.S).group(1))
        dd = re.search(r'<dd class="jdsum__v(?: jdsum__v--big)?">(.*?)</dd>', i, re.S).group(1)
        sub = re.search(r'<span class="jdsum__s">(.*?)</span>', dd, re.S)
        row = {'dt': dt, 'dd': txt(re.sub(r'<span class="jdsum__s">.*?</span>', '', dd, flags=re.S)),
               'big': 'jdsum__v--big' in i}
        if sub: row['sub'] = txt(sub.group(1))
        summary.append(row)
    out['summary'] = summary

    # 本文セクション
    secs = []
    for sec in re.findall(r'<section class="jdsec reveal">(.*?)</section>', main, re.S):
        h = re.search(r'<h2 class="jdsec__h"><span class="en">(\d+)</span>(.*?)</h2>', sec, re.S)
        body = sec[h.end():]
        blocks = []
        pos = 0
        pat = re.compile(
            r'<p class="jdtext">(?P<text>.*?)</p>'
            r'|<p class="jdsub(?P<first> jdsub--first)?">(?P<sub>.*?)</p>'
            r'|<p class="jdtag(?P<tagw> jdtag--w)?">(?P<tag>.*?)</p>'
            r'|<ul class="(?P<ulc>jdcards|jdlist|jdben)">(?P<ul>.*?)</ul>'
            r'|<div class="jdspec">(?P<spec>.*?)</div>'
            r'|<p class="note">(?P<note>.*?)</p>'
            r'|<p class="jdrel">(?P<rel>.*?)</p>', re.S)
        for m in pat.finditer(body):
            if m.group('text') is not None:
                blocks.append({'type': 'text', 'value': m.group('text').strip()})
            elif m.group('sub') is not None:
                blocks.append({'type': 'sub', 'value': txt(m.group('sub')),
                               'first': bool(m.group('first'))})
            elif m.group('tag') is not None:
                blocks.append({'type': 'tag', 'value': txt(m.group('tag')),
                               'w': bool(m.group('tagw'))})
            elif m.group('ul') is not None:
                items = [i.strip() for i in re.findall(r'<li>(.*?)</li>', m.group('ul'), re.S)]
                blocks.append({'type': m.group('ulc'), 'items': items})
            elif m.group('spec') is not None:
                blocks.append({'type': 'spec', 'rows': parse_spec(m.group('spec'))})
            elif m.group('note') is not None:
                blocks.append({'type': 'note', 'html': m.group('note').strip()})
            elif m.group('rel') is not None:
                links = [{'href': a, 'label': txt(l)} for a, l in
                         re.findall(r'<a class="btn btn--ghost" href="([^"]+)">(.*?)<span', m.group('rel'), re.S)]
                blocks.append({'type': 'rel', 'links': links})
        secs.append({'no': h.group(1), 'title': txt(h.group(2)), 'blocks': blocks})
    out['sections'] = secs

    # NEXT STEP（応募導線）
    e = re.search(r'<section class="entry">(.*?)</section>', main, re.S)
    if e:
        h2 = re.search(r'<h2>(.*?)</h2>', e.group(1), re.S)
        p = re.search(r'</h2>\s*<p>(.*?)</p>', e.group(1), re.S)
        out['entry'] = {'h2': h2.group(1).strip() if h2 else '',
                        'lead': p.group(1).strip() if p else ''}

    # head
    out['seo_title'] = txt(re.search(r'<title>(.*?)</title>', s, re.S).group(1))
    out['seo_description'] = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    out['canonical'] = re.search(r'<link rel="canonical" href="([^"]*)"', s).group(1)
    ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    out['jsonld'] = [json.loads(x) for x in ld]
    return out


def top_sections(html):
    """ネストした <section> を正しく分けて、最上位のものだけ返す"""
    out, depth, start = [], 0, None
    for m in re.finditer(r'<section\b[^>]*>|</section>', html):
        if m.group(0).startswith('</'):
            depth -= 1
            if depth == 0 and start is not None:
                out.append(html[start:m.end()]); start = None
        else:
            if depth == 0: start = m.start()
            depth += 1
    return out


def parse_driver(path):
    s = open(path, encoding='utf-8').read()
    main = re.search(r'<main id="main">(.*?)</main>', s, re.S).group(1)
    out = {'template': 'driver'}
    out['crumb'] = txt(re.search(r'<span aria-current="page">(.*?)</span>', main, re.S).group(1))
    ph = re.search(r'<section class="phead reveal">(.*?)</section>', main, re.S).group(1)
    out['slabel'] = txt(re.search(r'class="slabel">(.*?)</p>', ph, re.S).group(1))
    out['title'] = txt(re.search(r'class="ptitle">(.*?)</h1>', ph, re.S).group(1))
    lead = re.search(r'class="plead">(.*?)</p>', ph, re.S)
    out['lead'] = lead.group(1).strip() if lead else ''

    secs = []
    for body in top_sections(main):
        cls = re.match(r'<section[^>]*class="([^"]*)"', body)
        cls = cls.group(1) if cls else ''
        if 'phead' in cls:
            continue
        if 'entry' in cls:
            h2 = re.search(r'<h2>(.*?)</h2>', body, re.S)
            p2 = re.search(r'</h2>\s*<p>(.*?)</p>', body, re.S)
            out['entry'] = {'h2': h2.group(1).strip() if h2 else '',
                            'lead': p2.group(1).strip() if p2 else ''}
            continue
        sid = re.match(r'<section[^>]*id="([^"]*)"', body)
        sl = re.search(r'class="slabel">(.*?)</p>', body, re.S)
        st = re.search(r'class="stitle"[^>]*>(.*?)</h2>', body, re.S)
        sd = re.search(r'class="slead">(.*?)</p>', body, re.S)
        sec = {'id': sid.group(1) if sid else '',
               'slabel': txt(sl.group(1)) if sl else '',
               'title': st.group(1).strip() if st else '',
               'lead': sd.group(1).strip() if sd else ''}

        # 4つの特徴
        pts = [{'no': n, 'h': txt(h), 'body': b.strip()} for n, h, b in re.findall(
            r'<li class="drvpt"><span class="en">(\d+)</span><b>(.*?)</b><p>(.*?)</p></li>', body, re.S)]
        if pts: sec['points'] = pts

        # 箇条書きカード
        cards = re.search(r'<ul class="jdcards[^"]*">(.*?)</ul>', body, re.S)
        if cards:
            sec['cards'] = [i.strip() for i in re.findall(r'<li>(.*?)</li>', cards.group(1), re.S)]

        # 1日の流れ
        flow = []
        fl = re.search(r'<ol class="drvflow[^"]*">(.*?)</ol>', body, re.S)
        if fl:
            for n, h, items in re.findall(
                    r'<li><span class="en">(\d+)</span><b>(.*?)</b><ul>(.*?)</ul></li>', fl.group(1), re.S):
                flow.append({'no': n, 'h': txt(h),
                             'items': [i.strip() for i in re.findall(r'<li>(.*?)</li>', items, re.S)]})
        if flow: sec['flow'] = flow

        # 募集要項のブロック
        boxes = []
        for bm in re.finditer(
                r'<section class="drvbox(?P<wide> drvbox--wide)?">(?P<inner>.*?)</section>', body, re.S):
            groups = []
            for gm in re.finditer(
                    r'<h3 class="drvbox__h"(?: style="(?P<st>[^"]*)")?>'
                    r'<span class="en">(?P<no>\d+)</span>(?P<t>.*?)</h3>\s*'
                    r'<div class="spec"><dl>(?P<rows>.*?)</dl></div>', bm.group('inner'), re.S):
                groups.append({'no': gm.group('no'), 'title': txt(gm.group('t')),
                               'style': gm.group('st') or '', 'rows': parse_spec(gm.group('rows'))})
            boxes.append({'wide': bool(bm.group('wide')), 'groups': groups})
        if boxes: sec['boxes'] = boxes

        # 比較表
        cmp_ = re.search(r'<div class="spec reveal"><dl class="drvcmp">(.*?)</dl></div>', body, re.S)
        if cmp_:
            sec['compare'] = parse_spec(cmp_.group(1))

        # 注記
        notes = [{'html': h.strip(), 'style': st or ''} for st, h in
                 re.findall(r'<p class="note"(?: style="([^"]*)")?>(.*?)</p>', body, re.S)]
        if notes: sec['notes'] = notes

        # 関連リンク
        links = [{'href': a, 'label': txt(l), 'style': st or ''} for st, a, l in
                 re.findall(r'<p(?: style="([^"]*)")?><a class="btn btn--ghost" href="([^"]+)">(.*?)<span',
                            body, re.S)]
        if links: sec['links'] = links

        secs.append(sec)
    out['sections'] = secs
    out['seo_title'] = txt(re.search(r'<title>(.*?)</title>', s, re.S).group(1))
    out['seo_description'] = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    out['canonical'] = re.search(r'<link rel="canonical" href="([^"]*)"', s).group(1)
    ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    out['jsonld'] = [json.loads(x) for x in ld]
    return out


JOBS = [
    ('atsugi-member', 'jobs/openings/atsugi-member.html', 'openings'),
    ('engagement-member', 'jobs/openings/engagement-member.html', 'openings'),
    ('fde-associate', 'jobs/openings/fde-associate.html', 'openings'),
    ('fde-leader', 'jobs/openings/fde-leader.html', 'openings'),
    ('funabashi-associate', 'jobs/openings/funabashi-associate.html', 'openings'),
    ('higashihiroshima-member', 'jobs/openings/higashihiroshima-member.html', 'openings'),
    ('hr', 'jobs/openings/hr.html', 'openings'),
    ('staffing-sales-leader', 'jobs/openings/staffing-sales-leader.html', 'openings'),
    ('suma-manager', 'jobs/openings/suma-manager.html', 'openings'),
    ('system-engineer', 'jobs/openings/system-engineer.html', 'openings'),
    ('dts-route-driver', 'jobs/dts.html', 'driver'),
    ('large-driver', 'jobs/large-driver.html', 'driver'),
]

res = {}
for slug, rel, kind in JOBS:
    p = os.path.join(SITE, rel)
    d = parse_openings(p) if kind == 'openings' else parse_driver(p)
    d['source_path'] = rel
    res[slug] = d

# 公開中ページの proto-bar / entry 付随リンクも拾う（生成時に再現するため）
for slug, d in res.items():
    page = open(os.path.join(SITE, d['source_path']), encoding='utf-8').read()
    pb = re.search(r'<div class="proto-bar">(.*?)</div>', page, re.S)
    if pb: d['proto_note'] = pb.group(1)
    if d['template'] == 'driver':
        em = re.search(r'<section class="entry">(.*?)</section>', page, re.S).group(1)
        x = re.search(r'<div class="entry__ctas" style="margin-top:14px">'
                      r'<a class="btn btn--ghost btn--lg" href="([^"]+)">(.*?)<span', em, re.S)
        if x: d['entry_extra_link'] = {'href': x.group(1), 'label': txt(x.group(2))}
        for href, label in re.findall(
                r'<p class="entry__sec"(?: style="[^"]*")?><a href="([^"]+)"(?: data-cta="[^"]*")?>(.*?)</a></p>',
                em, re.S):
            if 'contact' in href: continue
            d['entry_sec_link'] = {'href': href, 'label': txt(label)}

if '--stdout' in sys.argv:
    print(json.dumps(res, ensure_ascii=False))
    sys.exit(0)

out = _opt('--out', 'site-jobs.json')
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'{len(res)} jobs → {out}')
for slug, d in res.items():
    n = sum(len(s.get('blocks', [])) for s in d.get('sections', [])) if d['template'] == 'openings' \
        else sum(len(s.get('boxes', [])) + len(s.get('points', [])) for s in d['sections'])
    print(f"  {slug:26} {d['template']:9} sections={len(d['sections']):2} blocks={n}")
