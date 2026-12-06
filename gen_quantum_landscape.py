#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json

F = {}
R = {}
for f in ('/tmp/sec_full.json', '/tmp/q_full.json'):
    F.update(json.load(open(f)))
for f in ('/tmp/sec_prices.json', '/tmp/q_prices.json'):
    R.update(json.load(open(f)))
WATCH = {'CRWD', 'PANW', 'ZS', 'NET', 'AKAM', '4704.T', '3692.T', '4493.T', '4498.T', 'NVDA', 'IONQ', '6701.T', '3788.T'}


def fp(t, v):
    if v is None:
        return '―'
    if t.endswith('.T'):
        return f"¥{v:,.0f}"
    return f"${v:,.2f}"


def pct_from(close, target):
    return round((target / close - 1) * 100, 1)


def kabutan(t):
    if t.endswith('.T'):
        code = t.replace('.T', '')
        return f'<a class="kbtn" href="https://kabutan.jp/stock/?code={code}" target="_blank" rel="noopener">株探 ↗</a>'
    return f'<a class="kbtn" href="https://us.kabutan.jp/stocks/{t}" target="_blank" rel="noopener">株探（米国版）↗</a>'


def dev_chip(label, v):
    if v is None:
        return f'<span class="dchip">{label} ―（上場直後）</span>'
    if v <= 0:
        bg, col = '#dbeafe', '#1d4ed8'
    elif v <= 10:
        bg, col = '#f0fdf4', '#15803d'
    elif v <= 25:
        bg, col = '#fef9c3', '#a16207'
    elif v <= 45:
        bg, col = '#ffedd5', '#c2410c'
    else:
        bg, col = '#fee2e2', '#b91c1c'
    return f'<span class="dchip" style="background:{bg};color:{col}">{label} {v:+.1f}%</span>'


def cheapness(d):
    if d['dev200'] is not None:
        avg = (d['dev75'] + d['dev200']) / 2
        note = ''
    else:
        avg = d['dev75']
        note = '（200日線は上場直後のため75日線のみで判定）'
    if avg <= -5:
        lab, col = '割安圏', '#2563eb'
    elif avg <= 5:
        lab, col = '適正〜やや割安', '#0d9488'
    elif avg <= 20:
        lab, col = 'やや過熱', '#ca8a04'
    elif avg <= 40:
        lab, col = '過熱', '#ea580c'
    else:
        lab, col = 'かなり過熱', '#dc2626'
    pos = max(0.0, min(100.0, (avg + 20) / 120 * 100))
    gauge = ('<div class="gauge"><div class="gtrack"></div>'
             f'<div class="gmark" style="left:{pos:.0f}%;background:{col}"></div></div>'
             f'<div class="glabel" style="color:{col}">{lab}（乖離平均 {avg:+.1f}%）{note}</div>')
    return avg, lab, gauge


def dip_lines(t, d):
    close = d['close']
    dev75, dev200 = d['dev75'], d['dev200']
    if dev75 is not None and dev75 >= 3:
        z1 = f"<b>{fp(t, d['ma75'])}</b>（75日線、現在比 {pct_from(close, d['ma75']):+.1f}%）"
        if dev200 is not None and dev200 >= 3:
            z2 = f"<b>{fp(t, d['ma200'])}</b>（200日線、現在比 {pct_from(close, d['ma200']):+.1f}%）"
        else:
            z2 = f"<b>{fp(t, d['low3m'])}</b>（直近3か月安値、現在比 {pct_from(close, d['low3m']):+.1f}%）"
        return z1, z2
    if dev200 is not None and dev200 >= 3:
        z1 = f"<b>現在水準〜{fp(t, d['ma200'])}</b>（すでに75日線の下。200日線が支えになるか）"
        z2 = f"<b>{fp(t, d['low3m'])}</b>（直近3か月安値、現在比 {pct_from(close, d['low3m']):+.1f}%）"
        return z1, z2
    z1 = f"<b>{fp(t, d['low3m'])}</b>（直近3か月安値、現在比 {pct_from(close, d['low3m']):+.1f}%）。ここで下げ止まれるかが先"
    z2 = '安値を終値で割れたら<b>見送り</b>（下落トレンドの途中では拾わない）'
    return z1, z2


def spark_svg(d):
    sp, s25, s75 = d['spark'], d['sma25'], d['sma75']
    vals = [v for v in sp if v] + [v for v in s25 if v] + [v for v in s75 if v]
    lo, hi = min(vals), max(vals)
    rng = (hi - lo) or 1

    def pts(arr):
        out = []
        for i, v in enumerate(arr):
            if v is None:
                continue
            x = i / (len(arr) - 1) * 300
            y = 78 - (v - lo) / rng * 72
            out.append(f"{x:.1f},{y:.1f}")
        return ' '.join(out)

    return ('<svg viewBox="0 0 300 84" class="spark" preserveAspectRatio="none">'
            f'<polyline points="{pts(s75)}" fill="none" stroke="#16a34a" stroke-width="1.4" stroke-dasharray="4 2"/>'
            f'<polyline points="{pts(s25)}" fill="none" stroke="#f59e0b" stroke-width="1.4"/>'
            f'<polyline points="{pts(sp)}" fill="none" stroke="#1e3a8a" stroke-width="2"/>'
            '</svg>'
            '<div class="sparkleg"><span style="color:#1e3a8a">― 株価</span> '
            '<span style="color:#f59e0b">― 25日線</span> '
            '<span style="color:#16a34a">- - 75日線</span>（直近3か月）</div>')


def ret_html(v):
    if v is None:
        return '―'
    cls = 'up' if v >= 0 else 'down'
    arrow = '▲' if v >= 0 else '▼'
    return f'<span class="{cls}">{arrow} {abs(v):.1f}%</span>'


def card(name, ticker, market, point):
    d = F.get(ticker)
    r = R.get(ticker) or {}
    badge = ''
    if ticker in WATCH:
        badge = '<span class="badge bg-blue">ファンド監視中</span>'
    if ticker == 'NVDA':
        badge += ' <span class="badge bg-amber">ファンド保有・例外継続中</span>'
    if not d:
        return (f'<div class="company"><div class="chead"><span class="cname">{name}</span>'
                f'<span class="tick">{ticker.replace(".T", "")}</span>{kabutan(ticker)}</div>'
                f'<div class="cpoint">{point}</div><div class="cprice">株価データ取得不可</div></div>')
    avg, lab, gauge = cheapness(d)
    z1, z2 = dip_lines(ticker, d)
    chips = dev_chip('25日線', d['dev25']) + dev_chip('75日線', d['dev75']) + dev_chip('200日線', d['dev200'])
    return f'''<div class="company">
  <div class="chead"><span class="cname">{name}</span><span class="tick">{ticker.replace('.T', '')}</span><span class="mkt">{market}</span>{badge}{kabutan(ticker)}</div>
  <div class="cpoint">{point}</div>
  {spark_svg(d)}
  <div class="cprice">株価 {fp(ticker, d['close'])} ／ 1か月 {ret_html(r.get('r1m'))} ／ 3か月 {ret_html(r.get('r3m'))}</div>
  <div class="devrow">{chips}</div>
  {gauge}
  <div class="dipbox">🎯 推奨押し目ライン<br>第1ライン：{z1}<br>第2ライン：{z2}</div>
</div>'''


def cat(title, tailwind, us_cards, jp_cards, extra=''):
    us = ''.join(us_cards) if us_cards else '<div class="none">米国は該当なし／未掲載</div>'
    jp = ''.join(jp_cards) if jp_cards else '<div class="none">日本は該当なし／未掲載</div>'
    return f'''<div class="card">
<h2>{title}</h2>
<div class="tailwind">{tailwind}</div>
<div class="cols"><div class="col"><h3>🇺🇸 米国（上場）</h3>{us}</div><div class="col"><h3>🇯🇵 日本</h3>{jp}</div></div>
{extra}
</div>'''


cats = []
cats.append(cat('🏢 大手テック', '量子が外れても本業で耐えられる層。ただし量子の売上比率は小さく、株価は本業で決まる',
    [card('IBM', 'IBM', 'NYSE', '超伝導方式。ロードマップが最も具体的'),
     card('Alphabet', 'GOOGL', 'NASDAQ', '超伝導チップ「Willow」。75日線・200日線を下回る押し目位置'),
     card('Microsoft', 'MSFT', 'NASDAQ', 'トポロジカル方式とAzure Quantum'),
     card('Amazon', 'AMZN', 'NASDAQ', 'クラウドサービスBraketで各社の量子コンピュータを提供。移動平均線ほぼフラットな位置'),
     card('NVIDIA', 'NVDA', 'NASDAQ', '量子とGPUを組み合わせる計算基盤。方式に関係なく恩恵を受ける。※足元はAI株全体の調整で75日線-31.7%と深い押し目。ファンドでは例外保有中で損切りライン$138.56（12/4終値$138.81）の攻防中')],
    []))

cats.append(cat('⚛️ 本体：イオントラップ方式', 'イオンを電磁場で捕捉する方式。精度の高さが強み',
    [card('IonQ', 'IONQ', 'NYSE', '専業の最大手の一つ。7月の増資で手元資金を6.6億→16億ドルに増強。ファンドでは11月にルール通り売却済み（$22.26）で、今は監視のみ'),
     card('Quantinuum', 'QNT', 'NASDAQ', 'Honeywellの量子部門とCambridge Quantumが統合。Honeywellが議決権の半分近くを保有。2026年6月に$60で上場し約16.8億ドルを調達した最大の案件。上場128営業日で200日線はまだなく、25日線乖離+43%は上場直後の過熱')],
    []))

cats.append(cat('⚛️ 本体：超伝導方式', '極低温で動く最も実績のある方式。規模の勝負になる',
    [card('Rigetti', 'RGTI', 'NASDAQ', 'IBMやGoogleと同じ超伝導方式の専業。200日線-33.3%と深く沈んでいる'),
     card('IQM', 'IQMX', 'NASDAQ（フィンランド）', 'フィンランドの超伝導専業。2026年6月上場')],
    [card('富士通', '6702.T', '東証プライム', '日本の本命。理研と256量子ビット機を稼働、2026年に1,000量子ビット機を予定。※カードは右の「日本：本体開発」にも掲載')]))

cats.append(cat('⚛️ 本体：中性原子方式', '原子をレーザーで並べる方式。量子センサーや原子時計も手がける企業が多い',
    [card('Infleqtion', 'INFQ', 'NASDAQ', '中性原子＋量子センサー・原子時計。2026年2月上場'),
     card('Pasqal', 'PSQL', 'NASDAQ（フランス）', 'フランスの中性原子専業。2026年8月上場。200日線-50.1%と上場来の下落が最も深い部類')],
    []))

cats.append(cat('⚛️ 本体：光量子方式', '光を使うため常温で動かせる可能性がある方式',
    [card('Xanadu', 'XNDU', 'NASDAQ（カナダ）', 'カナダの光量子専業。2026年3月上場。75日線-46.4%と深い下落の途中'),
     card('Quantum Computing Inc', 'QUBT', 'NASDAQ', '光量子の小型専業。テーマで急騰・急落を繰り返す代表格')],
    [card('NTT', '9432.T', '東証プライム', '光量子コンピュータと量子通信。※カードは「日本：本体開発」にも掲載')]))

cats.append(cat('⚛️ 本体：アニーリング方式', '最適化計算に特化。ゲート型より商用利用では先行',
    [card('D-Wave', 'QBTS', 'NYSE', '最適化計算に特化し商用利用で先行。ただし直近12か月の売上は2,200万ドル程度で、株価は「10年後の夢」でついている')],
    [card('NEC', '6701.T', '東証プライム', 'アニーリング方式。耐量子暗号も手がける。※カードは「日本：本体開発」にも掲載')]))

cats.append(cat('🧩 ソフトウェア', 'ハードの方式が固まる前に、開発基盤の側で位置を取る層',
    [card('Horizon Quantum', 'HQ', 'NASDAQ', '量子向けソフトウェア開発。2026年3月上場')],
    [card('フィックスターズ', '3687.T', '東証グロース', '国内で最も量子ビジネスに近い上場企業。D-Waveの日本初の代理店として最適化ソリューションを展開。※カードは「日本：ソフト」にも掲載')]))

cats.append(cat('🛡️ 防御側：耐量子暗号（PQC）', '量子で今の暗号が破られる前提で備える側。2035年の移行期限に向けた需要は「方式の勝ち負け」と無関係',
    [card('Arqit', 'ARQQ', 'NASDAQ', '量子でも破られない暗号の専業（小型）。25日線乖離+60.0%と急騰中で、押し目待ちの位置'),
     card('Palo Alto Networks', 'PANW', 'NASDAQ', 'セキュリティ大手として耐量子暗号を取り込む（証明書管理Venafiを持つ）'),
     card('Cloudflare', 'NET', 'NYSE', '同じく大手としてPQC対応を基盤に実装')],
    [card('GMOグローバルサインHD', '3788.T', '東証プライム', '証明書・PQCの本命。前回のセキュリティ編と同じ顔ぶれ'),
     card('サイバートラスト', '4498.T', '東証プライム', '電子認証。11期連続の増収増益')]))

cats.append(cat('🇯🇵 日本：本体開発（大手）', '量子の比率は小さいが、国家プロジェクトの受け皿になる層',
    [],
    [card('富士通', '6702.T', '東証プライム', '日本の本命。理研と2025年に256量子ビットの超伝導機を稼働、2026年に1,000量子ビット機の導入を予定'),
     card('NTT', '9432.T', '東証プライム', '光量子コンピュータと量子通信。乖離は小さく穏やかな位置'),
     card('NEC', '6701.T', '東証プライム', 'アニーリング方式。耐量子暗号も手がける'),
     card('日立製作所', '6501.T', '東証プライム', 'シリコン方式の量子技術')]))

cats.append(cat('🔧 日本：部品・周辺', '「どの方式が勝っても売れるもの」の日本側。量子ニュースで動くが業績は本業寄り',
    [],
    [card('エヌエフホールディングス', '6864.T', '東証スタンダード', '量子研究向けの電子計測機器。国産量子コンピュータ開発を電源・計測・信号処理の面から支える。乖離は小さめ'),
     card('住友重機械工業', '6302.T', '東証プライム', '冷凍機。超伝導方式は極低温が必要。75日線・200日線を下回る位置'),
     card('日本酸素HD', '4091.T', '東証プライム', 'ヘリウムなどの産業ガス。冷却に使う'),
     card('オキサイド', '6521.T', '東証グロース', '光学結晶。光量子方式やレーザー向け。12/3に量子テーマで+8%と動いた'),
     card('QDレーザ', '6613.T', '東証グロース', '量子ドットレーザー。25日線・75日線を下回る押し目位置'),
     card('浜松ホトニクス', '6965.T', '東証プライム', '光センサーとレーザー。75日線・200日線をやや下回る位置')]))

cats.append(cat('💻 日本：ソフト・ソリューション', '量子コンピュータを「使う側」の実装で稼ぐ層',
    [],
    [card('フィックスターズ', '3687.T', '東証グロース', '国内で最も量子ビジネスに近い上場企業。D-Waveの日本初の代理店として、量子コンピュータを使った最適化ソリューションを展開'),
     card('テラスカイ', '3915.T', '東証プライム', '量子ソフトの会社を傘下に持つ'),
     card('HPCシステムズ', '6597.T', '東証グロース', '高性能計算と量子コンピュータの開発。75日線-17.5%と沈んでいる')]))

NAMES = {
    'IBM': 'IBM', 'GOOGL': 'Alphabet', 'MSFT': 'Microsoft', 'AMZN': 'Amazon', 'NVDA': 'NVIDIA',
    'IONQ': 'IonQ', 'QNT': 'Quantinuum', 'RGTI': 'Rigetti', 'IQMX': 'IQM', 'INFQ': 'Infleqtion',
    'PSQL': 'Pasqal', 'XNDU': 'Xanadu', 'QUBT': 'Quantum Computing', 'QBTS': 'D-Wave', 'HQ': 'Horizon Quantum',
    'ARQQ': 'Arqit', 'PANW': 'Palo Alto', 'NET': 'Cloudflare',
    '6702.T': '富士通', '9432.T': 'NTT', '6701.T': 'NEC', '6501.T': '日立製作所', '6864.T': 'エヌエフHD',
    '6302.T': '住友重機械', '4091.T': '日本酸素HD', '6521.T': 'オキサイド', '6613.T': 'QDレーザ',
    '6965.T': '浜松ホトニクス', '3687.T': 'フィックスターズ', '3915.T': 'テラスカイ', '6597.T': 'HPCシステムズ',
    '3788.T': 'GMOグローバルサインHD', '4498.T': 'サイバートラスト',
}
rows = []
for t, d in F.items():
    if not d or t not in NAMES:
        continue
    avg, lab, _ = cheapness(d)
    z1, _ = dip_lines(t, d)
    rows.append((avg, t, d, lab, z1))
rows.sort(key=lambda x: x[0])
rank_rows = ''
for i, (avg, t, d, lab, z1) in enumerate(rows, 1):
    d75 = f"{d['dev75']:+.1f}%" if d['dev75'] is not None else '―'
    d200 = f"{d['dev200']:+.1f}%" if d['dev200'] is not None else '―'
    rank_rows += (f'<tr><td>{i}</td><td><b>{NAMES[t]}</b> <span class="tick">{t.replace(".T", "")}</span></td>'
                  f'<td>{fp(t, d["close"])}</td><td>{d75}</td><td>{d200}</td>'
                  f'<td>{lab}</td><td>{z1}</td></tr>')

html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>量子コンピュータ 日米ランドスケープ｜方式×カテゴリ×銘柄別 乖離・押し目ライン（2026-12-06）</title>
<style>
  body {{ font-family: "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif; margin: 0; background: #f6f7fb; color: #1f2430; }}
  .wrap {{ max-width: 920px; margin: 0 auto; padding: 20px 16px 48px; }}
  h1 {{ font-size: 24px; margin: 8px 0 4px; line-height: 1.4; }}
  .sub {{ color: #6b7280; font-size: 13px; margin-bottom: 18px; line-height: 1.6; }}
  .card {{ background: #fff; border-radius: 16px; padding: 18px; margin: 16px 0; box-shadow: 0 2px 10px rgba(0,0,0,.06); }}
  .card h2 {{ font-size: 19px; margin: 0 0 6px; }}
  .card h3 {{ font-size: 14.5px; margin: 8px 0 8px; }}
  .tailwind {{ font-size: 13px; color: #374151; background: #fdf4ff; border: 1px solid #f0abfc; border-radius: 8px; padding: 7px 10px; margin-bottom: 12px; line-height: 1.6; }}
  .cols {{ display: flex; flex-wrap: wrap; gap: 14px; }}
  .col {{ flex: 1 1 380px; }}
  .company {{ border: 1px solid #e5e7eb; border-radius: 12px; padding: 12px; margin-bottom: 12px; background: #fff; }}
  .chead {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
  .cname {{ font-weight: 700; font-size: 15px; }}
  .tick {{ font-size: 11.5px; font-weight: 700; color: #2563eb; background: #eff6ff; border-radius: 6px; padding: 1px 7px; }}
  .mkt {{ font-size: 11px; color: #6b7280; }}
  .kbtn {{ font-size: 11.5px; font-weight: 700; color: #047857; background: #ecfdf5; border: 1px solid #a7f3d0; border-radius: 6px; padding: 1px 7px; text-decoration: none; }}
  .cpoint {{ font-size: 13.5px; line-height: 1.7; margin-top: 5px; }}
  .cprice {{ font-size: 12.5px; color: #374151; margin-top: 6px; }}
  .spark {{ width: 100%; height: 84px; margin-top: 8px; background: #f8fafc; border-radius: 8px; }}
  .sparkleg {{ font-size: 11px; color: #6b7280; margin-top: 2px; }}
  .devrow {{ display: flex; flex-wrap: wrap; gap: 5px; margin-top: 8px; }}
  .dchip {{ font-size: 12px; font-weight: 700; border-radius: 6px; padding: 2px 8px; }}
  .gauge {{ position: relative; height: 10px; margin-top: 10px; }}
  .gtrack {{ position: absolute; left: 0; right: 0; top: 3px; height: 4px; border-radius: 2px; background: linear-gradient(90deg, #2563eb, #0d9488 25%, #ca8a04 55%, #ea580c 75%, #dc2626); opacity: .45; }}
  .gmark {{ position: absolute; top: 0; width: 10px; height: 10px; border-radius: 50%; margin-left: -5px; border: 2px solid #fff; box-shadow: 0 1px 4px rgba(0,0,0,.3); }}
  .glabel {{ font-size: 12.5px; font-weight: 700; margin-top: 3px; }}
  .dipbox {{ margin-top: 9px; background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 8px; padding: 8px 10px; font-size: 13px; line-height: 1.75; }}
  .none {{ font-size: 13px; color: #9ca3af; border: 1px dashed #d1d5db; border-radius: 12px; padding: 12px; }}
  .up {{ color: #16a34a; font-weight: 700; }}
  .down {{ color: #dc2626; font-weight: 700; }}
  .badge {{ display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; color: #fff; }}
  .bg-blue {{ background: #2563eb; }} .bg-green {{ background: #16a34a; }} .bg-amber {{ background: #d97706; }}
  table {{ border-collapse: collapse; width: 100%; font-size: 12.8px; margin: 8px 0; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 6px 8px; text-align: left; }}
  th {{ background: #f3f4f6; }}
  .twrap {{ overflow-x: auto; }}
  .quad {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 10px 0; }}
  .qbox {{ border-radius: 12px; padding: 12px; font-size: 13.5px; line-height: 1.7; border: 1px solid #e5e7eb; }}
  .q1 {{ background: #fef2f2; }} .q2 {{ background: #fffbeb; }} .q3 {{ background: #f0fdf4; }} .q4 {{ background: #eff6ff; }}
  .axis {{ font-size: 12px; color: #6b7280; }}
  .note {{ font-size: 12.5px; color: #6b7280; line-height: 1.7; }}
  .verdict {{ border-left: 5px solid #7c3aed; background: #f5f3ff; padding: 12px 14px; border-radius: 0 10px 10px 0; font-size: 14.5px; line-height: 1.8; }}
  .warn {{ border-left: 5px solid #dc2626; background: #fef2f2; padding: 12px 14px; border-radius: 0 10px 10px 0; font-size: 14px; line-height: 1.8; }}
  .src {{ font-size: 12.5px; line-height: 1.9; }}
  .src a {{ color: #2563eb; }}
</style>
</head>
<body>
<div class="wrap">
<h1>⚛️ 量子コンピュータ 日米ランドスケープ<br>― 方式 × カテゴリ × 銘柄別の乖離・押し目ライン</h1>
<div class="sub">2026年12月6日作成 ／ 分類と各社のポイントはユーザー調査リストに基づく。株価・移動平均線は2026年12月4日終値までのYahoo Finance日次データ（1年分）から算出。<b>バリュエーションは未検証</b>。「割安度」は移動平均線からの乖離で測ったテクニカルな位置づけで、専業銘柄では「割安」ではなく「深く下落した」ことを示すに過ぎない点に注意（本文の注意書き参照）。各カードの <span class="kbtn">株探 ↗</span> から株探の銘柄ページへ飛べる。</div>

<div class="card">
<h2>🗺️ 方式マップ：どの方式に、どの会社がいるか</h2>
<div class="twrap"><table>
<tr><th>方式</th><th>本体の代表</th><th>特徴</th><th>方式が勝つと一緒に売れる周辺</th></tr>
<tr><td><b>超伝導</b></td><td>IBM、Alphabet、Rigetti、IQM、富士通</td><td>最も実績がある。極低温が必要で規模の勝負</td><td>住友重機械（冷凍機）、日本酸素HD（ヘリウム）</td></tr>
<tr><td><b>イオントラップ</b></td><td>IonQ、Quantinuum</td><td>精度の高さが強み</td><td>レーザー・光学部品（浜松ホトニクス等）</td></tr>
<tr><td><b>中性原子</b></td><td>Infleqtion、Pasqal</td><td>原子をレーザーで配列。センサー応用も</td><td>レーザー・光学（オキサイド、QDレーザ）</td></tr>
<tr><td><b>光量子</b></td><td>Xanadu、Quantum Computing、NTT</td><td>常温動作の可能性。通信との親和性</td><td>オキサイド（光学結晶）、浜松ホトニクス（光センサー）</td></tr>
<tr><td><b>アニーリング</b></td><td>D-Wave、NEC</td><td>最適化特化。商用利用で先行</td><td>フィックスターズ（導入ソリューション）</td></tr>
<tr><td><b>シリコン</b></td><td>日立製作所</td><td>半導体技術の延長で量産性に期待</td><td>計測機器（エヌエフHD）</td></tr>
<tr><td><b>トポロジカル</b></td><td>Microsoft</td><td>誤り耐性が理論上の強み。実用化はこれから</td><td>―</td></tr>
</table></div>
<p class="note">2026年は上場ラッシュの年：2月Infleqtion、3月Xanadu・Horizon Quantum、6月Quantinuum（$60で上場、約16.8億ドル調達＝最大案件）とIQM、7月（調査リスト記載）／8月Pasqal。上場直後の銘柄は200日線が算出できないものがある。</p>
<div class="verdict"><b>ごまの所見</b>：セキュリティ編とは真逆で、こちらは<b>専業銘柄の多くが移動平均線を大きく下回る「テーマの谷」</b>にある。Pasqalは200日線-50%、Xanaduは75日線-46%、D-Waveは200日線-46%。ただしこれは割安の証明ではなく、「夢の値段から半値になった夢」というだけ。テクニカルに押し目らしい形なのは、乖離が小さい大手・周辺側（富士通 +2.1%、NTT +1.6%、エヌエフHD +4.0% など75日線基準）と、200日線に張り付くAlphabet（-15.0%）のような大手の押し目。専業を拾うなら「方式への賭け」としてサイズを割り切るのが前提になる。</div>
</div>

<div class="card">
<h2>🎯 狙い方の整理（リスク × 確実性）</h2>
<div class="axis">縦軸：夢の大きさ（リターン）／ 横軸：確実性 →</div>
<div class="quad">
  <div class="qbox q1"><b>① 本命の方式に賭ける</b>（夢：大／確実性：低）<br>IonQ、Quantinuum、Rigetti、D-Wave<br><span class="note">大当たりか消滅か。最もハイリスク</span></div>
  <div class="qbox q2"><b>② 大手テックで持つ</b>（夢：中／確実性：中）<br>IBM、Alphabet、富士通<br><span class="note">量子が外れても本業で耐えられる。量子の売上比率は小さい</span></div>
  <div class="qbox q3"><b>③ 方式に関係なく売れるもの</b>（夢：中／確実性：中〜高）<br>NVIDIA、エヌエフHD、住友重機、浜松ホトニクス<br><span class="note">どの方式が勝っても部品や計測機器は必要</span></div>
  <div class="qbox q4"><b>④ 脅威に備える側</b>（夢：小〜中／確実性：最も高い）<br>GMOグローバルサインHD、サイバートラスト<br><span class="note">2035年の移行期限が決まった需要</span></div>
</div>
</div>

<div class="card">
<h2>📊 押し目に近い順ランキング（全32銘柄）</h2>
<p class="note">75日線・200日線からの乖離平均が小さい順。※専業銘柄の上位ランクは「割安」ではなく「下落が深い」の意味。買う判断は売上・資金繰り（増資リスク）の確認が別途必須。</p>
<div class="twrap"><table>
<tr><th>#</th><th>銘柄</th><th>現在値</th><th>75日線乖離</th><th>200日線乖離</th><th>割安度（テクニカル）</th><th>推奨押し目 第1ライン</th></tr>
{rank_rows}
</table></div>
</div>

{''.join(cats)}

<div class="card">
<h2>⚠️ 注意点（調査リストより）</h2>
<div class="warn">
・<b>専業銘柄は売上に比べて株価が非常に高い</b>。D-Waveの直近12か月売上は2,200万ドル程度。今の売上ではなく10年後の夢で値段がついている<br>
・<b>増資による希薄化が頻繁</b>。研究開発に巨額の資金が必要で、株価が上がると増資する。IonQも7月の増資で手元資金を6.6億→16億ドルに増やした<br>
・<b>日本の大手は量子の比率が小さい</b>。量子ニュースで動くことはあるが、業績は本業のITサービスや通信で決まる<br>
・<b>テーマ株として急騰・急落を繰り返す</b>。みんかぶの量子テーマでも12/3にユビキタスAIが1日で+22%、オキサイドが+8%と動いている
</div>
<p class="note">押し目ラインの考え方（セキュリティ編と共通）：第1ライン=75日線（すでに下回っている銘柄は直近安値のサポート確認が先）、第2ライン=200日線または「安値を割れたら見送り」。ラインに触れたら自動で買いではなく、反発確認と組み合わせる前提。専業銘柄ではこれに加えて「増資・希薄化の予定がないか」を必ず確認すること。</p>
</div>

<div class="card">
<h2>🔗 出典・データ</h2>
<p class="src">
・分類・方式・各社のポイント・注意点：ユーザー調査リスト（2026-12-06共有）<br>
・株価・移動平均線（25/75/200日）・乖離率・直近安値：Yahoo Finance 日次データ（2026-12-04終値まで1年分）から算出<br>
・銘柄詳細：各カードの株探リンク先<br>
・関連ページ：<a href="https://kobayashi-kei.github.io/html-repo/cybersecurity-landscape-2026-12-06.html">サイバーセキュリティ 日米ランドスケープ</a>
</p>
<p class="note">本ページは調べる候補の整理を目的としたもので、売買の推奨ではありません。</p>
</div>

</div>
</body>
</html>'''

open('/home/hatch/workspace/html-repo/quantum-computing-landscape-2026-12-06.html', 'w').write(html)
print('written', len(html))
