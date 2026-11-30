#!/usr/bin/env python3
# ============================================================
# ===== CMS v3：編集対象に安定した識別子を振る =====
#
# 採用サイトには同じクラス名の段落がいくつも並ぶ（例：cstory__lead が6個）。
# 「3番目の p.cstory__lead」のような指し方だと、ページを少し直しただけで
# 別の段落を指してしまい、1項目の変更で他の文章まで書き換わる恐れがある。
#
# そこで、編集対象の要素に data-cms="キー" を振る。
#   ・表示には影響しない属性で、デザイン・レイアウトは変わらない
#   ・既に data-cms がある要素は、順番が変わっても同じキーのまま
#   ・何度実行しても同じ結果になる（冪等）
#
# あわせて、OGP タグが無いページに og:title / og:description / og:image を足す。
# 値は既存の <title> と meta description から作り、文言は新しく作らない。
#
#   python3 -I tools/stamp_cms.py              反映
#   python3 -I tools/stamp_cms.py --check      変更が必要か確認するだけ
#   python3 -I tools/stamp_cms.py --root <dir> 出力先を変える
# ============================================================
import os, re, sys, html, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _opt(name, default):
    if name in sys.argv:
        i = sys.argv.index(name)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


SITE = os.path.abspath(_opt('--root', os.path.join(ROOT, 'site', 'redesign')))
CHECK = '--check' in sys.argv
JSON_OUT = '--json' in sys.argv

# ページごとに「どのクラスの要素へ、どんな接頭辞でキーを振るか」
# 連番は、そのページの中での出現順（1始まり）。
PAGES = {
    # home.html は newtop-c-v2.html から生成するため、正本側にも同じキーを振る
    # （home.html だけに振ると、build_home.py の再生成で消えてしまう）
    'newtop-c-v2.html': {'page': 'home', 'targets': [
        ('h2', 'stitle', 'sec'), ('p', 'slead', 'lead')]},
    'home.html': {'page': 'home', 'targets': [
        ('h2', 'stitle', 'sec'), ('p', 'slead', 'lead')]},
    'about.html': {'page': 'about', 'targets': [
        ('h2', 'stitle', 'sec'), ('p', 'slead', 'lead'), ('p', 'xp__vh', 'value')]},
    'work.html': {'page': 'work', 'targets': [
        ('h2', 'stitle', 'sec'), ('p', 'slead', 'lead'), ('p', 'rdeep__lead', 'role')]},
    'people.html': {'page': 'people', 'targets': [
        ('h2', 'stitle', 'sec'), ('p', 'slead', 'lead'), ('p', 'pvx__t', 'voice')]},
    'career.html': {'page': 'career', 'targets': [
        ('h2', 'stitle', 'sec'), ('p', 'slead', 'lead'),
        ('p', 'cstory__lead', 'story'), ('p', 'cstory__sub', 'storysub'),
        ('h3', 'cpanel__h', 'panel')]},
    'jobs.html': {'page': 'jobs', 'targets': [
        ('h2', 'stitle', 'sec'), ('p', 'slead', 'lead'), ('p', 'jgroup__lead', 'group')]},
    'faq.html': {'page': 'faq', 'targets': [
        ('h2', 'stitle', 'sec'), ('p', 'plead', 'lead'), ('h3', 'faqcat__h', 'cat')]},
}
for n in ('bpo', 'cleaning', 'corporate', 'dts', 'fde', 'sales', 'system'):
    PAGES[f'people/{n}.html'] = {'page': f'people_{n}', 'targets': [('h1', None, 'h1')]}

E = html.escape


def stamp(src, page, targets):
    """対象要素に data-cms を振る。既にある要素は触らない。"""
    added = []
    for tag, cls, prefix in targets:
        if cls:
            pat = re.compile(rf'<{tag}\b([^>]*\bclass="[^"]*\b{re.escape(cls)}\b[^"]*"[^>]*)>')
        else:
            pat = re.compile(rf'<{tag}\b([^>]*)>')
        n = [0]

        def rep(m):
            n[0] += 1
            attrs = m.group(1)
            if 'data-cms=' in attrs:
                return m.group(0)
            key = f'{page}.{prefix}{n[0]}'
            added.append(key)
            return f'<{tag}{attrs} data-cms="{key}">'

        src = pat.sub(rep, src)
    return src, added


OG_RE = re.compile(r'<meta\s+property="og:')


def add_ogp(src, rel):
    """OGP が無いページに og:title / og:description / og:type / og:image を足す。
       値は既存の title と description から作り、新しい文言は作らない。"""
    if OG_RE.search(src):
        return src, False
    t = re.search(r'<title>(.*?)</title>', src, re.S)
    d = re.search(r'<meta\s+name="description"\s+content="(.*?)"', src, re.S)
    if not t:
        return src, False
    title = t.group(1).strip()
    desc = (d.group(1).strip() if d else '')
    depth = rel.count('/')
    img = '../' * depth + 'assets/images/ogp.png'
    block = (
        '\n<!-- ===== OGP v1：SNS共有時の表示。値は title / description と同じものを使う。\n'
        '     PRM の採用サイトCMSから編集できます。 ===== -->\n'
        f'<meta property="og:type" content="website">\n'
        f'<meta property="og:title" content="{E(title, quote=True)}">\n'
        f'<meta property="og:description" content="{E(desc, quote=True)}">\n'
        f'<meta property="og:image" content="{img}">\n'
        f'<meta name="twitter:card" content="summary_large_image">\n'
    )
    # description の直後、無ければ </title> の直後に入れる
    if d:
        i = d.end()
    else:
        i = t.end()
    # 行末まで進める
    j = src.find('\n', i)
    i = j if j >= 0 else i
    return src[:i] + block + src[i:], True


def main():
    results = []
    for rel, cfg in PAGES.items():
        path = os.path.join(SITE, rel)
        if not os.path.exists(path):
            results.append((rel, 'MISSING', [], False)); continue
        src = orig = open(path, encoding='utf-8').read()
        src, added = stamp(src, cfg['page'], cfg['targets'])
        src, og = add_ogp(src, rel)
        state = 'same' if src == orig else ('DIFF' if CHECK else 'updated')
        if src != orig and not CHECK:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(src)
        results.append((rel, state, added, og))

    if JSON_OUT:
        print(json.dumps({
            'ok': not (CHECK and any(r[1] == 'DIFF' for r in results)),
            'root': SITE,
            'files': [{'path': r[0], 'state': r[1], 'keys': r[2], 'ogp_added': r[3]} for r in results],
        }, ensure_ascii=False))
        return
    for rel, state, added, og in results:
        extra = []
        if added: extra.append(f'data-cms {len(added)}件')
        if og: extra.append('OGP追加')
        print(f'  {state:8} {rel}  {" / ".join(extra)}')
    print(f'{len(results)} pages')


if __name__ == '__main__':
    main()
