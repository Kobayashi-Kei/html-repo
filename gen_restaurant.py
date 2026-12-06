#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""外食4銘柄 比較分析ページ生成。数字は各社決算短信で検証。"""
import json

data = json.load(open('/tmp/rest_prices.json'))

def ma(vals, n, i):
    if i + 1 < n: return None
    return sum(vals[i-n+1:i+1]) / n

def small_chart(ticker, color='#2563eb', zone=None):
    rows = data[ticker]
    closes = [r['c'] for r in rows]
    W, H = 420, 190
    PADL, PADR, PADT, PADB = 46, 8, 10, 20
    CW, CH = W - PADL - PADR, H - PADT - PADB
    vals = closes + [r['h'] for r in rows] + [r['l'] for r in rows]
    vmin, vmax = min(vals) * 0.97, max(vals) * 1.02
    def X(i): return PADL + CW * i / (len(rows) - 1)
    def Y(v): return PADT + CH * (vmax - v) / (vmax - vmin)
    def path(series):
        pts = []
        for i, v in enumerate(series):
            if v is not None:
                pts.append(f"{'M' if not pts else 'L'}{X(i):.1f},{Y(v):.1f}")
        return ' '.join(pts)
    ma25 = [ma(closes, 25, i) for i in range(len(rows))]
    ma75 = [ma(closes, 75, i) for i in range(len(rows))]
    zone_svg = ''
    if zone:
        lo, hi = zone
        zone_svg = (f'<rect x="{PADL}" y="{Y(hi):.1f}" width="{CW}" height="{(Y(lo)-Y(hi)):.1f}" fill="#16a34a" opacity="0.14"/>'
                    f'<text x="{PADL+4}" y="{Y(hi)-4:.1f}" font-size="9.5" fill="#15803d" font-weight="700">ゾーン {lo:,}〜{hi:,}</text>')
    grid = ''
    for frac in (0.25, 0.55, 0.85):
        v = vmin + (vmax - vmin) * frac
        grid += f'<text x="2" y="{Y(v)+3:.1f}" font-size="9.5" fill="#6b7280">{v:,.0f}</text>'
    return f'''<svg viewBox="0 0 {W} {H}" width="100%" role="img">
{grid}{zone_svg}
<path d="{path(ma75)}" fill="none" stroke="#f59e0b" stroke-width="1.2"/>
<path d="{path(ma25)}" fill="none" stroke="#38bdf8" stroke-width="1.2"/>
<path d="{path(closes)}" fill="none" stroke="{color}" stroke-width="1.6"/>
<text x="{PADL}" y="{H-4}" font-size="9.5" fill="#6b7280">1年チャート（黒系＝終値／青＝25日線／橙＝75日線）</text>
</svg>'''

charts = {
    '3097.T': small_chart('3097.T', '#1f2430', zone=(5500, 5780)),
    '3399.T': small_chart('3399.T', '#1f2430', zone=(4400, 4620)),
    '3197.T': small_chart('3197.T', '#1f2430', zone=(3350, 3460)),
    '7550.T': small_chart('7550.T', '#1f2430', zone=(11800, 12100)),
}

html = '''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>外食4銘柄 比較分析｜物語・山岡家・すかいらーく・ゼンショー（2026-12-06）</title>
<style>
  body { font-family: "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif; margin: 0; background: #f6f7fb; color: #1f2430; }
  .wrap { max-width: 920px; margin: 0 auto; padding: 20px 16px 48px; }
  h1 { font-size: 24px; margin: 8px 0 4px; line-height: 1.4; }
  .sub { color: #6b7280; font-size: 13px; margin-bottom: 18px; line-height: 1.6; }
  .card { background: #fff; border-radius: 16px; padding: 18px; margin: 16px 0; box-shadow: 0 2px 10px rgba(0,0,0,.06); }
  .card h2 { font-size: 19px; margin: 0 0 10px; }
  .card h3 { font-size: 15px; margin: 16px 0 6px; }
  .grid2 { display: flex; flex-wrap: wrap; gap: 12px; }
  .grid2 .mini { flex: 1 1 380px; background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 12px; padding: 10px 12px; }
  .mini h3 { margin: 2px 0 4px; font-size: 15px; }
  table { border-collapse: collapse; width: 100%; font-size: 13px; margin: 8px 0; }
  th, td { border: 1px solid #e5e7eb; padding: 6px 8px; text-align: left; }
  th { background: #f3f4f6; }
  td.num, th.num { text-align: right; }
  .up { color: #16a34a; font-weight: 700; }
  .down { color: #dc2626; font-weight: 700; }
  .badge { display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 12px; font-weight: 700; color: #fff; }
  .bg-blue { background: #2563eb; } .bg-red { background: #dc2626; } .bg-green { background: #16a34a; } .bg-amber { background: #d97706; } .bg-gray { background: #6b7280; }
  .legend { font-size: 12px; color: #6b7280; margin-top: 6px; line-height: 1.6; }
  .note { font-size: 12.5px; color: #6b7280; line-height: 1.7; }
  .verdict { border-left: 5px solid #2563eb; background: #eff6ff; padding: 12px 14px; border-radius: 0 10px 10px 0; font-size: 14.5px; line-height: 1.8; }
  .warn { border-left: 5px solid #dc2626; background: #fef2f2; padding: 12px 14px; border-radius: 0 10px 10px 0; font-size: 14px; line-height: 1.8; }
  ul { margin: 6px 0; padding-left: 20px; line-height: 1.85; font-size: 14px; }
  .svgbox { width: 100%; overflow-x: auto; }
  svg text { font-family: "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif; }
  .src { font-size: 12.5px; line-height: 1.9; }
  .src a { color: #2563eb; }
  .rank { font-size: 20px; font-weight: 800; }
</style>
</head>
<body>
<div class="wrap">
<h1>🍜 外食4銘柄 比較分析<br>― 物語コーポレーション／山岡家／すかいらーくHD／ゼンショーHD</h1>
<div class="sub">2026年12月6日作成 ／ 株価は2026年12月4日終値 ／ 財務数字は各社の決算短信（一次資料）で検証済み。ゾーンは「ライン＋反発確認」のファンドルールに基づく設計案です。</div>

<div class="card">
<h2>📌 結論サマリー</h2>
<div class="verdict">
<b>4社とも好決算で「業績が理由の下げ」はない。セクター全体が強いからこそ、割安な順に差がつく。</b><br>
押し目候補としての順位は <b>①物語コーポレーション ②山岡家（ただし12/11決算を通過してから） ③すかいらーく ④ゼンショー（良い会社だが単元が高すぎてファンドでは買えない）</b>。<br>
物語は4社で最もPERが低く（25.1倍）、Q1が計画を上回りながら通期予想を据え置いた＝上方修正の候補。高値から-11%で75日線に到達したところが最初のゾーンになる。
</div>
<table>
<tr><th>銘柄</th><th class="num">株価</th><th class="num">高値から</th><th class="num">予想PER</th><th class="num">PBR</th><th class="num">ROE</th><th class="num">配当利回り</th><th class="num">100株の代金</th><th>ファンド資産比</th></tr>
<tr><td><b>物語（3097）</b></td><td class="num">5,730</td><td class="num">-11.0%</td><td class="num"><b>25.1倍</b></td><td class="num">4.67倍</td><td class="num">20.0%</td><td class="num">0.80%</td><td class="num">57.3万円</td><td><span class="badge bg-amber">約30%（上限超過）</span></td></tr>
<tr><td><b>山岡家（3399）</b></td><td class="num">5,350</td><td class="num">-13.7%</td><td class="num">28.8倍</td><td class="num">10.33倍</td><td class="num"><b>43.9%</b></td><td class="num">0.56%</td><td class="num">53.5万円</td><td><span class="badge bg-amber">約28%（上限超過）</span></td></tr>
<tr><td><b>すかいらーく（3197）</b></td><td class="num">3,659</td><td class="num">-6.0%</td><td class="num">40.6倍</td><td class="num">4.44倍</td><td class="num">9.3%</td><td class="num">0.74%</td><td class="num">36.6万円</td><td><span class="badge bg-green">約19%（適合）</span></td></tr>
<tr><td><b>ゼンショー（7550）</b></td><td class="num">13,245</td><td class="num">-6.1%</td><td class="num">約38倍</td><td class="num">6.08倍</td><td class="num">15.8%</td><td class="num">0.60%</td><td class="num">132.5万円</td><td><span class="badge bg-red">約70%（買えない）</span></td></tr>
</table>
<p class="legend">株価・移動平均はYahoo Finance日次。PER/PBR/ROEは各社短信の会社予想EPS・直近BPSに基づく集計値（株テク/TDnet XBRL）。ファンド資産比は総資産約188万円に対する100株（1単元）の代金の割合で、ファンドの目安「1銘柄25%まで」と照らした実務上の制約。</p>
</div>

<div class="card">
<h2>📈 ① チャート比較（1年）：下げ幅と位置</h2>
<div class="grid2">
  <div class="mini"><h3>物語コーポレーション（3097）¥5,730</h3>__C3097__
  <p class="note">11/16高値¥6,440から-11.0%。75日線（¥5,774）にほぼ到達し、最初の押し目ゾーン。25日線は¥6,060。</p></div>
  <div class="mini"><h3>丸千代山岡家（3399）¥5,350</h3>__C3399__
  <p class="note">11/13高値¥6,200から-13.7%と4社で最大の調整。ただし1年では+92%。75日線は¥4,616とまだ遠い。</p></div>
  <div class="mini"><h3>すかいらーくHD（3197）¥3,659</h3>__C3197__
  <p class="note">11/26高値¥3,892から-6.0%。25日線（¥3,698）のすぐ下、75日線¥3,453が下支え。値動きは4社で最も穏やか。</p></div>
  <div class="mini"><h3>ゼンショーHD（7550）¥13,245</h3>__C7550__
  <p class="note">11/26高値¥14,100から-6.1%だが、全移動平均の上でトレンドは最強。押し目らしい押し目はまだ来ていない。</p></div>
</div>
</div>

<div class="card">
<h2>🧮 ② 業績比較：全社増収増益、ただし中身の質に差</h2>
<table>
<tr><th>銘柄</th><th>直近の実績</th><th>通期予想（会社）</th><th class="num">営業利益率（予想）</th><th>進捗・修正</th></tr>
<tr><td><b>物語</b>（6月期）</td><td>FY26 売上1,517億（+22.4%）／営業益121億（+31.4%）。Q1 FY27は売上+16.7%・営業益+32.9%、既存店105.1%</td><td>売上1,731億（+14.1%）／営業益139億（+14.1%）／EPS 228.02円／配当46円</td><td class="num">8.0%</td><td>Q1は上期計画比55.3%と<b>計画超過も予想据え置き</b>。2月の半期決算で上方修正候補</td></tr>
<tr><td><b>山岡家</b>（1月期）</td><td>FY26 売上430億（+24.3%）／営業益46.8億（+26.2%）。既存店は46か月連続で前年超え（FY26末時点）</td><td>売上484億（+12.5%）／営業益51.8億（+10.8%）／EPS 184.30円／配当30円</td><td class="num">10.7%</td><td>中間期の営業益は期初計画を<b>約25%上回った</b>が通期据え置き。<b>12/11にQ3決算</b>（最大の直近材料）</td></tr>
<tr><td><b>すかいらーく</b>（12月期）</td><td>Q3累計 売上収益3,703億（+9.0%）／営業益264億（+10.5%）、進捗率 約75%</td><td>売上収益5,000億（+9.2%）／営業益350億（+16.8%）／EPS 90.14円／配当27円</td><td class="num">7.0%</td><td>予想据え置き。Q4（年末商戦）で計画線に乗るかどうか</td></tr>
<tr><td><b>ゼンショー</b>（3月期）</td><td>上期 売上6,890億（+17.1%）／営業益565億（+39.7%）／純利益+48.2%</td><td>売上1兆4,050億（+15.8%）／営業益1,055億（+29.5%）／EPS 344.98円／配当80円</td><td class="num">7.5%</td><td><b>11/12に上方修正済み</b>（経常益946億→980億、6期連続の最高益予想を上乗せ）</td></tr>
</table>
<ul>
<li><b>成長の質</b>：物語と山岡家は「出店＋既存店増」の二段エンジンで売上+12〜14%成長。ゼンショーはM&Aと海外（すき家・はま寿司＋買収チェーン）を含む規模の成長。すかいらーくは既存店の値上げ・効率化が中心で、成長率は1桁台</li>
<li><b>共通の追い風</b>：値上げの浸透、インバウンド、共働き・時短需要（外食の構造需要）。<b>共通の逆風</b>：米・肉などの食材費、人件費（最低賃金）、光熱費。4社とも現時点では値上げでコスト増を吸収できている</li>
<li><b>財務</b>：山岡家は自己資本比率55.4%・ネットキャッシュでROE 43.9%と突出。物語は自己資本比率 約52〜54%・ROE 20%。すかいらーくは自己資本比率34.3%で、のれん1,711億円を抱えるLBO由来のBSが重い。ゼンショーはM&Aレバレッジ型で拡大してきた会社</li>
</ul>
</div>

<div class="card">
<h2>🔍 ③ 銘柄別の論点</h2>
<h3><span class="rank">1位</span> 物語コーポレーション（3097）― 焼肉きんぐ・丸源ラーメン <span class="badge bg-green">押し目本命</span></h3>
<ul>
<li>主力2業態（焼肉きんぐ、丸源ラーメン）に、ゆず庵・新業態（焼きたてのかるび等）が重なる多業態の出店マシン。Q1は ゆず庵カテゴリ +19.5% が牽引</li>
<li>19期連続増配見込み（配当46円）。PER 25.1倍は「売上+14%・営業益+14%成長」に対して4社で最も素直な価格</li>
<li>弱点：中国の天ぷら業態など海外事業がQ1計画未達。米・肉の原価に敏感な業態構成</li>
</ul>
<h3><span class="rank">2位</span> 丸千代山岡家（3399）― ラーメン山岡家 <span class="badge bg-amber">決算通過待ち</span></h3>
<ul>
<li>24時間営業・幹線道路沿い・全直営という一点突破モデル。既存店の連続増収記録と出店余地（195店→300店体制が目標）が成長の根拠。中計「Vision2029」はFY29/1売上586億計画</li>
<li>ROE 43.9%は驚異的だが、PBR 10.3倍・予想PER 28.8倍はその分を織り込み済み。1年で+92%上がった直後でもある</li>
<li><b>12月11日のQ3決算が二項材料</b>。中間期に計画を25%上回りながら通期据え置きなので、上方修正が出れば強い、出なければ「据え置き＝失望」にもなりうる。イベント前に買うのはファンドの流儀（確認してから）に反する</li>
</ul>
<h3><span class="rank">3位</span> すかいらーくHD（3197）― ガスト・バーミヤン <span class="badge bg-gray">優待込みで守備的</span></h3>
<ul>
<li>国内最大級のファミレス網と株主優待（優待カード）の下支えで値動きは穏やか。単元36.6万円はファンドの25%目安に唯一きれいに収まる</li>
<li>ただし予想PER 40.6倍は「営業益+16.8%・ROE 9.3%」に対して割高感が否めない。成長株の値段で成熟株を買う形になりやすい</li>
<li>買うなら75日線 ¥3,453 のゾーンで、優待＋配当込みの守備枠として</li>
</ul>
<h3><span class="rank">4位</span> ゼンショーHD（7550）― すき家・はま寿司 <span class="badge bg-red">対象外（単元）</span></h3>
<ul>
<li>業績は4社で最も強い（上方修正済み、営業益+29.5%予想）。世界規模の「フードアレグザンダー」戦略でM&A成長も継続</li>
<li>問題は価格ではなく<b>単元13.2万円×100株＝132万円</b>。ファンド総資産の約7割を1銘柄に入れることになり、25%ルールと真っ向から衝突する。分割や資産拡大までは「見るだけ」の銘柄</li>
</ul>
</div>

<div class="card">
<h2>🎯 ④ ゾーン設計（ファンドルール準拠）</h2>
<table>
<tr><th>銘柄</th><th>買いゾーン</th><th>反発確認</th><th>無効化</th><th>次の材料</th></tr>
<tr><td><b>物語</b></td><td><b>¥5,500〜5,780</b>（75日線付近＝現在地）／ 深押し ¥5,180（200日線）</td><td>終値で25日線 ¥6,060 回復</td><td>終値で ¥5,180 割れ定着</td><td>月次（月初）／ 2月の半期決算（上方修正候補）</td></tr>
<tr><td><b>山岡家</b></td><td><b>¥4,400〜4,620</b>（75日線 ¥4,616）</td><td>終値で25日線 ¥5,524 回復</td><td>終値で ¥4,400 割れ定着</td><td><b>12/11 Q3決算</b>（先にここを通過）</td></tr>
<tr><td><b>すかいらーく</b></td><td>¥3,350〜3,460（75日線 ¥3,453）</td><td>終値で25日線 ¥3,698 回復</td><td>終値で ¥3,240（200日線）割れ</td><td>2月の本決算</td></tr>
<tr><td><b>ゼンショー</b></td><td>（参考）¥11,800〜12,100（75日線）</td><td>―</td><td>―</td><td>2月のQ3決算。単元問題が解けるまで対象外</td></tr>
</table>
<div class="warn"><b>セクターとしての注意</b>：4社とも「値上げが通る」前提で高PERが正当化されている。客数が明確に落ち始めたら（月次の客数マイナスが常態化）、セクター全体のマルチプルが縮む。その場合は個別のゾーンより先に、セクターごと見送る判断が必要。</div>
</div>

<div class="card">
<h2>🔗 出典（一次資料中心）</h2>
<p class="src">
・物語コーポレーション：<a href="https://minkabu.jp/news/media_content/2559040.pdf">2026年6月期 決算短信</a>（2026-08-10）／ <a href="https://equity.jiji.com/storage/tdnet/140120261113577839.pdf">2027年6月期 第1四半期決算短信</a>（2026-11-13）<br>
・丸千代山岡家：<a href="https://www2.jpx.co.jp/disc/33990/081220260316582511_tse-anedjpsm-33990-20260316333990-ixbrl.htm">2026年1月期 決算短信</a>（2026-03-16、FY27予想・配当30円を含む）／ <a href="https://maruchiyo.yamaokaya.com/yamcorp/wp-content/uploads/2026/03/elease_20260316.pdf">2026年1月期 決算説明資料</a>（中計 Vision2029・前提条件）<br>
・すかいらーくHD：<a href="https://www2.jpx.co.jp/disc/31970/140120261112574996.pdf">2026年12月期 第3四半期決算短信〔IFRS〕</a>（2026-11-12）<br>
・ゼンショーHD：<a href="https://www.zensho.co.jp/jp/ir/resource/pdf/JP20261112zensho_sum.pdf">2027年3月期 第2四半期決算短信</a>（2026-11-12、上方修正後の通期予想）／ <a href="https://s.kabutan.jp/news/k202611120190/">上方修正の速報</a>（株探）<br>
・株価チャート・移動平均：Yahoo Finance 日次データ（2026-12-04終値まで）から自作。PER・PBR・ROEは株テク（TDnet XBRL集計）の値を短信の予想EPSと突合して使用
</p>
<p class="note">本ページは情報整理を目的としたもので、売買の推奨ではありません。</p>
</div>

</div>
</body>
</html>'''

html = html.replace('__C3097__', charts['3097.T']).replace('__C3399__', charts['3399.T']) \
           .replace('__C3197__', charts['3197.T']).replace('__C7550__', charts['7550.T'])
open('/home/hatch/workspace/html-repo/restaurant-sector-analysis.html', 'w').write(html)
print('written', len(html))
