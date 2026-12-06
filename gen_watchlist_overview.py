#!/usr/bin/env python3
# Build watchlist overview HTML from Yahoo Finance chart API (1y daily) + fund watchlist JSON.
import json, subprocess, sys, math, html
from datetime import datetime, timezone, timedelta

WL = json.load(open('/tmp/watchlist.json'))
JST = timezone(timedelta(hours=9))

def fetch(ticker):
    url = f'https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=1y&interval=1d'
    out = subprocess.run(['curl','-s','-A','Mozilla/5.0',url], capture_output=True, text=True, timeout=60).stdout
    d = json.loads(out)
    r = d['chart']['result'][0]
    ts = r['timestamp']; q = r['indicators']['quote'][0]
    rows = []
    for i,t in enumerate(ts):
        c = q['close'][i]
        if c is None: continue
        rows.append({'date': datetime.fromtimestamp(t, JST).strftime('%Y-%m-%d'),
                     'close': c, 'open': q['open'][i], 'high': q['high'][i], 'low': q['low'][i], 'vol': q['volume'][i]})
    return rows

def ma(vals, n, i):
    if i+1 < n: return None
    return sum(vals[i-n+1:i+1])/n

data = {}
for w in WL:
    t = w['ticker']
    try:
        rows = fetch(t)
    except Exception as e:
        print('FETCH FAIL', t, e); rows = []
    closes = [r['close'] for r in rows]
    last = rows[-1] if rows else None
    prev = rows[-2] if len(rows) > 1 else None
    def ret(n):
        if len(closes) > n and closes[-n-1]: return (closes[-1]/closes[-n-1]-1)*100
        return None
    ma25 = ma(closes,25,len(closes)-1); ma75 = ma(closes,75,len(closes)-1); ma200 = ma(closes,200,len(closes)-1)
    hi3 = max(closes[-66:]) if closes else None
    data[t] = {'rows': rows, 'closes': closes, 'last': last, 'prev': prev,
               'chg': ((last['close']/prev['close']-1)*100 if last and prev else None),
               'ret1m': ret(21), 'ret3m': ret(63),
               'ma25': ma25, 'ma75': ma75, 'ma200': ma200,
               'fromHigh3m': ((last['close']/hi3-1)*100 if last and hi3 else None)}
    print(t, 'rows', len(rows), 'last', last['date'] if last else None, round(last['close'],2) if last else None)

json.dump({t:{'closes':d['closes'],'dates':[r['date'] for r in d['rows']]} for t,d in data.items()}, open('/tmp/chartdata.json','w'))

def fmt(v, cur):
    if v is None: return '—'
    if cur == 'USD': return f"${v:,.2f}"
    return f"¥{v:,.0f}" if v >= 100 else f"¥{v:,.1f}"

def pct(v, digits=1):
    if v is None: return '—'
    sign = '+' if v >= 0 else ''
    return f"{sign}{v:.{digits}f}%"

def cls(v):
    if v is None: return ''
    return 'up' if v >= 0 else 'down'

def sparkline(closes, w=96, h=30):
    if len(closes) < 2: return '<span class="note">データなし</span>'
    c = closes[-66:]
    lo, hi = min(c), max(c)
    if hi == lo: hi = lo + 1
    pts = ' '.join(f"{i/(len(c)-1)*w:.1f},{h-2-((v-lo)/(hi-lo))*(h-4):.1f}" for i,v in enumerate(c))
    color = '#16a34a' if c[-1] >= c[0] else '#dc2626'
    return f'<svg width="{w}" height="{h}"><polyline points="{pts}" fill="none" stroke="{color}" stroke-width="1.6"/></svg>'

def bigchart(t, lines, w=860, h=250):
    d = data[t]; rows = d['rows'][-66:]; closes = [r['close'] for r in rows]
    if len(closes) < 5: return '<p class="note">チャートデータを取得できませんでした。</p>'
    allv = closes[:]
    for _, lv, _ in lines: allv.append(lv)
    lo, hi = min(allv), max(allv); pad = (hi-lo)*0.08 or 1; lo -= pad; hi += pad
    X = lambda i: 56 + i/(len(closes)-1)*(w-76)
    Y = lambda v: 12 + (hi-v)/(hi-lo)*(h-44)
    pts = ' '.join(f"{X(i):.1f},{Y(v):.1f}" for i,v in enumerate(closes))
    # MA25 / MA75 over full series, sliced
    full = d['closes']; n = len(full)
    def mapts(win):
        out = []
        for i in range(n):
            m = ma(full, win, i)
            if m is not None and i >= n-len(closes): out.append(f"{X(i-(n-len(closes))):.1f},{Y(m):.1f}")
        return ' '.join(out)
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" role="img">']
    for frac, lab in [(0, f"{hi:,.0f}"), (0.5, f"{(hi+lo)/2:,.0f}"), (1, f"{lo:,.0f}")]:
        y = 12 + frac*(h-44)
        s.append(f'<line x1="56" y1="{y:.0f}" x2="{w-20}" y2="{y:.0f}" stroke="#f0f1f4"/>')
        s.append(f'<text x="2" y="{y+4:.0f}" font-size="11" fill="#9ca3af">{lab}</text>')
    for name, lv, color in lines:
        y = Y(lv)
        s.append(f'<line x1="56" y1="{y:.1f}" x2="{w-20}" y2="{y:.1f}" stroke="{color}" stroke-width="1.4" stroke-dasharray="6 4"/>')
        s.append(f'<text x="{w-24}" y="{y-5:.1f}" font-size="12" fill="{color}" text-anchor="end" font-weight="700">{html.escape(name)} {lv:,.0f}</text>')
    s.append(f'<polyline points="{mapts(75)}" fill="none" stroke="#d97706" stroke-width="1.3"/>')
    s.append(f'<polyline points="{mapts(25)}" fill="none" stroke="#7c3aed" stroke-width="1.3"/>')
    s.append(f'<polyline points="{pts}" fill="none" stroke="#2563eb" stroke-width="2"/>')
    s.append(f'<circle cx="{X(len(closes)-1):.1f}" cy="{Y(closes[-1]):.1f}" r="3.5" fill="#2563eb"/>')
    s.append(f'<text x="56" y="{h-6}" font-size="11" fill="#9ca3af">{rows[0]["date"]}</text>')
    s.append(f'<text x="{w-20}" y="{h-6}" font-size="11" fill="#9ca3af" text-anchor="end">{rows[-1]["date"]} 終値 {closes[-1]:,.2f}</text>')
    s.append('</svg>')
    return ''.join(s)

def trend(d):
    if not d['last'] or d['ma25'] is None: return ('—','b-gray')
    c = d['last']['close']
    if d['ma75'] and c > d['ma25'] > d['ma75']: return ('上昇トレンド','b-green')
    if d['ma75'] and c < d['ma25'] < d['ma75']: return ('下降トレンド','b-red')
    if c > d['ma25']: return ('25日線の上','b-blue')
    return ('25日線の下','b-amber')

KEY = [
 ('CRWD','買いライン $214.40 は11/24に到達→アラート発出。その後反発し12/1にリセット。現在はラインから大きく上。', [( '買いライン①',214.40,'#dc2626'),('買いライン②',187.60,'#dc2626')]),
 ('NET','買い条件ライン $288.80：11/24到達→11/27反発確認で条件成立も見送り。その後急騰し、現在はラインのはるか上。', [('条件ライン',288.80,'#dc2626')]),
 ('AKAM','買いライン $82.70 は11/17（米時間）に到達→アラート発出。その後 Anthropic 契約などで急反発し、ラインを大きく上回る。', [('買いライン①',82.70,'#dc2626'),('買いライン②',77.40,'#dc2626')]),
 ('PANW','決算通過済み。押し目待ちのまま上場来高値圏。買いライン未設定。', []),
 ('ZS','買いラインはCRWDによる買収発表（11/23）で無効化。株価は買収対価（CRWD×1.135株）に連動。', [('無効化したライン',182,'#9ca3af')]),
 ('NVDA','保有銘柄でもある。-15%損切りライン $138.56：12/4終値 $138.81 はラインのわずか$0.25上。例外保有を継続中。', [('-15%ライン',138.56,'#dc2626')]),
 ('IONQ','損切り条件成立で11月に売却済み（ウォッチのみ残存）。その後反発しているが、ルール通りの退出だった。', []),
 ('4493.T','買いラインは凍結中（条件未達のため）。株価は凍結ライン ¥1,690 を大きく上回って推移＝買える状態ではない。', [('凍結ライン',1690,'#9ca3af')]),
 ('5016.T','支持帯 ¥2,400〜2,500 を割り込み続け、無効化条件が継続中。終値で支持帯を回復するまで様子見。', [('支持帯 上限',2500,'#dc2626'),('支持帯 下限',2400,'#dc2626')]),
 ('4507.T','押し目ゾーンは25日線（約¥3,170）。あと約-8%の調整＋反発確認が条件。アラート設定済み（未発報）。', [('押し目ゾーン',3170,'#16a34a')]),
 ('4523.T','押し目ゾーンは25日線（約¥5,280）。あと約-6%。アラート設定済み（未発報）。', [('押し目ゾーン',5280,'#16a34a')]),
 ('4502.T','押し目ゾーンは25日線（約¥6,940）。ただし12/11のCMD通過後が条件。アラート設定済み（未発報）。', [('押し目ゾーン',6940,'#16a34a')]),
 ('4519.T','押し目買いではなく200日線（約¥7,644）の奪還が条件。あと約+2.5%。アラート設定済み（未発報）。', [('200日線（奪還条件）',7644,'#16a34a')]),
 ('3940.T','2026-12-06に新規追加。ユーザーは12/7週に購入予定（例外エントリー）。125円で買った場合の-15%ラインは約106円。', [('-15%ライン（想定）',106,'#dc2626')]),
]
by_ticker = {w['ticker']: w for w in WL}

rows_html = []
for w in sorted(WL, key=lambda x: (data[x['ticker']]['ret3m'] is None, -(data[x['ticker']]['ret3m'] or -999))):
    t = w['ticker']; d = data[t]; cur = 'USD' if t.isalpha() else 'JPY'
    if t == '3857.T':
        rows_html.append("""<tr>
<td><b>ラック</b><br><span class="note">3857.T</span></td>
<td colspan="5"><b style="color:#dc2626">上場廃止済み</b> <span class="note">― 2025年2月25日、KDDIによるTOB（買付価格1,160円）で完全子会社化され上場廃止（JPX上場廃止銘柄一覧で確認）。最終取引値 1,156円（2025-02-21）。ファンドのダッシュボードで株価が長期間取得できていなかったのはこのため。ウォッチからの削除を推奨。</span></td>
<td><span class="tag b-red">上場廃止</span></td>
</tr>""")
        continue
    tr, tcls = trend(d)
    rows_html.append(f"""<tr>
<td><b>{html.escape(w['name'])}</b><br><span class="note">{t}{('／'+w['strategy']) if w.get('strategy') else ''}</span></td>
<td>{sparkline(d['closes'])}</td>
<td class="num"><b>{fmt(d['last']['close'] if d['last'] else None, cur)}</b><br><span class="{cls(d['chg'])}">{pct(d['chg'])}</span></td>
<td class="num">{pct(d['ret1m'])}</td><td class="num">{pct(d['ret3m'])}</td>
<td class="num">{pct(d['fromHigh3m'])}</td>
<td><span class="tag {tcls}">{tr}</span><br><span class="note">25日線 {fmt(d['ma25'],cur)}／75日線 {fmt(d['ma75'],cur)}</span></td>
</tr>""")

key_html = []
for t, note, lines in KEY:
    w = by_ticker.get(t); d = data[t]; cur = 'USD' if t.isalpha() else 'JPY'
    tr, tcls = trend(d)
    key_html.append(f"""<div class="card">
<h3>{html.escape(w['name'])}（{t}） <span class="tag {tcls}">{tr}</span></h3>
<div class="kpi"><div>終値<br><b>{fmt(d['last']['close'] if d['last'] else None, cur)}</b></div>
<div>前日比<br><b class="{cls(d['chg'])}">{pct(d['chg'])}</b></div>
<div>1ヶ月<br><b class="{cls(d['ret1m'])}">{pct(d['ret1m'])}</b></div>
<div>3ヶ月<br><b class="{cls(d['ret3m'])}">{pct(d['ret3m'])}</b></div>
<div>25日線<br><b>{fmt(d['ma25'],cur)}</b></div><div>75日線<br><b>{fmt(d['ma75'],cur)}</b></div><div>200日線<br><b>{fmt(d['ma200'],cur)}</b></div></div>
<div class="svgbox">{bigchart(t, lines)}</div>
<p class="legend">■ 青＝終値（直近3ヶ月）　■ 紫＝25日移動平均　■ 橙＝75日移動平均　破線＝買いライン／損切りライン等の登録水準</p>
<p style="font-size:14px;line-height:1.8">{html.escape(note)}</p>
</div>""")

n = len(WL)
up3 = sum(1 for w in WL if (data[w['ticker']]['ret3m'] or -999) > 0)
above25 = sum(1 for w in WL if data[w['ticker']]['last'] and data[w['ticker']]['ma25'] and data[w['ticker']]['last']['close'] > data[w['ticker']]['ma25'])
best = max(WL, key=lambda w: data[w['ticker']]['ret3m'] or -999)
worst = min(WL, key=lambda w: data[w['ticker']]['ret3m'] or 999)

page = f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>小林ファンド ウォッチリスト全銘柄状況｜株価・アラーム履歴（2026-12-06）</title>
<style>
  body {{ font-family: "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif; margin: 0; background: #f6f7fb; color: #1f2430; }}
  .wrap {{ max-width: 960px; margin: 0 auto; padding: 20px 16px 48px; }}
  h1 {{ font-size: 23px; margin: 8px 0 4px; line-height: 1.45; }}
  .sub {{ color: #6b7280; font-size: 13px; margin-bottom: 18px; line-height: 1.6; }}
  .card {{ background: #fff; border-radius: 16px; padding: 18px; margin: 16px 0; box-shadow: 0 2px 10px rgba(0,0,0,.06); }}
  .card h2 {{ font-size: 19px; margin: 0 0 10px; }}
  .card h3 {{ font-size: 16px; margin: 0 0 8px; }}
  table {{ border-collapse: collapse; width: 100%; font-size: 13px; margin: 8px 0; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 6px 8px; text-align: left; vertical-align: middle; }}
  th {{ background: #f3f4f6; }}
  td.num, th.num {{ text-align: right; }}
  .up {{ color: #16a34a; font-weight: 700; }} .down {{ color: #dc2626; font-weight: 700; }}
  .kpi {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 4px; }}
  .kpi div {{ background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 10px; padding: 8px 12px; font-size: 13px; }}
  .kpi b {{ font-size: 16px; }}
  .tag {{ display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 12px; font-weight: 700; }}
  .b-green {{ background: #f0fdf4; border: 1px solid #bbf7d0; }} .b-red {{ background: #fef2f2; border: 1px solid #fecaca; }}
  .b-blue {{ background: #eff6ff; border: 1px solid #bfdbfe; }} .b-amber {{ background: #fffbeb; border: 1px solid #fde68a; }} .b-gray {{ background: #f9fafb; border: 1px solid #e5e7eb; }}
  .legend {{ font-size: 12px; color: #6b7280; margin-top: 6px; line-height: 1.6; }}
  .note {{ font-size: 12px; color: #6b7280; line-height: 1.6; }}
  .verdict {{ border-left: 5px solid #2563eb; background: #eff6ff; padding: 12px 14px; border-radius: 0 10px 10px 0; font-size: 14.5px; line-height: 1.8; }}
  ul {{ margin: 6px 0; padding-left: 20px; line-height: 1.85; font-size: 14px; }}
  .tl {{ border-left: 3px solid #e5e7eb; margin-left: 8px; padding-left: 18px; }}
  .tl div {{ margin: 0 0 14px; font-size: 14px; line-height: 1.75; }}
  .tl b.date {{ color: #2563eb; }}
  .fire {{ background: #fef2f2; border: 1px solid #fecaca; border-radius: 10px; padding: 8px 12px; }}
  .svgbox {{ width: 100%; overflow-x: auto; }}
  svg text {{ font-family: "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif; }}
</style></head><body><div class="wrap">
<h1>👀 小林ファンド ウォッチリスト全{n}銘柄の状況<br>― 株価チャートとアラーム履歴</h1>
<div class="sub">2026年12月6日作成 ／ 株価は直近営業日（日本株 2026-12-04終値、米国株 2026-12-04終値）／ チャートはYahoo Finance日次データ（直近3ヶ月表示、移動平均は1年データで計算）／ ウォッチ登録・メモは小林ファンドのダッシュボード（2026-12-06更新）に基づく</div>

<div class="card"><h2>📌 全体サマリー</h2>
<div class="verdict">ウォッチ{n}銘柄（うち<b>ラックは2025年2月に上場廃止済み</b>と判明。削除推奨）のうち、<b>25日線の上にいるのは{above25}銘柄</b>、<b>直近3ヶ月でプラスの銘柄は{up3}銘柄</b>。構図は「米セキュリティと製薬が強く、重工・半導体・量子が弱い」という二極化。買いラインに近い銘柄は今はなく、<b>直近のアラームは全部“遠ざかった”側</b>——つまり今は「買うものがない」状態が正直な現在地。例外は買うと決めたノムラシステム（3940）と、損切りライン際のNVDA（保有）だけ。</div>
<div class="kpi">
<div>ウォッチ銘柄<br><b>{n}銘柄</b></div>
<div>25日線の上<br><b>{above25}銘柄</b></div>
<div>3ヶ月プラス<br><b>{up3}銘柄</b></div>
<div>3ヶ月 最良<br><b>{html.escape(best['name'])}</b> {pct(data[best['ticker']]['ret3m'])}</div>
<div>3ヶ月 最弱<br><b>{html.escape(worst['name'])}</b> {pct(data[worst['ticker']]['ret3m'])}</div>
</div></div>

<div class="card"><h2>📋 全銘柄一覧（3ヶ月騰落率の降順）</h2>
<table>
<tr><th>銘柄</th><th>3ヶ月チャート</th><th class="num">終値／前日比</th><th class="num">1ヶ月</th><th class="num">3ヶ月</th><th class="num">3ヶ月高値から</th><th>トレンド判定</th></tr>
{''.join(rows_html)}
</table>
<p class="note">トレンド判定は終値と25日・75日移動平均の位置関係のみによる機械的な分類。<b>ラック（3857.T）は2025年2月に上場廃止済み</b>のため、株価・チャートは存在しない（詳細は表中の注記）。</p>
</div>

<div class="card"><h2>🔔 アラーム履歴（買いライン到達アラート）</h2>
<div class="tl">
<div class="fire"><b class="date">2026-11-18 未明（米11/17セッション）</b> ― <b>3ライン同時到達・アラート発出</b><br>ZS $182、CRWD $214.40、AKAM $82.70 の買いラインに同時到達。米株買いラインアラート（火〜土 01:39／06:39 JST）の初発報。その後 AKAM は当日引けでリセット条件を満たし、ZS も翌日にリセット。</div>
<div class="fire"><b class="date">2026-11-24 未明（米11/23セッション）</b> ― <b>CRWD $214.40 再到達・アラート発出</b><br>CRWDがZscaler買収発表で-11%急落し、安値 $200.53 でラインを再び割った。ZSは買収対価に連動して+17.7%急騰し、ZSの買いライン（$182）はこの日に<b>無効化</b>された。</div>
<div class="fire"><b class="date">2026-11-24〜28</b> ― <b>NET $288.80 の一連の流れ</b><br>11/24 終値 $287.29 で条件ラインに到達 → 11/25 は反発確認なし（終値 $283.30、安値も切り下げ）と報告 → 11/27 終値 $296.79（+4.76%）で<b>反発確認＝登録条件が成立</b>と報告。ただしユーザーはエントリーを見送り、NET は 11/30 に $331.75 まで上昇した（条件成立→見送りの記録としてメモに残っている）。</div>
<div><b class="date">2026-12-01 未明</b> ― CRWD $214.40 がリセット<br>株価がライン+2%（$218.69）を回復したため、アラート済み状態を解除。以後の再到達で再び通知される状態に戻った。</div>
<div><b class="date">2026-12-05 朝（最新チェック）</b> ― 到達ラインなし<br>ZS $296.94／CRWD $267.31／AKAM $108.82。最も近い CRWD でも買いラインまで約-20%。全ライン未アラートのまま監視継続中。</div>
<div><b class="date">2026-12-06</b> ― 製薬押し目アラートを設定（発報はまだゼロ）<br>塩野義 ¥3,170／エーザイ ¥5,280／武田 ¥6,940（12/11 CMD通過後）／中外は200日線 ¥7,644 奪還。平日引け後にチェックし、ゾーン初回突入時のみ通知する設定。現在は4銘柄とも未突入。</div>
</div>
<h3>損切り・無効化条件のアラーム（引け後チェックから）</h3>
<ul>
<li><b>NVDA</b>：2026-11-20（米セッション）に -15%ライン（$138.56）と75日線条件の両方が終値で成立 → ユーザーは「例外保有」を決定。12/4終値は $138.81 で、ラインのわずか $0.25 上。12/5に例外継続を再確認済み</li>
<li><b>IONQ</b>：両条件が成立し、ルール通り売却済み（ウォッチには残っている）</li>
<li><b>ＪＸ金属</b>：支持帯 ¥2,400〜2,500 を割り込み続け、無効化条件が継続中</li>
<li><b>サイバーセキュリティクラウド</b>：買い条件の前提が崩れて買いラインは凍結中。株価は凍結ラインを上回るが「買いではない」状態が続く</li>
<li><b>アシックス</b>：無効化ライン ¥4,180 を再び下回り（12/4終値 ¥4,141）、メモ復活の選択肢は消滅。ウォッチに残すか外すかが未決</li>
</ul>
</div>

<h2 style="margin:22px 0 4px">📈 主要銘柄のチャート（買いライン・条件つき）</h2>
{''.join(key_html)}

<div class="card"><h2>📚 出典・前提</h2>
<p class="note" style="font-size:12.5px;line-height:1.9">
・株価・チャート：Yahoo Finance 日次データ（2026-12-06取得、直近営業日終値）。ファンドのダッシュボード値（2026-12-06 refreshmarket 実行済み）と突合し、大きな乖離がないことを確認した<br>
・アラーム履歴：小林ファンドの監視状態ファイル（us-buyline-alert-state.md／pharma-dip-alert-state.md）と引け後チェック記録に基づく。アラートは「エピソードごとに初回到達のみ通知、ライン+2%（製薬は+3%）回復でリセット」のルールで運用されている<br>
・買いライン・条件は各銘柄のウォッチメモに登録されたもの。ZSのラインは買収発表により無効化済み、CSCのラインは凍結中<br>
・本ページは情報整理であり投資勧誘ではない
</p></div>

</div></body></html>"""

open('/home/hatch/workspace/html-repo/watchlist-overview-2026-12-06.html','w',encoding='utf-8').write(page)
print('written', len(page))
