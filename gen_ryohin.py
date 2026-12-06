#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""良品計画 (7453) 詳細分析ページ生成。全数字は決算短信・月次PDF等の一次資料で検証。"""
import json
from datetime import datetime

rows = json.load(open('/tmp/ryohin_prices.json'))
# 直近1年
rows1y = rows[-245:]
closes = [r['c'] for r in rows]

def ma_series(n):
    out = []
    for i in range(len(rows)):
        if i + 1 >= n:
            out.append(sum(closes[i-n+1:i+1]) / n)
        else:
            out.append(None)
    return out

ma25 = ma_series(25)[-245:]
ma75 = ma_series(75)[-245:]
ma200 = ma_series(200)[-245:]

W, H = 860, 340
PADL, PADR, PADT, PADB = 52, 14, 16, 44
CW, CH = W - PADL - PADR, H - PADT - PADB
allv = [r['c'] for r in rows1y] + [r['h'] for r in rows1y] + [r['l'] for r in rows1y]
vmin, vmax = 3600, 5400

def X(i): return PADL + CW * i / (len(rows1y) - 1)
def Y(v): return PADT + CH * (vmax - v) / (vmax - vmin)

def path(vals):
    pts = []
    for i, v in enumerate(vals):
        if v is not None:
            pts.append(f"{'M' if not pts else 'L'}{X(i):.1f},{Y(v):.1f}")
    return ' '.join(pts)

price_path = path([r['c'] for r in rows1y])
ma25_path = path(ma25)
ma75_path = path(ma75)
ma200_path = path(ma200)

# 出来高バー
vmax_vol = max(r['v'] for r in rows1y)
vol_bars = []
for i, r in enumerate(rows1y):
    h = 34 * r['v'] / vmax_vol
    color = '#fca5a5' if r['d'] in ('2026-12-03', '2026-11-06') else '#dbeafe'
    vol_bars.append(f'<rect x="{X(i)-1.4:.1f}" y="{H-40-h:.1f}" width="2.8" height="{h:.1f}" fill="{color}"/>')
vol_svg = ''.join(vol_bars)

# イベント注釈
events = [
    ('2026-10-14', '10/14 本決算<br>営業益1,034億（過去最高）', -70),
    ('2026-11-05', '11/5 高値 ¥5,168', -6),
    ('2026-11-06', '11/6 ネットストア停止', -118),
    ('2026-12-03', '12/3 月次失望で急落', -110),
]
ev_svg = []
idx = {r['d']: i for i, r in enumerate(rows1y)}
for d, label, dx in events:
    if d not in idx: continue
    i = idx[d]; r = rows1y[i]
    x, y = X(i), Y(r['h'])
    ev_svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#dc2626"/>')
    ev_svg.append(f'<foreignObject x="{x+dx:.0f}" y="{max(2,y-52):.0f}" width="150" height="48"><div xmlns="http://www.w3.org/1999/xhtml" style="font-size:10.5px;line-height:1.35;color:#991b1b;background:#fef2f2;border:1px solid #fecaca;border-radius:6px;padding:3px 6px;">{label}</div></foreignObject>')
ev_svg = ''.join(ev_svg)

# ゾーン帯 4450-4550
zone = f'<rect x="{PADL}" y="{Y(4550):.1f}" width="{CW}" height="{(Y(4450)-Y(4550)):.1f}" fill="#16a34a" opacity="0.13"/>'
zone_label = f'<text x="{PADL+6}" y="{Y(4550)-5:.1f}" font-size="11" fill="#15803d" font-weight="700">買いゾーン候補 ¥4,450〜4,550（75日線）</text>'

grid = []
for v in (4000, 4500, 5000):
    grid.append(f'<line x1="{PADL}" y1="{Y(v):.1f}" x2="{W-PADR}" y2="{Y(v):.1f}" stroke="#eef0f3"/>')
    grid.append(f'<text x="6" y="{Y(v)+4:.1f}" font-size="11" fill="#6b7280">{v:,}</text>')
grid = ''.join(grid)
# x軸ラベル（月初）
xlabels = []
seen = set()
for i, r in enumerate(rows1y):
    m = r['d'][:7]
    if m not in seen:
        seen.add(m)
        xlabels.append(f'<text x="{X(i):.1f}" y="{H-22}" font-size="10.5" fill="#6b7280">{r["d"][2:7]}</text>')
xlabels = ''.join(xlabels)

chart1 = f'''<svg viewBox="0 0 {W} {H}" width="860" role="img" aria-label="良品計画 1年チャート">
{grid}{zone}{zone_label}
<path d="{ma200_path}" fill="none" stroke="#a78bfa" stroke-width="1.4"/>
<path d="{ma75_path}" fill="none" stroke="#f59e0b" stroke-width="1.4"/>
<path d="{ma25_path}" fill="none" stroke="#38bdf8" stroke-width="1.4"/>
<path d="{price_path}" fill="none" stroke="#1f2430" stroke-width="1.8"/>
{vol_svg}{ev_svg}
<line x1="{PADL}" y1="{H-40}" x2="{W-PADR}" y2="{H-40}" stroke="#d1d5db"/>
{xlabels}
</svg>
<div class="legend">黒＝終値 ／ <span style="color:#38bdf8">■</span> 25日線 ¥4,884 ／ <span style="color:#f59e0b">■</span> 75日線 ¥4,507 ／ <span style="color:#a78bfa">■</span> 200日線 ¥4,012。下段は出来高（赤＝急落日）。株価データ：Yahoo Finance 日次（2026-12-04まで）。</div>'''

# ---- PL推移バー (億円) ----
pl = [  # (期, 営業収益, 営業利益, 利益率%)
    ('FY24/8', 6617, 561, 8.5), ('FY25/8', 7846, 738, 9.4),
    ('FY26/8', 9236, 1034, 11.2), ('FY27/8 予', 10140, 1140, 11.2)]
bars = []
BW = 860; base = 250; scale = 200 / 10140  # 売上バー最大200px
for i, (label, rev, op, mg) in enumerate(pl):
    cx = 130 + i * 200
    rh, oh = rev * scale * 10, op * scale * 10  # rev in 億円: 10140億→200px
    rh = rev / 10140 * 200; oh = op / 10140 * 200
    fc = '#93c5fd' if '予' not in label else '#c7d2fe'
    bars.append(f'<rect x="{cx-52}" y="{base-rh:.0f}" width="46" height="{rh:.0f}" rx="4" fill="{fc}"/>')
    bars.append(f'<rect x="{cx+6}" y="{base-oh:.0f}" width="46" height="{oh:.0f}" rx="4" fill="#2563eb"/>')
    bars.append(f'<text x="{cx-52}" y="{base-rh-6:.0f}" font-size="12" font-weight="700" fill="#1f2430">{rev:,}億</text>')
    bars.append(f'<text x="{cx+2}" y="{base-oh-6:.0f}" font-size="12" font-weight="700" fill="#2563eb">{op:,}億</text>')
    bars.append(f'<text x="{cx-46}" y="{base+20}" font-size="12.5" fill="#374151">{label}</text>')
    bars.append(f'<text x="{cx-46}" y="{base+38}" font-size="11" fill="#6b7280">営業利益率 {mg}%</text>')
pl_chart = f'''<svg viewBox="0 0 {BW} 300" width="860" role="img" aria-label="業績推移">
<line x1="40" y1="{base}" x2="830" y2="{base}" stroke="#d1d5db"/>
{''.join(bars)}
</svg>
<div class="legend"><span style="color:#93c5fd">■</span> 営業収益 ／ <span style="color:#2563eb">■</span> 営業利益。FY24/8は決算短信の前期値（TDnet XBRL集計）、FY25/8・FY26/8は2026年8月期決算短信の実績、FY27/8は同短信の会社予想。</div>'''

# ---- セグメント利益率バー ----
segs = [  # (名前, 収益, 利益, 利益率, 前期比収益)
    ('国内', 5109, 634, 12.4, '+8.7%'), ('東アジア', 2938, 617, 21.0, '+32.2%'),
    ('東南アジア・オセアニア', 665, 92, 13.8, '+32.8%'), ('欧米', 523, 81, 15.5, '+24.1%')]
sb = []
for i, (name, rev, op, mg, yoy) in enumerate(segs):
    y = 18 + i * 44
    w = mg / 22 * 380
    sb.append(f'<text x="8" y="{y+16}" font-size="12.5" fill="#374151">{name}</text>')
    sb.append(f'<rect x="185" y="{y}" width="{w:.0f}" height="22" rx="5" fill="#2563eb"/>')
    sb.append(f'<text x="{192+w:.0f}" y="{y+16}" font-size="12.5" font-weight="700" fill="#1f2430">{mg}%（収益 {rev:,}億 ／ 利益 {op}億 ／ 前期比 {yoy}）</text>')
seg_chart = f'''<svg viewBox="0 0 860 200" width="860" role="img" aria-label="セグメント利益率">
{''.join(sb)}
</svg>
<div class="legend">FY2026/8期 セグメント別 営業利益率。セグメント利益の合計は1,422億円で、連結営業利益1,034億円との差は本社費用等の調整額。海外3事業の利益合計789億円＝全体の55.5%を海外が稼ぐ構造。</div>'''

# ---- 月次バー ----
mon = [('9月', 11.6), ('10月', 8.9), ('11月', 9.8)]
mb = []
for i, (label, v) in enumerate(mon):
    cx = 190 + i * 220
    h = v / 12 * 130
    mb.append(f'<rect x="{cx-45}" y="{180-h:.0f}" width="90" height="{h:.0f}" rx="5" fill="#38bdf8"/>')
    mb.append(f'<text x="{cx-22}" y="{172-h:.0f}" font-size="14" font-weight="700" fill="#0369a1">+{v}%</text>')
    mb.append(f'<text x="{cx-14}" y="200" font-size="13" fill="#374151">{label}</text>')
mon_chart = f'''<svg viewBox="0 0 860 215" width="860" role="img" aria-label="月次売上">
<line x1="60" y1="180" x2="820" y2="180" stroke="#d1d5db"/>
{''.join(mb)}
</svg>
<div class="legend">国内 直営既存店＋オンラインストア売上高 前年同月比（会社 月次概況PDF）。ただし見かけほど素直ではない：10月は前年のストア停止の反動＋無印良品週間の日数増で約+6pt、11月は受注計上の前倒し等で約+13ptの押し上げを含むと会社・報道が説明。実力ベースでは11月の既存店（店舗のみ）はほぼ横ばい圏。</div>'''

html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>良品計画（7453）銘柄分析｜過去最高決算と情報流出、押し目の条件（2026-12-06）</title>
<style>
  body {{ font-family: "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif; margin: 0; background: #f6f7fb; color: #1f2430; }}
  .wrap {{ max-width: 920px; margin: 0 auto; padding: 20px 16px 48px; }}
  h1 {{ font-size: 24px; margin: 8px 0 4px; line-height: 1.4; }}
  .sub {{ color: #6b7280; font-size: 13px; margin-bottom: 18px; line-height: 1.6; }}
  .card {{ background: #fff; border-radius: 16px; padding: 18px; margin: 16px 0; box-shadow: 0 2px 10px rgba(0,0,0,.06); }}
  .card h2 {{ font-size: 19px; margin: 0 0 10px; }}
  .card h3 {{ font-size: 15px; margin: 16px 0 6px; }}
  .flow {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: stretch; margin: 10px 0; }}
  .flow .box {{ flex: 1 1 170px; border-radius: 12px; padding: 10px 12px; font-size: 13px; line-height: 1.65; }}
  .flow .arrow {{ align-self: center; font-size: 18px; color: #9ca3af; }}
  .b-red {{ background: #fef2f2; border: 1px solid #fecaca; }}
  .b-blue {{ background: #eff6ff; border: 1px solid #bfdbfe; }}
  .b-green {{ background: #f0fdf4; border: 1px solid #bbf7d0; }}
  .b-amber {{ background: #fffbeb; border: 1px solid #fde68a; }}
  .b-gray {{ background: #f9fafb; border: 1px solid #e5e7eb; }}
  table {{ border-collapse: collapse; width: 100%; font-size: 13.5px; margin: 8px 0; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 7px 9px; text-align: left; }}
  th {{ background: #f3f4f6; }}
  td.num, th.num {{ text-align: right; }}
  .up {{ color: #16a34a; font-weight: 700; }}
  .down {{ color: #dc2626; font-weight: 700; }}
  .badge {{ display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 12px; font-weight: 700; color: #fff; }}
  .bg-blue {{ background: #2563eb; }} .bg-red {{ background: #dc2626; }} .bg-green {{ background: #16a34a; }} .bg-amber {{ background: #d97706; }}
  .kpi {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 4px; }}
  .kpi div {{ background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 10px; padding: 8px 12px; font-size: 13px; }}
  .kpi b {{ font-size: 17px; }}
  .legend {{ font-size: 12px; color: #6b7280; margin-top: 6px; line-height: 1.6; }}
  .note {{ font-size: 12.5px; color: #6b7280; line-height: 1.7; }}
  .verdict {{ border-left: 5px solid #2563eb; background: #eff6ff; padding: 12px 14px; border-radius: 0 10px 10px 0; font-size: 14.5px; line-height: 1.8; }}
  .warn {{ border-left: 5px solid #dc2626; background: #fef2f2; padding: 12px 14px; border-radius: 0 10px 10px 0; font-size: 14px; line-height: 1.8; }}
  ul {{ margin: 6px 0; padding-left: 20px; line-height: 1.85; font-size: 14px; }}
  .svgbox {{ width: 100%; overflow-x: auto; }}
  svg text {{ font-family: "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif; }}
  .src {{ font-size: 12.5px; line-height: 1.9; }}
  .src a {{ color: #2563eb; }}
</style>
</head>
<body>
<div class="wrap">
<h1>🛍️ 良品計画（7453）銘柄分析<br>― 過去最高決算 × 情報流出アクシデント、「押し目」の条件を検証する</h1>
<div class="sub">2026年12月6日作成 ／ 株価は2026年12月4日終値 ¥4,699 ／ 財務数字は2026年8月期決算短信・月次概況PDF等の一次資料で検証済み。シナリオ株価は会社ガイダンスではなく、明示した前提に基づく試算です。</div>

<div class="card">
<h2>📌 結論サマリー</h2>
<div class="verdict">
<b>業績は過去最高、株価は「事故と期待の剥落」で下げた。ただし押し目と呼べるのは ¥4,500 前後からで、現値 ¥4,699 はまだ“半分だけ下がった”位置。</b><br>
FY2026/8期は営業収益9,236億円（+17.7%）、営業利益1,034億円（+40.1%）と過去最高を更新し、来期も営業利益は+10.2%増益予想。下値不安の正体は業績悪化ではなく、①最大約2,726万件の情報流出とネットストア停止（再開未定）、②来期純利益-4.5%予想（一時利益の反動）、③予想PER約34倍という高バリュエーションの3点。<br>
トレンドは上昇基調のまま（75日線・200日線の上）。<b>買いゾーンは75日線が通る ¥4,450〜4,550、反発確認は終値で25日線 ¥4,884 の回復、無効化は終値で ¥4,450 を割り込んで定着</b>。最大のカタリスト（材料）はネットストア再開の発表で、時期は未定。
</div>
<div class="kpi">
  <div>株価（12/4終値）<br><b>¥4,699</b>（高値から -9.1%）</div>
  <div>時価総額<br><b>約2.50兆円</b></div>
  <div>予想PER（FY27/8）<br><b>34.2倍</b></div>
  <div>PBR<br><b>6.08倍</b></div>
  <div>配当<br><b>38円</b>（利回り 0.81%）</div>
  <div>自己資本比率<br><b>61.1%</b>／ROE <b>20.6%</b></div>
</div>
<p class="legend">時価総額＝4,699円×約5.31億株（自己資本4,107億円÷BPS 773.33円で逆算）。予想PER＝4,699円÷FY27/8予想EPS 137.45円。配当はFY26/8実績38円（中間16円＋期末22円、当初予想32円から増額）、FY27/8予想も38円（配当性向27.6%）。</p>
</div>

<div class="card">
<h2>📈 ① 株価チャート（1年）：上昇トレンド内の調整</h2>
<div class="svgbox">{chart1}</div>
<ul>
<li>11/5に年初来高値 <b>¥5,168</b>（終値¥5,106）。そこから情報流出・ストア停止を挟んで往来し、12/3の月次失望で出来高を伴って下落、12/4終値 <b>¥4,699</b></li>
<li>25日線（¥4,884）は下回ったが、<b>75日線（¥4,507）・200日線（¥4,012）の上</b>。JX金属や古河電工のような「トレンド崩壊型」の下げとは別物</li>
<li>年初来ではまだ <b>+69%</b>、6か月でも +27.8%。「大きく上がった後の -9%調整」という位置づけが正確</li>
</ul>
</div>

<div class="card">
<h2>🧩 ② なぜ下げたか：3つの要因の因果関係</h2>
<div class="flow">
  <div class="box b-red"><b>10/30〜 情報流出</b><br>MUJIアプリへの不正アクセスを公表。11/9には流出可能性のある顧客情報が最大<b>約2,726万件</b>（メアド・生年月日等）に拡大</div>
  <div class="arrow">→</div>
  <div class="box b-red"><b>11/6〜 ネットストア停止</b><br>不正ログイン確認で再開を延期。<b>再開時期は未定</b>。FY26上期の障害に続き1年で2度目のシステムトラブルとなり、信頼が揺らいだ</div>
  <div class="arrow">→</div>
  <div class="box b-amber"><b>下地：高い期待値</b><br>来期純利益は<b>-4.5%予想</b>（一時利益の反動減）。高値圏の予想PERは約37倍で、悪材料に反応しやすい地合いだった</div>
  <div class="arrow">→</div>
  <div class="box b-blue"><b>12/2 月次が止め</b><br>11月既存店+EC +13.0%も、特殊要因約13ptを除くと既存店はほぼ横ばい・客数-3.0%（報道ベース）と読まれ、12/3に<b>-3.6%</b>の大幅安</div>
</div>
<p class="note">ポイント：3つとも「事業の稼ぐ力」そのものの悪化ではない。ただしネットストア停止は長引くほどEC売上（国内の成長ドライバー）に実害が出るため、再開時期がこの銘柄の最重要変数になっている。</p>
</div>

<div class="card">
<h2>📊 ③ 決算書チェック（1）：PLの推移 ― 利益率が一段上がった</h2>
<div class="svgbox">{pl_chart}</div>
<table>
<tr><th>期</th><th class="num">営業収益</th><th class="num">営業利益</th><th class="num">純利益</th><th class="num">EPS</th><th>メモ</th></tr>
<tr><td>FY2025/8</td><td class="num">7,846億円（+18.6%）</td><td class="num">738億円（+31.5%）</td><td class="num">508億円</td><td class="num">95.92円</td><td>回復が本格化</td></tr>
<tr><td>FY2026/8</td><td class="num"><b>9,236億円（+17.7%）</b></td><td class="num"><b>1,034億円（+40.1%）</b></td><td class="num"><b>764億円（+50.3%）</b></td><td class="num"><b>143.98円</b></td><td>いずれも過去最高。営業利益率 9.4%→<b>11.2%</b></td></tr>
<tr><td>FY2027/8 予想</td><td class="num">1兆140億円（+9.8%）</td><td class="num">1,140億円（+10.2%）</td><td class="num">730億円（<span class="down">-4.5%</span>）</td><td class="num">137.45円</td><td>純利益の減益は為替差益・有価証券売却益24億円・税効果等の<b>一時要因の反動</b>。本業は増益計画</td></tr>
</table>
<p class="note">利益率改善のドライバーは、生産内製化による原価低減と値下げ抑制（短信の会社説明）。FY27/8予想の営業利益率は11.2%と横ばい前提で、会社計画は保守的寄り（FY26は期中上方修正後の980億円を実績1,034億円が上回った）。</p>
</div>

<div class="card">
<h2>🌏 ④ 決算書チェック（2）：セグメント ― 利益の過半は海外、東アジアの利益率21%</h2>
<div class="svgbox">{seg_chart}</div>
<ul>
<li><b>東アジア</b>：収益+32.2%、利益+44.2%。中国大陸の既存店売上はFY27/8の9〜11月も前年比+25%前後で推移（月次概況）。成長と収益性の両方を担う</li>
<li><b>国内</b>：収益の55%を占めるが成長は+8.7%。利益率は12.4%まで改善。弱点はECで、FY26は上期のシステム障害で前年割れ、足元もストア停止中</li>
<li>会社は2029/8期に海外収益を過半にする方針。為替（円安は追い風）と中国景気が最大の感応度</li>
</ul>
</div>

<div class="card">
<h2>🏦 ⑤ 決算書チェック（3）：財務とキャッシュフロー ― 健全だが在庫が増えている</h2>
<div class="kpi">
  <div>現金及び預金<br><b>1,687億円</b></div>
  <div>営業CF<br><b>+994億円</b></div>
  <div>投資CF<br><b>-301億円</b></div>
  <div>自己資本比率<br><b>61.1%</b>（FY24: 57.5%→FY25: 59.0%→FY26: 61.1%）</div>
  <div>商品（在庫）<br><b>2,053億円</b>（前期比 +21%）</div>
</div>
<ul>
<li>営業CF 994億円に対し投資CFは301億円。出店（FY26は国内50店・海外71店の新店）とシステム投資を内部で賄い、財務CFは配当166億円等で-438億円。財務は文句なし</li>
<li><span class="badge bg-amber">注意</span> <b>在庫が収益の伸び（+17.7%）を上回る+21%増</b>。CF計算書でも棚卸資産の増加が268億円の流出要因。秋冬物の積み増し＋出店増が主因とみられるが、12〜2月の売れ行き次第で値下げ＝粗利圧迫に転じうる。Q1決算（1月）で在庫と粗利率を要確認</li>
<li>配当はFY26に32円予想→38円へ増額。FY27も38円予想（性向27.6%）。株主優待はアプリ障害を受け、8月末基準分は紙のシェアホルダーカードに変更（12/11発送予定）</li>
</ul>
</div>

<div class="card">
<h2>🛒 ⑥ 月次売上（FY2027/8 第1四半期）：数字は強いが“特殊要因”を割り引く</h2>
<div class="svgbox">{mon_chart}</div>
<table>
<tr><th>11月の内訳（既存店+EC、前年比）</th><th class="num">売上</th><th>読み方</th></tr>
<tr><td>衣服・雑貨</td><td class="num">101.4%</td><td>暖冬で苦戦。10月は96.8%と前年割れだった</td></tr>
<tr><td>生活雑貨</td><td class="num">116.7%</td><td>絶好調が継続（10月 118.6%）。現在の牽引役</td></tr>
<tr><td>食品</td><td class="num">105.9%</td><td>安定成長</td></tr>
<tr><td>客数／客単価（11月）</td><td class="num">104.2%／105.4%</td><td>公式月次ベース。値上げ・高単価品構成が単価を押し上げ</td></tr>
</table>
<p class="note">海外：東アジア既存店は中国大陸が9月+26.6%、10月+26.6%、11月+24.6%と高成長が続く（月次概況PDF）。国内の特殊要因を除いた実力は「既存店は横ばい〜微増、生活雑貨と海外が牽引」という姿で、Q1決算（2027年1月）で粗利率が維持できているかが焦点。</p>
</div>

<div class="card">
<h2>💰 ⑦ バリュエーションとシナリオ（試算）</h2>
<p style="font-size:14px;line-height:1.8">現値¥4,699は FY27/8予想EPS 137.45円の <b>34.2倍</b>。小売業としては高く、グロース株としての評価。来期（FY28/8）のEPSと妥当PERの掛け算で見ると、現値は「順調な成長が続く」前提をほぼ織り込んだ水準にある。</p>
<div class="flow">
  <div class="box b-red"><b>弱気 ¥3,100前後</b><br>ネットストア停止が長期化しEC・信頼が毀損、中国も鈍化。FY28 EPS 125円 × PER 25倍 ＝ 3,125円</div>
  <div class="box b-blue"><b>標準 ¥4,650前後 ≒ 現値</b><br>ストア再開が年内に進み、営業利益+13%成長が継続。FY28 EPS 155円 × PER 30倍 ＝ 4,650円</div>
  <div class="box b-green"><b>強気 ¥5,950前後</b><br>海外の高成長と利益率改善が上振れ、マルチプルも回復。FY28 EPS 170円 × PER 35倍 ＝ 5,950円</div>
</div>
<p class="note">主観ウェイト 25%／50%／25% の加重平均は約 <b>¥4,520</b> で、現値とほぼ同じ。つまり「今の価格はフェア、割安なのは ¥4,450〜4,550 のゾーン（予想PER 約32倍）から」という整理になる。高値 ¥5,168 は PER 37.6倍で、そこは明らかに期待先行だった。</p>
<h3>PER感応度表（株価 = FY28/8 EPS × PER）</h3>
<table>
<tr><th>FY28 EPS ＼ PER</th><th class="num">25倍</th><th class="num">30倍</th><th class="num">35倍</th></tr>
<tr><td>125円（弱気）</td><td class="num">3,125</td><td class="num">3,750</td><td class="num">4,375</td></tr>
<tr><td>155円（標準）</td><td class="num">3,875</td><td class="num"><b>4,650</b></td><td class="num">5,425</td></tr>
<tr><td>170円（強気）</td><td class="num">4,250</td><td class="num">5,100</td><td class="num">5,950</td></tr>
</table>
</div>

<div class="card">
<h2>🎯 ⑧ ウォッチ設計（小林ファンド登録済み）</h2>
<table>
<tr><th>項目</th><th>内容</th></tr>
<tr><td>買いゾーン</td><td><b>¥4,450〜4,550</b>（75日線 ¥4,507 の上下）。12/3安値 ¥4,578 の下抜けが条件</td></tr>
<tr><td>反発確認</td><td>ゾーン到達後、終値で <b>25日線 ¥4,884</b> を回復したら本エントリー検討（ファンドの「ライン＋反発確認」ルール）</td></tr>
<tr><td>無効化</td><td>終値で <b>¥4,450 を割り込んで定着</b> → 押し目仮説を破棄し再検討（次の節目は200日線 ¥4,012、9月安値 ¥3,861）</td></tr>
<tr><td>サイズ感</td><td>ボラティリティは中程度（ベータ0.38）。ただしPER34倍のグロース株なので、損切り幅は価格ルール（-15% or 75日線割れ2回）に従い、損失予算3%から逆算</td></tr>
<tr><td>最重要カタリスト</td><td><b>ネットストア再開の発表</b>（時期未定）。再開が決まれば悪材料の半分は消える</td></tr>
<tr><td>イベント</td><td>12月月次（2027年1月初旬）／ FY27 Q1決算（2027年1月中旬頃、在庫と粗利率を確認）／ 優待・配当の権利は2月末基準</td></tr>
</table>
<div class="warn"><b>買わない条件も明記しておく</b>：ネットストア停止がQ1決算を過ぎても再開見通しが立たない場合、これは「一時的な事故」ではなく「EC基盤の構造問題」に格上げして扱う。その場合はゾーンに来ても買わない。</div>
</div>

<div class="card">
<h2>🔗 出典（一次資料中心）</h2>
<p class="src">
・<a href="https://s.minkabu.jp/news/media_content/2586082.pdf">2026年8月期 決算短信〔日本基準〕（連結）</a>（2026-10-14、TDnet開示PDF）― PL・セグメント・BS・CF・配当・FY27予想の全数字<br>
・<a href="https://files.microcms-assets.io/assets/1abbce69114443b0af3672230990db72/50e4cc956be147b9868809856fe7ceb7/2026010_MonthlySales_JP.pdf">月次概況（2027年8月期 9〜11月）</a>（会社IR）― 国内LFL・部門別・東アジア既存店<br>
・<a href="https://imakara.traders.co.jp/articles/6571">良品計画の株価はなぜ下落した？情報流出の影響と最高益でも慎重に見たい3つのポイント</a>（トレーダーズ）― 流出・停止の経緯整理<br>
・<a href="https://minkabu.jp/news/4677845">良品計画---大幅反落、押し上げ影響除くと11月既存店の伸び限定的に</a>（フィスコ、2026-12-03）― 12/3急落の市場解釈<br>
・株価チャート：Yahoo Finance 日次データ（2026-12-04終値まで）から自作
</p>
<p class="note">本ページは情報整理を目的としたもので、売買の推奨ではありません。シナリオ株価は前提を明示した試算であり、会社ガイダンスではありません。</p>
</div>

</div>
</body>
</html>'''

open('/home/hatch/workspace/html-repo/ryohin-keikaku-7453-analysis.html', 'w').write(html)
print('written', len(html))
