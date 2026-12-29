# data.json から読みもの記事（guide/*.html）とサイトマップを作る。
# 使い方: python3 tools/build_guides.py
import json, html, re, os, datetime, collections, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://sportscar-rental.pages.dev/"
D = [d for d in json.load(open(os.path.join(ROOT, "data.json"))) if d.get("active")]
TODAY = max(d["checked"] for d in D)  # 掲載データの確認日
BUILT = datetime.date.today().isoformat()  # サイトマップの更新日
e = html.escape

def num(v): return "?" if v is None else str(v)

def table(rows, note_col=False):
    if not rows:
        return "<p>今のところ該当する店は見つかっていません。</p>"
    out = ['<div class="tw"><table><thead><tr><th>店</th><th>主な車種</th><th>年齢</th><th>免許の年数</th><th>MT/AT</th><th>場所</th><th>料金の目安</th></tr></thead><tbody>']
    for d in rows:
        yrs = (num(d["years"]) + "年〜" if d["years"] is not None else {"none":"制限なし","unstated":"記載なし"}.get(d.get("yearsRule"),"?")) + ("<br><small>MTはMT免許から</small>" if d.get("mtFromMt") and "MT" in d["trans"] and d["years"] is not None else "")
        link = d.get("aff") or d["src"]
        rel = "sponsored noopener" if d.get("aff") else "noopener nofollow"
        pr = '<span class="pr">PR</span>' if d.get("aff") else ""
        out.append(f'<tr><td class="sh"><a href="{e(link)}" target="_blank" rel="{rel}">{e(d["shop"])}</a>{pr}<br><small>{e(d["plan"])}</small></td>'
                   f'<td data-l="主な車種"><span>{e(d["cars"])}</span></td><td data-l="年齢"><span>{agetxt(d)}</span></td><td data-l="免許の年数"><span>{yrs}</span></td><td data-l="MT/AT"><span>{e(d["trans"])}</span></td>'
                   f'<td data-l="場所"><span>{e(d["areaText"])}</span></td><td data-l="料金の目安"><span>{e(d.get("price") or "店のページで確認")}</span></td></tr>')
    out.append("</tbody></table></div>")
    return "".join(out)

def agetxt(d):
    if d["age"] is not None: return f'{d["age"]}歳〜'
    return {"none":"制限なし","unstated":"記載なし"}.get(d.get("ageRule"),"?")
def known(d): return d["age"] is not None or d["years"] is not None or d.get("ageRule") or d.get("yearsRule")
def has(d, pat): return re.search(pat, d["cars"] + d["plan"]) is not None
def sort(rows): return sorted(rows, key=lambda d: (d["age"] if d["age"] is not None else 99, d["years"] if d["years"] is not None else 99))

GUIDES = []
def guide(slug, title, desc, body):
    GUIDES.append((slug, title, desc, body))

# 1. 若い人向け
young = sort([d for d in D if known(d) and (d["age"] is None or d["age"] <= 21) and (d["years"] is None or d["years"] <= 1)])
guide("young-21", "21歳・免許1年でも借りられるスポーツカー・高級車レンタカー",
 "21歳以下・免許取得1年程度でも借りられるスポーツカーと高級車のレンタカーを、年齢と免許の年数の条件でまとめました。",
 f"""<p>スポーツカーや高級車のレンタカーは「25歳以上・免許3年以上」のような厳しい条件が多く、20代前半だと断られることがよくあります。それでも、条件のゆるい店は全国にいくつかあります。</p>
<p>このページでは、<b>21歳以下でも、免許を取って1年ほどでも借りられる可能性がある店</b>だけを集めました。「制限なし」は公式に制限がないと書かれている店、「記載なし」は公式に条件が書かれていない店です。記載なしの店は、予約の前に店へ確認してください。</p>
<h2>条件のゆるい店の一覧</h2>
{table(young)}
<h2>若い人が借りるときの注意</h2>
<ul>
<li>同じ店でも車種ごとに条件が違うことがあります。GT-Rやポルシェなど高価な車ほど条件が厳しくなりがちです。</li>
<li>年齢と年数を満たしていても、任意保険の加入やクレジットカード、デポジットを求められることがあります。</li>
<li>21歳未満や免許1年未満は「免責補償に入れない」店もあり、事故のときの自己負担が大きくなります。</li>
</ul>
<p>自分の年齢と免許の年数を入れて全店を判定するには、<a href="../">条件くらべのトップページ</a>を使ってください。</p>""")

# 2. MT の条件
mtrows = sort([d for d in D if "MT" in d["trans"] and known(d)])
guide("mt-license-years", "MT車のレンタカーの条件「MT免許になってから何年」とは？AT限定を解除した人の注意点",
 "MT車のレンタカーでよくある「MT免許取得後○年以上」の条件と、AT限定解除した人の数え方、条件がゆるい店をまとめました。",
 f"""<p>MT（マニュアル）車のスポーツカーを借りるとき、いちばん分かりにくいのが免許の年数の数え方です。店によって、<b>普通免許を取ってからの年数</b>で見るところと、<b>MTで運転できるようになってからの年数</b>で見るところがあります。</p>
<h2>AT限定を解除した人は年数が短くなる</h2>
<p>最初からMT免許で取った人は、免許を取った日からそのまま数えます。一方、AT限定で取ってあとから限定解除をした人は、<b>解除した日から数え直し</b>になる店があります。たとえば免許3年でも、解除が半年前なら「MT免許0.5年」と扱われます。</p>
<p>ただし実際には、年数が少し足りなくても店の判断で貸してくれることがあります。当サイトではこの場合を「MT年数だけ不足」として表示し、問い合わせてみる価値がある店として残しています。</p>
<h2>MT車を貸し出している店と条件</h2>
<p>「MTはMT免許から」とある店は、MT免許になってからの年数で判断する店です。</p>
{table(mtrows)}
<h2>確認しておきたいこと</h2>
<ul>
<li>予約の前に「AT限定を解除して○か月ですが借りられますか」と、日付を添えて聞くと確実です。</li>
<li>免許証の「AT限定」表記が消えているかどうか、更新前の免許証では裏面の記載も見られます。</li>
</ul>
<h2>これから免許を取る人・取った日を忘れそうな人へ</h2>
<p>普通免許の学科試験の問題は、<a href="https://license-cho.com/shiken-no-tomo/q/futsu">試験の友</a>で、登録なしで練習できます。免許を取った日と更新の期限は、<a href="https://license-cho.com/">ライセンス帳</a>に控えておけます。どちらも当サイトの運営者が作ったアプリで、ブラウザでも使えます。</p>
<p><a href="../">トップページ</a>で「MT免許になってから（年）」を入れると、MTの年数だけ足りない店も一緒に判定できます。</p>""")

# 3. GT-R
gtr = sort([d for d in D if has(d, r"GT-R|R3[2345]|BNR")])
guide("gtr-rental", "GT-Rをレンタカーで借りるには？R35とR32〜R34の年齢・免許の条件と料金",
 "日産GT-R（R35）とスカイラインGT-R（R32・R33・R34）を借りられるレンタカー店の年齢・免許の条件と料金の目安をまとめました。",
 f"""<p>GT-Rは国産スポーツカーの中でも特に人気が高く、レンタカーで借りたいという人も多い車です。現行のR35と、90年代のスカイラインGT-R（R32・R33・R34）では、借りられる店も条件もかなり違います。</p>
<h2>R35とR32〜R34の違い</h2>
<ul>
<li><b>R35（2007年〜）</b>：2ペダルのATなので、AT限定免許でも運転できます。メーカー系や高級車専門店が扱い、料金は1日3万〜7万円ほどが目安です。</li>
<li><b>R32〜R34</b>：すべてMT車です。台数が少なく、主に国産旧車・JDMを専門にする店が扱います。MT免許の年数を条件にする店が多くあります。</li>
</ul>
<h2>GT-Rを貸し出している店</h2>
{table(gtr)}
<h2>借りる前に</h2>
<ul>
<li>免責額（事故のときの自己負担）が10万〜30万円と高めの店が多いので、補償の内容を必ず確認してください。</li>
<li>走行距離の上限や、サーキット走行の禁止など、車種ごとの決まりがあることがあります。</li>
</ul>""")

# 4,5. 地域
def region(slug, name, title_area, prefs_note, rows_filter):
    rows = sort([d for d in D if rows_filter(d)])
    guide(slug, f"{title_area}でスポーツカー・高級車を借りられるレンタカー店まとめ",
     f"{title_area}でスポーツカーや高級車を借りられるレンタカー店を、年齢・免許の年数の条件と料金の目安つきでまとめました。",
     f"""<p>{title_area}でスポーツカーや高級車を借りられる店を、貸出の条件と一緒にまとめました。{prefs_note}</p>
<h2>{name}の店の一覧</h2>
{table(rows)}
<h2>選び方のポイント</h2>
<ul>
<li>まずは年齢と免許の年数を満たしているかを見て、次に料金と場所で選ぶと迷いません。</li>
<li>大手のレンタカー会社は料金が安めで、専門店は車種が豊富です。</li>
<li>人気の車は週末に埋まりやすいので、早めに予約するのがおすすめです。</li>
</ul>
<p>都道府県での絞り込みは<a href="../">トップページ</a>の「エリア」からできます。</p>""")
region("kansai", "関西", "大阪・関西", "大阪府を中心に、京都・兵庫・奈良などの店も含みます。", lambda d: "関西" in d["areas"])
region("kanto", "関東", "東京・関東", "東京都を中心に、神奈川・千葉・埼玉・茨城などの店も含みます。", lambda d: "関東" in d["areas"])

# 6. AT限定
atrows = sort([d for d in D if d["trans"] in ("AT", "2ペダル", "MT/AT", "車種による") and known(d)])
guide("at-only", "AT限定免許で乗れるスポーツカー・スーパーカーのレンタカー",
 "AT限定免許でも運転できるスポーツカー・スーパーカー（GT-R R35、ポルシェ、フェラーリなど）を借りられるレンタカー店をまとめました。",
 f"""<p>「スポーツカーはMTじゃないと乗れない」と思われがちですが、今のスポーツカーやスーパーカーの多くは2ペダル（AT）です。<b>AT限定免許でも運転できる車</b>はたくさんあります。</p>
<h2>AT限定で運転できる主な車</h2>
<ul>
<li>日産 GT-R（R35）、フェアレディZ（AT車）</li>
<li>ポルシェ 911・718（PDK）、タイカン</li>
<li>フェラーリ、ランボルギーニ、マクラーレンなどのスーパーカー</li>
<li>マツダ ロードスター、トヨタ GR86 のAT車</li>
</ul>
<h2>AT車を貸し出している店</h2>
<p>「MT/AT」「車種による」の店は、AT車があるかを予約の前に確認してください。</p>
{table(atrows)}
<p><a href="../">トップページ</a>で「AT限定免許」にチェックを入れると、AT車で借りられる店だけを判定できます。</p>""")


# ---- 地域別・車種別ページ（検索されやすい「地域名／車種名 ＋ レンタカー」向け） ----
def ok_at(d): return d["trans"] in ("AT", "2ペダル", "MT/AT", "車種による")
def ok_mt(d): return "MT" in d["trans"] or d["trans"] == "車種による"
def youngest(rows):
    k = [d for d in rows if known(d)]
    nolim = [d for d in k if d["age"] is None and d.get("ageRule") == "none"]
    if nolim: return f'{e(nolim[0]["shop"])}（年齢制限なし）'
    a = [d for d in k if d["age"] is not None]
    if not a: return ""
    m = min(a, key=lambda d: (d["age"], d["years"] if d["years"] is not None else 99))
    return f'{e(m["shop"])}（{m["age"]}歳から）'
def summary(rows, label):
    if not rows: return ""
    k = [d for d in rows if known(d)]
    y = youngest(rows)
    s = f'<div class="sum"><b>{e(label)}のまとめ</b><ul><li>見つかった店・プラン：<b>{len(rows)}件</b>（条件が分かっているのは{len(k)}件）</li>'
    if y: s += f'<li>年齢の条件がいちばんゆるい店：{y}</li>'
    s += f'<li>MT車がある店：{sum(map(ok_mt, rows))}件 ／ AT車がある店：{sum(map(ok_at, rows))}件</li></ul></div>'
    return s
def faq(items):
    q = "".join(f'<h3>{e(a)}</h3><p>{b}</p>' for a, b in items)
    ld = json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":a,"acceptedAnswer":{"@type":"Answer","text":re.sub(r"<[^>]+>","",b)}} for a,b in items]}, ensure_ascii=False)
    return f'<h2>よくある質問</h2>{q}<script type="application/ld+json">{ld}</script>'
def agefaq(rows, label):
    y = youngest(rows)
    if not y: return (f"{label}は何歳から借りられますか？", "店によって違います。条件が公式に書かれていない店が多いので、予約の前に確認してください。")
    return (f"{label}は何歳から借りられますか？", f"今わかっている中では、{y}がいちばんゆるい条件です。多くの店は21〜25歳以上・免許1〜3年以上を条件にしています。")

PREFS = [("tokyo","東京都","東京"),("osaka","大阪府","大阪"),("nagoya","愛知県","名古屋・愛知"),("kanagawa","神奈川県","神奈川・横浜"),
         ("hokkaido","北海道","北海道・札幌"),("fukuoka","福岡県","福岡"),("okinawa","沖縄県","沖縄"),("hyogo","兵庫県","神戸・兵庫")]
REGION_SLUGS = []
for slug, pref, label in PREFS:
    rows = sort([d for d in D if pref in d.get("prefs", [])])
    if len(rows) < 4: continue
    REGION_SLUGS.append(("area-" + slug, label))
    ar = collections.Counter(a for d in rows for a in d["areas"]).most_common(1)[0][0]
    guide("area-" + slug, f"{label}でスポーツカーを借りられるレンタカー｜年齢・免許の条件と料金",
     f"{label}でスポーツカー・高級車・MT車を借りられるレンタカー店{len(rows)}件を、年齢・免許の年数の条件と料金の目安つきで比較しました。",
     f"""<p>{label}でスポーツカーや高級車、MT車を借りられるレンタカー店を、貸出の条件（年齢・免許を取ってからの年数）と料金の目安と一緒にまとめました。</p>
{summary(rows, label)}
<h2>{label}の店の一覧</h2>
{table(rows)}
{faq([agefaq(rows, label + "のスポーツカーのレンタカー"),
      (f"{label}でMT車のスポーツカーは借りられますか？", f"はい。{label}ではMT車を扱う店・プランが{sum(map(ok_mt, rows))}件あります。MT車は「MT免許を取ってから○年以上」が条件になることが多いので、AT限定を解除した人は特に注意してください。"),
      ("AT限定免許でも借りられますか？", f"AT車のある店・プランが{sum(map(ok_at, rows))}件あります。GT-R（R35）やポルシェ、フェアレディZのAT車などはAT限定でも運転できます。")])}
<p>自分の年齢と免許の年数を入れて判定するには、<a href="../?area={urllib.parse.quote(ar)}&amp;pref={urllib.parse.quote(pref)}">トップページ（{e(pref)}で絞り込み済み）</a>を使ってください。</p>""")

CARS = [
 ("gr86","GR86・86・BRZ", r"GR ?86|GT86|86 GT|(^|[・（ ])86(?![0-9])|BRZ", "トヨタGR86（86）とスバルBRZは兄弟車で、FRの扱いやすいスポーツカーとしてレンタカーでも人気です。MT・ATの両方があります。"),
 ("roadster","ロードスター", r"ロードスター", "マツダ ロードスターは軽くて扱いやすいオープンカーです。MT車が多く、初めてのスポーツカーとして借りる人もたくさんいます。"),
 ("civic","シビック TYPE R・RS", r"シビック", "ホンダ シビック TYPE R（FL5など）とシビック RSは、6速MTだけのモデルです。MT免許が必要で、MT免許を取ってからの年数を条件にする店があります。"),
 ("fairlady-z","フェアレディZ", r"フェアレディ ?Z", "日産フェアレディZ（RZ34・Z34など）は、6速MTと9速ATの両方があります。店舗ごとにMT/ATと条件が違うことがあるので注意してください。"),
 ("skyline","スカイライン・スカイラインGT-R", r"スカイライン|R3[234]|BNR3", "スカイラインGT-R（R32・R33・R34）はすべてMT車で、主に旧車・JDM専門店が貸し出しています。台数が少なく料金も高めです。"),
 ("porsche","ポルシェ（911・718・カイエンなど）", r"ポルシェ|911|ボクスター|718|カイエン|タイカン", "ポルシェは911・718（ボクスター・ケイマン）・タイカン・カイエンなどが借りられます。ほとんどが2ペダル（PDK）なので、AT限定免許でも運転できるものが多いです。"),
 ("gr-yaris","GRヤリス", r"GR ?ヤリス", "トヨタ GRヤリスは4WDのホットハッチで、6速MTと8速ATがあります。取り扱う店はまだ少なめです。"),
 ("supra","GRスープラ・スープラ", r"スープラ", "トヨタ GRスープラはATが中心で、6速MTのモデルもあります。80スープラ（JZA80）を扱う旧車専門店もあります。"),
 ("swift-sport","スイフトスポーツ", r"スイフト ?スポーツ", "スズキ スイフトスポーツは、安い料金でMTのスポーツ走行を楽しめる車です。年齢制限なしの店もあり、若い人でも借りやすい車種です。"),
 ("rx7","RX-7", r"RX-?7", "マツダ RX-7（FD3S・FC3S）はロータリーエンジンのスポーツカーで、主に旧車・JDM専門店が扱っています。"),
 ("s660","S660・コペン（軽スポーツ）", r"S660|コペン|ビート", "ホンダ S660やダイハツ コペンなどの軽スポーツカーは、料金が安く条件もゆるめのことが多いです。"),
 ("supercar","フェラーリ・ランボルギーニなどのスーパーカー", r"フェラーリ|ランボルギーニ|ウラカン|マクラーレン", "フェラーリやランボルギーニなどのスーパーカーは2ペダルなので、AT限定免許でも運転できます。年齢・免許の条件と保証金（デポジット）が厳しめです。"),
]
CAR_SLUGS = []
for slug, name, pat, intro in CARS:
    rows = sort([d for d in D if re.search(pat, d["cars"] + d["plan"])])
    if len(rows) < 2: continue
    CAR_SLUGS.append(("car-" + slug, name))
    guide("car-" + slug, f"{name}をレンタカーで借りるには？年齢・免許の条件と料金を比較",
     f"{name}を借りられるレンタカー店{len(rows)}件の、年齢・免許の年数・MT/ATの条件と料金の目安をまとめました。",
     f"""<p>{intro}</p>
{summary(rows, name)}
<h2>{name}を借りられる店</h2>
<p>同じ店でも車種ごとに条件が違うことがあります。「主な車種」の欄で、{name}が含まれているか確認してください。</p>
{table(rows)}
{faq([agefaq(rows, name),
      (f"{name}のレンタカー料金はいくらくらいですか？", "店や時期によって大きく違います。上の表の「料金の目安」を参考にして、正確な料金は各店の公式ページで確認してください。")])}
<p>自分の年齢と免許の年数で判定するには、<a href="../">トップページ</a>の「車種から探す」を使ってください。</p>""")

STYLE = """body{margin:0;background:#0e1013;color:#e8ecef;font-family:"Hiragino Sans","Noto Sans JP",system-ui,sans-serif;line-height:1.8}
.wrap{max-width:900px;margin:0 auto;padding:24px 18px 48px}a{color:#f0b429}
h1{font-size:23px;line-height:1.5;margin:8px 0 14px}h2{font-size:18px;margin:30px 0 10px;border-left:4px solid #f0b429;padding-left:10px}
p,li{font-size:15px;color:#d3d9de}small{color:#9aa4ad}.meta{font-size:12.5px;color:#9aa4ad}
.tw{overflow-x:auto;border:1px solid #2a3036;border-radius:10px}table{border-collapse:collapse;width:100%;min-width:760px;font-size:13px}
th,td{padding:8px 10px;border-bottom:1px solid #2a3036;text-align:left;vertical-align:top}th{background:#171b20;color:#aab3bd;white-space:nowrap}
@media (max-width:640px){.tw{border:0;overflow:visible}table{min-width:0}thead{display:none}table,tbody,tr,td{display:block;width:100%}
tr{border:1px solid #2a3036;border-radius:10px;margin-bottom:10px;padding:8px 12px;background:#14171b}
td{border:0;padding:3px 0;display:grid;grid-template-columns:6.5em 1fr;gap:8px}td.sh{display:block;font-size:15px;padding-bottom:6px;border-bottom:1px solid #2a3036;margin-bottom:4px}
td::before{content:attr(data-l);color:#9aa4ad;font-size:12px}td.sh::before{content:none}}
.pr{font-size:10px;border:1px solid currentColor;border-radius:4px;padding:0 4px;margin-left:5px;color:#f0b429}
.sum{margin:14px 0;padding:12px 16px;border:1px solid #2a3036;border-radius:12px;background:#14171b}.sum ul{margin:6px 0 0;padding-left:20px}h3{font-size:15px;margin:18px 0 4px}
.cta{display:inline-block;margin-top:18px;padding:10px 16px;background:#f0b429;color:#111;border-radius:9px;font-weight:700;text-decoration:none}
.list a{display:block;padding:10px 0;border-bottom:1px solid #2a3036;text-decoration:none}nav{font-size:13px}
.prbox{margin:22px 0;padding:14px 16px;border:1px solid #3a3320;background:#1a1710;border-radius:12px;font-size:14px}.prbox a{font-weight:700;margin-left:4px}
.prl{list-style:none;padding:0;margin:8px 0 0;display:grid;gap:6px}.prl li{display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline}.prl a{margin-left:0}.prl small{color:#9aa4ad;font-size:12px}.prl img{position:absolute;width:1px;height:1px}
footer{color:#9aa4ad;font-size:12px;border-top:1px solid #2a3036;padding:18px;text-align:center}footer a{color:inherit}"""

def page(path, title, desc, body, canonical):
    note = '<p class="meta">当サイトはアフィリエイト広告（「PR」と表示したリンク）を利用しています。</p>'
    return f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><script>if(location.hostname.endsWith("github.io"))location.replace("https://sportscar-rental.pages.dev"+location.pathname.replace(/^\\/sports-rental-joken/,"").replace(/\\.html$/,"").replace(/\\/index$/,"/")+location.search+location.hash)</script><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}｜スポーツカー・高級車レンタカー 貸出条件くらべ</title>
<meta name="description" content="{e(desc)}"><link rel="canonical" href="{canonical}">
<link rel="icon" href="../favicon.ico" sizes="any"><link rel="icon" href="../favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="../apple-touch-icon.png"><meta name="theme-color" content="#0f1114"><meta property="og:image" content="https://sportscar-rental.pages.dev/og-image.png"><meta name="twitter:card" content="summary_large_image"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="article">
<style>{STYLE}</style></head><body><div class="wrap">
<nav><a href="../">トップ（条件くらべ）</a> ／ <a href="./">読みもの一覧</a></nav>
<h1>{e(title)}</h1><p class="meta">更新日 {TODAY}　／　掲載の条件は各店の公式ページなどで確認したものです。予約の前に必ず公式ページで確認してください。</p>{note}
{body}
<a class="cta" href="../">自分の年齢と免許の年数で判定する →</a>
<aside class="prbox"><span class="pr">PR</span> スポーツカー以外の普通のレンタカーやカーシェアも探すなら<ul class="prl"><li><a href="https://px.a8.net/svt/ejp?a8mat=4BILSV+BBTZPE+1EQO+TSBEA" target="_blank" rel="sponsored noopener">たびらいレンタカー</a><small>大手レンタカー会社をまとめて比較</small><img border="0" width="1" height="1" src="https://www19.a8.net/0.gif?a8mat=4BILSV+BBTZPE+1EQO+TSBEA" alt="" loading="lazy"></li><li><a href="https://px.a8.net/svt/ejp?a8mat=4BILSV+BB8K3M+AD2+2TAWKY" target="_blank" rel="sponsored noopener">エアトリレンタカー</a><small>全国のレンタカーを最安値で検索</small><img border="0" width="1" height="1" src="https://www14.a8.net/0.gif?a8mat=4BILSV+BB8K3M+AD2+2TAWKY" alt="" loading="lazy"></li><li><a href="https://px.a8.net/svt/ejp?a8mat=4BILSV+BAN4HU+35UM+5YJRM" target="_blank" rel="sponsored noopener">レンナビ</a><small>50社以上のレンタカーを比較</small><img border="0" width="1" height="1" src="https://www11.a8.net/0.gif?a8mat=4BILSV+BAN4HU+35UM+5YJRM" alt="" loading="lazy"></li><li><a href="https://px.a8.net/svt/ejp?a8mat=4BILSV+BDMAIQ+43U8+HV7V6" target="_blank" rel="sponsored noopener">カーシェア EARTHCAR</a><small>入会金・月会費0円のカーシェア</small><img border="0" width="1" height="1" src="https://www19.a8.net/0.gif?a8mat=4BILSV+BDMAIQ+43U8+HV7V6" alt="" loading="lazy"></li></ul></aside>
</div><footer><a href="../privacy">運営者情報・プライバシーポリシー・広告について</a></footer></body></html>"""

os.makedirs(os.path.join(ROOT, "guide"), exist_ok=True)
for slug, title, desc, body in GUIDES:
    open(os.path.join(ROOT, "guide", slug + ".html"), "w").write(page(slug, title, desc, body, BASE + "guide/" + slug))
def lst(items): return '<ul class="list" style="list-style:none;padding:0">' + "".join(f'<li><a href="{s}"><b>{e(t)}</b><br><small>{e(ds)}</small></a></li>' for s, t, ds, _ in items) + "</ul>"
idx = ("<h2>条件・テーマ別</h2>" + lst([g for g in GUIDES if not g[0].startswith(("area-","car-"))])
       + "<h2>地域別</h2>" + lst([g for g in GUIDES if g[0].startswith("area-")])
       + "<h2>車種別</h2>" + lst([g for g in GUIDES if g[0].startswith("car-")]))
# トップページの「読みもの」欄も更新
top = open(os.path.join(ROOT, "index.html")).read()
links = ('<ul><li><a href="guide/young-21">21歳・免許1年でも借りられる店</a></li><li><a href="guide/mt-license-years">MT免許の年数の数え方とAT限定解除の注意点</a></li><li><a href="guide/gtr-rental">GT-Rをレンタカーで借りるには</a></li><li><a href="guide/at-only">AT限定で乗れるスポーツカー・スーパーカー</a></li><li><a href="guide/kansai">大阪・関西の店まとめ</a></li><li><a href="guide/kanto">東京・関東の店まとめ</a></li></ul>'
         + '<p class="gl"><b>地域から：</b>' + "".join(f'<a href="guide/{s}">{e(n)}</a>' for s, n in REGION_SLUGS) + '</p>'
         + '<p class="gl"><b>車種から：</b>' + "".join(f'<a href="guide/{s}">{e(n)}</a>' for s, n in CAR_SLUGS) + '</p>')
top = re.sub(r'(<section class="about panel guides">\s*<h2>読みもの</h2>\s*).*?(\s*</section>)', lambda m: m.group(1) + links + m.group(2), top, count=1, flags=re.S)
open(os.path.join(ROOT, "index.html"), "w").write(top)
open(os.path.join(ROOT, "guide", "index.html"), "w").write(page("index", "読みもの一覧", "スポーツカー・高級車レンタカーの貸出条件についての記事一覧です。", "<p>スポーツカー・高級車のレンタカーを借りるときに役立つ記事です。</p>" + idx, BASE + "guide/"))
urls = [BASE, BASE + "guide/", BASE + "privacy"] + [BASE + "guide/" + s for s, *_ in GUIDES]
open(os.path.join(ROOT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{u}</loc><lastmod>{BUILT}</lastmod></url>\n" for u in urls) + "</urlset>\n")
open(os.path.join(ROOT, "sitemap.txt"), "w").write("\n".join(urls) + "\n")
print(len(GUIDES), "guides;", {s: b.count("<tr>") - 1 for s, _, _, b in GUIDES})
