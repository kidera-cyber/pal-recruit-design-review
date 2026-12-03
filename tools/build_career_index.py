# -*- coding: utf-8 -*-
"""
===== CAREER INDEX v1：9職種セクションの正本 =====

HOME の「あなたの専門性が活きる仕事を探す。」（#work）を作り直す。
  ・円形の相関図を廃止し、職種ごとの精密な設計図イラストに置き換える
  ・左＝エディトリアルな職種インデックス／右＝選択職種のビジュアルと仕事内容
  ・スマートフォンは同じDOMのままアコーディオンに切り替える
  ・9職種の名称・英字・一行説明・募集状況・リンク先は既存の承認済み原稿のまま

  python3 -I tools/build_career_index.py --check
  python3 -I tools/build_career_index.py --apply
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)

import ci_scenes                                   # noqa: E402
import svg_min                                   # noqa: E402
import xv_bbox                                     # noqa: E402

HTML = os.path.join(ROOT, 'site/redesign/newtop-c-v2.html')
IMGDIR = os.path.join(ROOT, 'site/redesign/assets/images/career-index')
IMGREL = 'assets/images/career-index'
CSS = os.path.join(ROOT, 'site/redesign/assets/css/pal-career-index.css')
JS = os.path.join(ROOT, 'site/redesign/assets/js/pal-career-index.js')
JOBS = os.path.join(ROOT, 'site/redesign/entry/jobs.json')
VER = '20261203a'

START = '<!-- ===== CAREER INDEX v1 START'
END = '<!-- ===== CAREER INDEX v1 END ===== -->'
OLD_START = '<!-- ③ 9職種：目次インデックス＋連動ミニマップ -->'
OLD_END = '<!-- ④'

RED = '#E60012'

# ------------------------------------------------------------------ 9職種（承認済み原稿）
#   no / key / en / ja / one      … 現行 newtop-c-v2.html の data-* と同一
#   lead                          … work.html「この仕事らしさ」と同一
#   st                            … on=募集中 / off=募集なし / soon=募集予定
#   go / apply                    … 現行のリンク先と同一（apply が空＝募集要項なし）
ROLES = [
    dict(no='01', key='bpo',
         alt='物流センター運営の図版。保管ラックが並ぶ倉庫で、仕分けラインに荷物が流れ、作業者がカゴ車を運び、検品し、現場責任者が当日の計画と進みを確かめている。', en='BPO / Operation', ja='物流センター運営',
         one='現場を安定させ、改善を進める',
         lead='現場を安定して回しながら、より良い運営へ改善していくこと。改善が、そのまま現場の変化になります。',
         st='on', go='work.html#role-bpo', apply='jobs.html#job-bpo'),
    dict(no='02', key='clean',
         alt='衛生清掃・クレンリネスの図版。食品の製造ラインを衛生帽の作業者が高圧洗浄機とホースで洗っている。用具掛け、洗浄シンク、清掃カート、床の排水溝が並ぶ。', en='Cleanliness', ja='衛生清掃・クレンリネス',
         one='清掃を、計画と運用で支える',
         lead='清掃を実施するだけでなく、計画を考え、複数の現場の運営まで含めて支えること。',
         st='off', go='work.html#role-clean', apply=''),
    dict(no='03', key='fde',
         alt='FDEの図版。搬送ライン・検査ゲート・制御盤を観察して気づいた点を丸で囲み、現場で拾った課題をタブレットと図面に整理して技術の要件へ渡している。', en='Forward Deployed Engineer', ja='FDE',
         one='現場課題を技術につなぐ',
         lead='現場の課題を技術要件へ整理し、実際に動く仕組みまで持っていくこと。つくった仕組みが、現場に定着します。',
         st='on', go='work.html#role-fde', apply='jobs.html#job-fde'),
    dict(no='04', key='system',
         alt='システム・プロダクト開発の図版。執務室の机で物流センターの平面図・画面の流れ・コードを映しながら開発し、つくった仕組みが手前の現場端末で使われている。', en='System / Product', ja='システム・プロダクト開発',
         one='現場で使われる仕組みをつくる',
         lead='つくって引き渡すのではなく、現場で使われる状態まで関わること。見えなかったデータが、判断を変えます。',
         st='on', go='work.html#role-system', apply='jobs.html#job-system'),
    dict(no='05', key='dts',
         alt='配送・運行の図版。バースへ後退してくるトラックと出ていくトラック、カゴ車の積み込み、配車と運行の予定表を確かめる担当者。', en='DTS / Transport', ja='配送・運行',
         one='安全・品質・時間を守って届ける',
         lead='届けるだけでなく、安全・品質・時間を同時に守ること。組み直した計画が、そのとおり回ります。',
         st='on', go='work.html#role-dts', apply='jobs.html#job-driver'),
    dict(no='06', key='sales',
         alt='営業・事業開発の図版。商談テーブルに大判の現場レイアウト図を広げ、顧客と向き合いながら、壁の平面図と改善の見立てを指して話している。', en='Engagement / Sales・BizDev', ja='営業・事業開発',
         one='顧客課題を次の提案につなげる',
         lead='要望の裏にある、本当の課題を探すこと。一つの相談が、プロジェクトになります。',
         st='on', go='work.html#role-sales', apply='jobs.html#job-sales'),
    dict(no='07', key='mkt',
         alt='マーケティング・コンテンツ制作の図版。制作デスクでWebページのワイヤーフレーム・反応の推移・商談までのファネルを見ながらつくり、できたものが接点の端末や資料に届いている。', en='Marketing / Content', ja='マーケティング・コンテンツ制作',
         one='市場と現場の情報を、顧客との接点に変える',
         lead='市場・顧客・現場から情報を集め、Webやコンテンツに落とし込み、新しい接点や営業機会へつなげていくこと。',
         st='off', go='work.html#role-mkt', apply=''),
    dict(no='08', key='staffing',
         alt='人材派遣営業の図版。現場ごとの配置表と勤怠の端末を前に、配置先の物流現場で働く一人ひとりへ対応を結び、現場の担当者と話している。', en='Staffing Sales', ja='人材派遣営業',
         one='人材の提案から、物流現場の改善につなげる',
         lead='物流現場の人員課題に向き合いながら、勤怠管理や作業可視化の仕組みを活用し、自動化・省人化につながる提案にも関われること。',
         st='on', go='work.html#role-staffing', apply='jobs/openings/staffing-sales-leader.html'),
    dict(no='09', key='corp',
         alt='コーポレートの図版。執務室の面談ブースでの一対一、社内の相談を受けるカウンター、組織図、管理業務の机と書類棚。', en='Corporate', ja='コーポレート',
         one='人・組織・会社運営を支える',
         lead='日常業務を支えながら、社内の仕組み自体も改善していくこと。',
         st='soon', go='work.html#role-corp', apply='jobs.html#job-hr'),
]
ST_LABEL = {'on': '募集中', 'off': '募集なし', 'soon': '募集予定'}


# ------------------------------------------------------------------ 図版
def _clean(svg):
    """FVの部品を流用しているため、FV用のクラス名とSMILが混ざってくる。
       ・<animateMotion> は取り除く。この節は常時動くものを置かない方針。
       ・class 属性は全部落とす。外部ファイルの <img> として読むので、
         ページのCSSは届かない＝使われないクラス名が残るだけになる。
         （これで FV専用クラス palfv- の混入も構造的に起こらない。）"""
    svg = re.sub(r'<animateMotion\b[^>]*/>', '', svg)
    svg = re.sub(r'\s*class="[^"]*"', '', svg)
    return svg


# 整理は tools/svg_min.py（FVの設計図と共用）。絵そのものは簡略化しない。
# ここでは class を落としてよい（外部ファイルの <img> なのでページのCSSは届かない）。
def _minify(svg):
    return svg_min.minify(svg, keep_class=False)


def scenes():
    """9枚を同じ viewBox（＝同じ縮尺・同じ視点）で、独立したSVGファイルとして書き出す。
       職種ごとに絵は変えるが、人と設備の大きさは9枚で揃える。"""
    bodies = {k: _clean(f()) for k, f in ci_scenes.SCENES}
    boxes = {k: xv_bbox.bbox(b) for k, b in bodies.items()}
    x0 = min(b[0] for b in boxes.values()) - 6
    y0 = min(b[1] for b in boxes.values()) - 6
    x1 = max(b[2] for b in boxes.values()) + 6
    y1 = max(b[3] for b in boxes.values()) + 6
    vb = f'{x0:.1f} {y0:.1f} {x1-x0:.1f} {y1-y0:.1f}'
    px_w = round((x1 - x0) * 8)
    px_h = round((y1 - y0) * 8)
    out = {}
    for k, b in bodies.items():
        out[k] = _minify(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" '
            f'width="{px_w}" height="{px_h}">{b}</svg>')
    return out, (x1 - x0) / (y1 - y0), (px_w, px_h)


# ------------------------------------------------------------------ HTML
def job_counts():
    """求人の件数。3つの数が別物なので、取り違えないよう分けて返す。

       ・掲載   … サイトに載っている求人の総数（jobs.json の件数）
       ・受付中 … いま応募を受け付けている求人（accepting=true）
       ・予定   … 掲載はしているがまだ受け付けていない求人（listing_state='soon'）

       職種（領域）数の9とも、CAREER INDEX の募集状況（募集中6／なし2／予定1）とも
       別の数え方なので、「職種の募集中6」と「求人の掲載12」を混ぜて書かないこと。
       数は必ず entry/jobs.json から読む（PRM が書き出す公開用データ）。
       件数をこのファイルに直接書かない。"""
    try:
        d = json.load(open(JOBS, encoding='utf-8'))
        rows = d if isinstance(d, list) else d.get('jobs', [])
        if not rows:
            return None
        acc = sum(1 for r in rows if r.get('accepting'))
        soon = sum(1 for r in rows if r.get('listing_state') == 'soon')
        return {'total': len(rows), 'accepting': acc, 'soon': soon}
    except Exception:
        return None


def status_html(st, cls='ci__st'):
    lab = ST_LABEL[st]
    dot = '<span class="ci__dot" aria-hidden="true"></span>' if st == 'on' else ''
    return f'<span class="{cls} {cls}--{st}">{dot}{lab}</span>'


def img_tag(r, i, px):
    """図版は外部ファイルにして <img> で読む。
       ・最初に開いている職種は eager（すぐ出す）、残りは lazy。
         JavaScript があるときは残り8枚は display:none なので読み込まれず、
         切り替えで待たせないよう、読み終わったあとに手すきで先読みする（JS側）。
       ・width/height を持たせて、読み込み前から高さを確保する（表示のずれ防止）。
       ・alt は職種名と図版の中身を一致させる。読み込めなくても職種名・説明・CTAは残る。"""
    first = (i == 0)
    load = ('loading="eager" fetchpriority="high"' if first else 'loading="lazy"')
    return (f'<img class="ci__svg" src="{IMGREL}/{r["no"]}-{r["key"]}.svg?v={VER}" '
            f'width="{px[0]}" height="{px[1]}" alt="{r["alt"]}" '
            f'{load} decoding="async">')


def html_block(svgs, px):
    n = job_counts()
    o = []
    o.append('<!-- ===== CAREER INDEX v1 START：9職種セクションの作り直し =====\n'
             '  【廃止】円形の相関図（同心円＋職種名の点）。職種間の連携は CROSSOVER で扱う。\n'
             '  【構成】左＝職種インデックス／右＝選択職種の図版と仕事内容（PCでは sticky）。\n'
             '     スマートフォンは同じDOMのままアコーディオンに切り替える。\n'
             '  【文言】職種名・英字・一行説明・募集状況・リンク先は従来のまま。\n'
             '     仕事内容の説明は work.html の「この仕事らしさ」と同じ文章。\n'
             '  【描画】tools/build_career_index.py が正本。図版は assets/images/career-index/ に\n'
             '     9枚の独立したSVGとして書き出す。生成物を手で直さないこと。\n'
             '  【安全側】JavaScript が無くても9職種の情報とリンクはすべて読める。\n'
             '  ===== -->')
    o.append('<section class="secC" id="work">')
    o.append('<div class="wrap">')
    o.append('<div class="ci">')

    # ---- ヘッダー ----
    o.append('<div class="ci__head">')
    o.append('<div class="ci__headmain">')
    o.append('<p class="kicker2"><span class="kicker2__en en">Career Index</span></p>')
    o.append('<h2 class="ta-display ci__title">あなたの専門性が活きる仕事を探す。</h2>')
    o.append('<p class="slead ci__lead" data-cms="home.lead2">PALには9つの職種があります。'
             'それぞれ異なる専門性を持ち、必要な場面で連携しています。'
             '職種を選ぶと、その仕事の現場と内容が表示されます。</p>')
    o.append('</div>')
    o.append('<p class="ci__count">')
    o.append('<span class="ci__countno en" aria-hidden="true">09</span>')
    o.append('<span class="ci__countlab">職種<span class="ci__countsub">Fields</span></span>')
    if n:
        # 「掲載」と「応募受付中」は別の数。片方だけ書くと jobs.html と食い違う。
        note = [f'応募受付中 {n["accepting"]} 件']
        if n['soon']:
            note.append(f'募集予定 {n["soon"]} 件')
        o.append(f'<span class="ci__countjobs">掲載中の求人 <b>{n["total"]}</b> 件'
                 f'<span class="ci__countnote">（{"／".join(note)}）</span>'
                 f'<a class="ci__countlink" href="jobs.html">募集職種を見る</a></span>')
    o.append('</p>')
    o.append('</div>')

    # ---- 本体 ----
    o.append('<div class="ci__body">')
    for i, r in enumerate(ROLES):
        on = ' is-on' if i == 0 else ''
        o.append(
            f'<button type="button" class="ci__row{on}" id="ci-row-{r["key"]}" '
            f'data-k="{r["key"]}" aria-expanded="{"true" if i == 0 else "false"}" '
            f'aria-controls="ci-detail-{r["key"]}">'
            f'<span class="ci__no en">{r["no"]}</span>'
            f'<span class="ci__names"><b class="ci__ja">{r["ja"]}</b>'
            f'<span class="ci__en en">{r["en"]}</span></span>'
            f'{status_html(r["st"])}'
            f'<span class="ci__arrow" aria-hidden="true"></span>'
            '</button>')
        o.append(f'<div class="ci__detail{on}" id="ci-detail-{r["key"]}" '
                 f'data-k="{r["key"]}" role="group" aria-labelledby="ci-row-{r["key"]}">')
        o.append(f'<p class="ci__dno en" aria-hidden="true">{r["no"]}</p>')
        o.append(f'<div class="ci__art">{img_tag(r, i, px)}</div>')
        o.append('<div class="ci__txt">')
        o.append(f'<p class="ci__den en">{r["en"]}</p>')
        o.append(f'<h3 class="ci__dja">{r["ja"]}</h3>')
        o.append(f'<p class="ci__one">{r["one"]}</p>')
        o.append(f'<p class="ci__lead2">{r["lead"]}</p>')
        o.append(f'<p class="ci__dst">{status_html(r["st"], "ci__st")}</p>')
        o.append('<p class="ci__cta">')
        o.append(f'<a class="btn btn--ghost" href="{r["go"]}">仕事内容を見る'
                 '<span class="btn__ico" aria-hidden="true">▶</span></a>')
        if r['apply']:
            o.append(f'<a class="btn btn--red" href="{r["apply"]}">募集要項を見る'
                     '<span class="btn__ico" aria-hidden="true">▶</span></a>')
        else:
            note = ('現在この職種の募集要項はありません。' if r['st'] == 'off'
                    else '募集要項の公開を準備しています。')
            o.append(f'<span class="ci__noapply">{note}</span>')
        o.append('</p>')
        o.append('</div></div>')
    o.append('</div>')

    # ---- セクション全体のCTA ----
    o.append('<div class="ci__foot">')
    o.append('<p class="ci__note">「募集中」は、募集職種ページに募集要項がある職種です。'
             '勤務地・応募条件は<a class="textlink textlink--sm" href="jobs.html">募集職種</a>でご確認ください。</p>')
    o.append('<p class="ci__footlinks">'
             '<a class="textlink" href="work.html">職種ごとの仕事内容を見る</a>'
             '<a class="textlink" href="jobs.html">募集要項を確認する</a>'
             '</p>')
    o.append('</div>')

    o.append('</div></div></section>')
    o.append(END)
    return '\n'.join(o)


# ------------------------------------------------------------------ CSS
def css(ratio):
    return f"""/* ============================================================
   ===== PAL CAREER INDEX v1 =====
   HOME の9職種セクション（#work）専用。すべて .ci から始める。
   他セクション（FV＝.palfv／相関図＝.xv3）には触れない。

   作りの前提
     ・既定はスマートフォンと同じ縦積み（9職種の情報がすべて読める状態）。
       JavaScript が動いたときだけ .ci.is-js で2カラムに切り替える。
       → JS無効でも9職種の名称・説明・リンクがすべて読める。
     ・動きは職種の切り替えだけ。150〜260ms に収める。
   ============================================================ */
.ci{{--ci-ink:#171717;--ci-sub:#62666D;--ci-line:#E0E3E6;--ci-soft:#F7F7F8;
  --ci-red:{RED};--ci-edge:#858B92}}

/* ---------- ヘッダー ---------- */
.ci__head{{display:grid;gap:22px;align-items:end;
  padding-bottom:clamp(22px,2.6vw,30px);border-bottom:1px solid var(--ci-line)}}
.ci__headmain{{max-width:720px}}
.ci__title{{font-size:clamp(24px,3.2vw,40px);margin:0}}
.ci__lead{{margin-top:16px;max-width:640px}}
.ci__count{{display:flex;align-items:baseline;gap:14px;margin:0;flex-wrap:wrap}}
.ci__countno{{font-size:clamp(46px,6vw,78px);font-weight:900;line-height:.86;
  letter-spacing:-.02em;color:var(--ci-ink)}}
.ci__countlab{{font-size:13px;font-weight:700;color:var(--ci-ink);line-height:1.5}}
.ci__countsub{{display:block;font-size:10.5px;font-weight:400;letter-spacing:.16em;
  text-transform:uppercase;color:var(--ci-sub)}}
.ci__countjobs{{margin-left:auto;font-size:12.5px;color:var(--ci-sub);line-height:1.9}}
.ci__countjobs b{{font-size:17px;color:var(--ci-ink);margin:0 2px}}
.ci__countnote{{display:block;font-size:11.5px;color:var(--ci-sub);letter-spacing:.01em}}
.ci__countlink{{display:block;color:var(--ci-red);text-decoration:underline;font-size:12px}}
.ci__countlink:hover{{text-decoration:none}}

/* ---------- 一覧（既定＝縦積み・詳細は開いたまま） ---------- */
.ci__body{{margin-top:clamp(18px,2.2vw,26px)}}
.ci__row{{display:grid;width:100%;margin:0;padding:17px 2px 16px;border:0;
  border-bottom:1px solid var(--ci-line);background:none;cursor:pointer;
  grid-template-columns:auto minmax(0,1fr) auto auto;align-items:center;
  column-gap:clamp(12px,1.4vw,20px);text-align:left;font:inherit;color:inherit;
  position:relative;-webkit-appearance:none;appearance:none;
  transition:background-color .2s ease}}
.ci__row::before{{content:"";position:absolute;left:0;top:10px;bottom:10px;width:2px;
  background:var(--ci-red);opacity:0;transition:opacity .2s ease}}
.ci__no{{font-size:clamp(14px,1.2vw,17px);font-weight:700;letter-spacing:.04em;
  color:var(--ci-sub);transition:color .2s ease}}
.ci__names{{min-width:0}}
.ci__ja{{display:block;font-size:clamp(16.5px,1.42vw,19px);font-weight:800;line-height:1.45;
  color:var(--ci-ink);letter-spacing:-.005em;white-space:nowrap;
  overflow:hidden;text-overflow:ellipsis}}
.ci__en{{display:block;margin-top:4px;font-size:clamp(11px,1vw,12.5px);letter-spacing:.08em;
  color:var(--ci-sub)}}
.ci__st{{display:inline-flex;align-items:center;gap:6px;font-size:12px;white-space:nowrap;
  color:var(--ci-sub)}}
.ci__st--on{{color:var(--ci-ink);font-weight:700}}
.ci__st--soon{{color:var(--ci-sub);border:1px solid var(--ci-line);border-radius:2px;
  padding:2px 7px;font-size:11px}}
.ci__dot{{width:6px;height:6px;border-radius:50%;background:var(--ci-red);flex:0 0 auto}}
.ci__arrow{{width:14px;height:10px;position:relative;opacity:.3;transition:opacity .2s ease,transform .2s ease}}
.ci__arrow::before{{content:"";position:absolute;inset:0;margin:auto;width:8px;height:8px;
  border-right:1.5px solid var(--ci-ink);border-bottom:1.5px solid var(--ci-ink);
  transform:rotate(45deg);transform-origin:center}}
.ci__row:hover{{background:var(--ci-soft)}}
.ci__row:hover .ci__arrow{{opacity:.6}}
.ci__row:focus-visible{{outline:2px solid var(--ci-red);outline-offset:-2px}}
.ci__row.is-on::before{{opacity:1}}
.ci__row.is-on{{background:var(--ci-soft)}}
.ci__row.is-on .ci__no{{color:var(--ci-red)}}
.ci__row.is-on .ci__arrow{{opacity:1;transform:translateX(3px)}}

/* ---------- 詳細 ---------- */
.ci__detail{{padding:6px 2px 30px}}
.ci__dno{{margin:0;font-size:clamp(34px,4vw,54px);font-weight:900;line-height:.9;
  letter-spacing:-.02em;color:var(--ci-line)}}
.ci__art{{margin-top:6px;background:#fff;border:1px solid var(--ci-line);border-radius:2px;
  padding:clamp(8px,1.2vw,16px)}}
/* 図版は外部SVGの <img>。幅100%・比率固定で、読み込み前から高さを確保する。 */
.ci__svg{{display:block;width:100%;height:auto;aspect-ratio:{ratio:.4f};background:#fff}}
.ci__txt{{margin-top:clamp(16px,1.8vw,22px)}}
.ci__den{{margin:0;font-size:11.5px;letter-spacing:.14em;text-transform:uppercase;
  color:var(--ci-sub)}}
.ci__dja{{margin:7px 0 0;font-size:clamp(20px,2.1vw,27px);font-weight:800;line-height:1.35;
  color:var(--ci-ink)}}
.ci__one{{margin:9px 0 0;font-size:clamp(14px,1.25vw,16px);font-weight:700;
  color:var(--ci-red);line-height:1.8}}
.ci__lead2{{margin:12px 0 0;max-width:620px;font-size:clamp(13.5px,1.15vw,15px);
  line-height:2;color:var(--ci-ink)}}
.ci__dst{{margin:14px 0 0}}
.ci__cta{{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:16px 0 0}}
.ci__noapply{{font-size:12.5px;color:var(--ci-sub);line-height:1.8}}

/* ---------- セクションのまとめ ---------- */
.ci__foot{{margin-top:clamp(20px,2.4vw,30px);padding-top:clamp(16px,1.8vw,22px);
  border-top:1px solid var(--ci-line);display:grid;gap:12px}}
.ci__note{{margin:0;font-size:12.5px;line-height:1.9;color:var(--ci-sub)}}
.ci__footlinks{{display:flex;flex-wrap:wrap;gap:8px 28px;margin:0}}

/* ============================================================
   JavaScript があるとき：PCは2カラム、スマートフォンはアコーディオン
   ============================================================ */
.ci.is-js .ci__detail{{display:none}}
.ci.is-js .ci__detail.is-on{{display:block;animation:ci-in .24s ease both}}
@keyframes ci-in{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}

@media (min-width:861px){{
  .ci__head{{grid-template-columns:minmax(0,1fr) auto;gap:40px}}
  /* 明示的に9行つくる。行を明示しないと -1 が1行目を指し、
     右の詳細の高さが1行目（＝01の行）に乗って大きな空白ができる。 */
  .ci.is-js .ci__body{{display:grid;
    grid-template-columns:minmax(0,42%) minmax(0,58%);
    grid-template-rows:repeat(9,auto);
    column-gap:clamp(30px,3.6vw,56px);align-items:start}}
  .ci.is-js .ci__row{{grid-column:1}}
  .ci.is-js .ci__detail{{grid-column:2;grid-row:1/-1;align-self:start;
    position:sticky;top:calc(var(--palfv-hdr,72px) + 24px);padding:0 0 10px}}
  .ci.is-js .ci__row:first-of-type{{border-top:1px solid var(--ci-line)}}
  .ci__detail{{padding-top:0}}
  .ci__dno{{line-height:.82}}
}}

/* ---------- スマートフォン：アコーディオン ---------- */
@media (max-width:860px){{
  .ci__head{{gap:18px}}
  .ci__count{{align-items:center}}
  .ci__countjobs{{margin-left:0;width:100%}}
  .ci__row{{padding:15px 2px 14px;column-gap:10px;min-height:56px}}
  .ci__ja{{font-size:16.5px}}
  .ci__en{{font-size:11px}}
  .ci.is-js .ci__row.is-on{{border-bottom-color:transparent}}
  /* スマートフォンは開閉なので、向きの紛らわしい矢印ではなく ＋／− で示す */
  .ci__arrow{{width:14px;height:14px;opacity:.55}}
  .ci.is-js .ci__arrow::before{{inset:auto;top:50%;left:1px;right:1px;width:auto;height:0;
    margin:0;border:0;border-top:1.6px solid var(--ci-ink);transform:none}}
  .ci.is-js .ci__arrow::after{{content:"";position:absolute;left:50%;top:1px;bottom:1px;
    width:0;border-left:1.6px solid var(--ci-ink);transition:opacity .2s ease}}
  .ci.is-js .ci__row.is-on .ci__arrow{{opacity:1;transform:none}}
  .ci.is-js .ci__row.is-on .ci__arrow::after{{opacity:0}}
  .ci__detail{{padding:2px 2px 24px;border-bottom:1px solid var(--ci-line)}}
  .ci__dno{{font-size:30px}}
  .ci__cta{{gap:10px}}
  .ci__cta .btn{{width:100%;justify-content:center}}
}}

/* ---------- 動きを減らす設定 ---------- */
@media (prefers-reduced-motion:reduce){{
  .ci *,.ci *::before,.ci *::after{{animation:none!important;transition:none!important}}
}}
"""


# ------------------------------------------------------------------ JS
JS_SRC = """/* ============================================================
   ===== PAL CAREER INDEX v1 =====
   9職種の切り替え。PCは右側の詳細を差し替え、スマートフォンは
   選んだ職種の直下を開く（同じDOM・CSSだけで出し分けている）。
   JavaScript が無い／失敗しても、9職種の情報とリンクはすべて読める。
   ============================================================ */
(function () {
  'use strict';
  var root = document.querySelector('.ci');
  if (!root) { return; }

  var rows = [].slice.call(root.querySelectorAll('.ci__row'));
  var details = [].slice.call(root.querySelectorAll('.ci__detail'));
  if (!rows.length) { return; }

  root.classList.add('is-js');

  var mqSP = window.matchMedia ? window.matchMedia('(max-width:860px)') : null;
  function isSP() { return !!(mqSP && mqSP.matches); }

  function detailOf(k) {
    for (var i = 0; i < details.length; i++) {
      if (details[i].getAttribute('data-k') === k) { return details[i]; }
    }
    return null;
  }

  function select(k, close) {
    rows.forEach(function (r) {
      var on = r.getAttribute('data-k') === k && !close;
      r.classList.toggle('is-on', on);
      r.setAttribute('aria-expanded', String(on));
    });
    details.forEach(function (d) {
      d.classList.toggle('is-on', d.getAttribute('data-k') === k && !close);
    });
  }

  rows.forEach(function (r) {
    r.addEventListener('click', function () {
      var k = r.getAttribute('data-k');
      // スマートフォンは同じ職種をもう一度押すと閉じる（アコーディオン）
      var close = isSP() && r.classList.contains('is-on');
      select(k, close);
    });
  });

  // ←→↑↓ / Home / End で職種を移動する
  root.addEventListener('keydown', function (e) {
    var cur = rows.indexOf(document.activeElement);
    if (cur < 0) { return; }
    var to = -1;
    if (e.key === 'ArrowDown' || e.key === 'ArrowRight') { to = (cur + 1) % rows.length; }
    else if (e.key === 'ArrowUp' || e.key === 'ArrowLeft') { to = (cur - 1 + rows.length) % rows.length; }
    else if (e.key === 'Home') { to = 0; }
    else if (e.key === 'End') { to = rows.length - 1; }
    else { return; }
    e.preventDefault();
    rows[to].focus();
    select(rows[to].getAttribute('data-k'), false);
  });

  // 幅が変わったとき：PCでは必ず1つ開いた状態にする
  function onResize() {
    if (!isSP() && !root.querySelector('.ci__detail.is-on')) {
      select(rows[0].getAttribute('data-k'), false);
    }
  }
  if (mqSP && mqSP.addEventListener) { mqSP.addEventListener('change', onResize); }
  window.addEventListener('resize', onResize, { passive: true });

  select(rows[0].getAttribute('data-k'), false);

  // 図版（外部SVG）。読み込めなかったら枠ごと隠す。職種名・説明・CTAはHTMLにあるので残る。
  var imgs = [].slice.call(root.querySelectorAll('.ci__svg'));
  imgs.forEach(function (im) {
    im.addEventListener('error', function () {
      var art = im.parentNode;
      if (art && art.classList.contains('ci__art')) { art.style.display = 'none'; }
    });
  });

  // ===== CI-PREFETCH v2 START：図版の先読み =====
  //  非選択の職種は display:none なので lazy のまま読み込まれない。切り替えの
  //  たびに待たせないよう、邪魔にならない時間に読んでおく。
  //   ・初期表示とは競合させない（load のあと、さらに手すきの時間に回す）
  //   ・この節が画面に近づくまで読まない（ここまで来ない人には読み込ませない）
  //   ・読む順は「選択中 → その隣 → 外側へ」。次に押される可能性が高い順。
  //   ・行に触れた／フォーカスが乗った時点で、その職種の1枚を先に読む
  //   ・通信節約（Save-Data）のときは一括先読みをしない。触れた1枚だけ読む。
  //   ・低速回線（2g / slow-2g）も一括はしない。3g は隣の2枚までにとどめる。
  //   ・Network Information API が無いブラウザでは、従来どおり全部読む。
  //  読み込み済みの図版はブラウザのキャッシュから再利用され、二重には取りに行かない。
  var warmed = {};
  function warmOne(im) {
    if (!im || warmed[im.src]) { return; }
    warmed[im.src] = 1;
    var pre = new Image();
    pre.src = im.src;
  }

  var conn = navigator.connection || navigator.mozConnection || navigator.webkitConnection || null;
  function saveData() { return !!(conn && conn.saveData); }
  function budget() {
    // 一括先読みで読む枚数。API が無ければ全部。
    if (saveData()) { return 0; }
    var t = conn && conn.effectiveType;
    if (t === 'slow-2g' || t === '2g') { return 0; }
    if (t === '3g') { return 2; }
    return imgs.length;
  }

  // 選択中を起点に、近い順（右・左・右…）で並べ替える
  function orderFromCurrent() {
    var cur = 0;
    for (var i = 0; i < rows.length; i++) {
      if (rows[i].classList.contains('is-on')) { cur = i; break; }
    }
    var seq = [], n = rows.length;
    for (var d = 0; d <= n; d++) {
      if (d === 0) { seq.push(cur); continue; }
      if (cur + d < n) { seq.push(cur + d); }
      if (cur - d >= 0) { seq.push(cur - d); }
    }
    return seq.map(function (i) {
      var det = detailOf(rows[i].getAttribute('data-k'));
      return det && det.querySelector('.ci__svg');
    });
  }

  function warmNearby() {
    var b = budget();
    if (b <= 0) { return; }
    var list = orderFromCurrent(), used = 0;
    for (var i = 0; i < list.length && used < b + 1; i++) {
      var im = list[i];
      if (!im || warmed[im.src]) { continue; }
      warmOne(im);
      used++;
    }
  }

  rows.forEach(function (r) {
    function hint() { var d = detailOf(r.getAttribute('data-k')); warmOne(d && d.querySelector('.ci__svg')); }
    r.addEventListener('pointerenter', hint);
    r.addEventListener('focus', hint);
    r.addEventListener('touchstart', hint, { passive: true });
  });

  function idle(fn) {
    if (window.requestIdleCallback) { window.requestIdleCallback(fn, { timeout: 2500 }); }
    else { window.setTimeout(fn, 1200); }
  }
  var near = false;
  function nearby() {
    function arrive() { near = true; idle(warmNearby); }
    if (!window.IntersectionObserver) { arrive(); return; }
    var io = new IntersectionObserver(function (es) {
      if (es.some(function (e) { return e.isIntersecting; })) { io.disconnect(); arrive(); }
    }, { rootMargin: '600px 0px' });
    io.observe(root);
  }
  // 職種を切り替えたら、新しい選択の隣を読んでおく（3g で2枚ずつ広げる）
  root.addEventListener('click', function () { if (near) { idle(warmNearby); } });
  // 回線状態が変わったら、そのときの条件でもう一度判断する
  if (conn && conn.addEventListener) {
    conn.addEventListener('change', function () { if (near) { idle(warmNearby); } });
  }
  if (document.readyState === 'complete') { nearby(); }
  else { window.addEventListener('load', nearby, { once: true }); }
  // ===== CI-PREFETCH v2 END =====
})();
"""


# ------------------------------------------------------------------ 組み立て
def splice(html, block):
    if START in html:
        i = html.index(START)
        j = html.index(END) + len(END)
        return html[:i] + block + html[j:]
    i = html.index(OLD_START)
    j = html.index(OLD_END, i)
    return html[:i] + block + '\n\n' + html[j:]


def drop_old_js(html):
    """旧ミニマップ連動のインラインJSを取り除く（円形相関図が無くなったため）。"""
    a = html.find('  /* 9職種：目次クリック→ミニマップ連動ハイライト */')
    if a < 0:
        return html
    tail = html.index('})();\n</script>', a)
    return html[:a] + html[tail:]


def drop_old_css(html):
    """使わなくなった .hybrole のインラインCSS（円形相関図ごと撤去したため）を外す。"""
    a = html.find('/* ---- 9職種：統合俯瞰図（目次インデックス＋ミニマップ連動） ---- */')
    if a < 0:
        return html
    b = html.index('.hybx__row{', a)
    return (html[:a]
            + '/* ---- 9職種：CAREER INDEX v1 へ移行。専用CSSは\n'
              '        assets/css/pal-career-index.css にある。\n'
              '        旧 .hybrole（目次＋円形ミニマップ）のCSSは撤去済み。 ---- */\n'
            + html[b:])


def ensure_assets(html):
    css_tag = f'<link rel="stylesheet" href="assets/css/pal-career-index.css?v={VER}">'
    js_tag = f'<script src="assets/js/pal-career-index.js?v={VER}" defer></script>'
    html = re.sub(r'<link rel="stylesheet" href="assets/css/pal-career-index\.css[^>]*>\n?', '', html)
    html = re.sub(r'<script src="assets/js/pal-career-index\.js[^>]*></script>\n?', '', html)
    a = re.search(r'<link rel="stylesheet" href="assets/css/pal-crossover\.css[^>]*>', html)
    html = html[:a.end()] + '\n' + css_tag + html[a.end():]
    b = re.search(r'<script src="assets/js/pal-crossover\.js[^>]*></script>', html)
    html = html[:b.end()] + '\n' + js_tag + html[b.end():]
    return html


def svg_path(r):
    return os.path.join(IMGDIR, f'{r["no"]}-{r["key"]}.svg')


def main():
    svgs, ratio, px = scenes()
    block = html_block(svgs, px)
    css_text = css(ratio)
    html = open(HTML, encoding='utf-8').read()
    new = ensure_assets(drop_old_css(drop_old_js(splice(html, block))))

    cur_css = open(CSS, encoding='utf-8').read() if os.path.exists(CSS) else ''
    cur_js = open(JS, encoding='utf-8').read() if os.path.exists(JS) else ''
    same_svg = True
    for r in ROLES:
        f = svg_path(r)
        cur = open(f, encoding='utf-8').read() if os.path.exists(f) else ''
        if cur != svgs[r['key']]:
            same_svg = False
    same = (new == html and css_text == cur_css and JS_SRC == cur_js and same_svg)

    tot = sum(len(v) for v in svgs.values())
    print(f'  図版 : 9枚 / 共通 viewBox（縦横比 {ratio:.3f}・{px[0]}×{px[1]}）')
    print(f'  SVG  : 合計 {tot:,} bytes（最大 {max(len(v) for v in svgs.values()):,} / '
          f'最小 {min(len(v) for v in svgs.values()):,}）')
    print(f'  HTML : {len(block):,} bytes')
    print(f'  CSS  : {len(css_text):,} bytes')
    print(f'  JS   : {len(JS_SRC):,} bytes')
    _c = job_counts()
    print('  求人件数（entry/jobs.json）: 掲載 %d 件／応募受付中 %d 件／募集予定 %d 件'
          % (_c['total'], _c['accepting'], _c['soon']) if _c else '  求人件数: 取得できず')

    if '--apply' in sys.argv:
        os.makedirs(IMGDIR, exist_ok=True)
        for r in ROLES:
            open(svg_path(r), 'w', encoding='utf-8').write(svgs[r['key']])
        open(HTML, 'w', encoding='utf-8').write(new)
        open(CSS, 'w', encoding='utf-8').write(css_text)
        open(JS, 'w', encoding='utf-8').write(JS_SRC)
        print('  → 反映しました。tools/build_home.py で home.html を作り直してください。')
        return 0
    print('  現在の正本と ' + ('一致' if same else '不一致'))
    return 0 if same else 1


if __name__ == '__main__':
    sys.exit(main())
