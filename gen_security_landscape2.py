#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json

F = json.load(open('/tmp/sec_full.json'))
R = json.load(open('/tmp/sec_prices.json'))
WATCH = {'CRWD', 'PANW', 'ZS', 'NET', 'AKAM', '4704.T', '3692.T', '4493.T', '4498.T'}


def fp(t, v):
    if v is None:
        return '―'
    if t.endswith('.T'):
        return f"¥{v:,.0f}"
    return f"${v:,.2f}"


def kabutan(t):
    if t.endswith('.T'):
        code = t.replace('.T', '')
        return f'<a class="kbtn" href="https://kabutan.jp/stock/?code={code}" target="_blank" rel="noopener">株探 ↗</a>'
    return f'<a class="kbtn" href="https://us.kabutan.jp/stocks/{t}" target="_blank" rel="noopener">株探（米国版）↗</a>'

def pct_from(close, target):
    return round((target / close - 1) * 100, 1)


def dev_chip(label, v):
    if v is None:
        return f'<span class="dchip">{label} ―</span>'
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
    avg = (d['dev75'] + d['dev200']) / 2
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
             f'<div class="glabel" style="color:{col}">{lab}（乖離平均 {avg:+.1f}%）</div>')
    return avg, lab, gauge


def dip_lines(t, d):
    close = d['close']
    if t == '4493.T':
        return ('<b>¥1,930〜1,950</b>（200日線付近・ファンド登録ライン、現在比 −7.6%）',
                '<b>¥1,690〜1,730</b>（11月安値圏、現在比 −18%前後）')
    z1v = d['ma75']
    z1 = f"<b>{fp(t, z1v)}</b>（75日線、現在比 {pct_from(close, z1v):+.1f}%）"
    if d['dev75'] < 3:
        z1 = f"<b>現在水準〜{fp(t, d['ma200'])}</b>（すでに75日線付近〜下。200日線が次の目安）"
    if t == 'AKAM':
        z2 = '<b>$82.70〜77.40</b>（ファンド登録ライン、現在比 −24〜−29%）'
    elif d['dev200'] >= 3:
        z2v = d['ma200']
        z2 = f"<b>{fp(t, z2v)}</b>（200日線、現在比 {pct_from(close, z2v):+.1f}%）"
    else:
        z2v = d['low3m']
        z2 = f"<b>{fp(t, z2v)}</b>（直近3か月安値、現在比 {pct_from(close, z2v):+.1f}%）"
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
    if ticker == '4493.T':
        badge += ' <span class="badge bg-green">買いライン設定済み</span>'
    if not d:
        return (f'<div class="company"><div class="chead"><span class="cname">{name}</span></div>'
                f'<div class="cpoint">{point}</div></div>')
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


def cat(num, title, tailwind, us_cards, jp_cards, extra=''):
    us = ''.join(us_cards) if us_cards else '<div class="none">米国は該当なし／未掲載</div>'
    jp = ''.join(jp_cards) if jp_cards else '<div class="none">日本は該当なし（空白地帯）</div>'
    return f'''<div class="card">
<h2>{num} {title}</h2>
<div class="tailwind">追い風：{tailwind}</div>
<div class="cols"><div class="col"><h3>🇺🇸 米国</h3>{us}</div><div class="col"><h3>🇯🇵 日本</h3>{jp}</div></div>
{extra}
</div>'''


cats = []
cats.append(cat('①', 'エンドポイント／XDR', 'AIで攻撃が自動化・高速化 → 端末側の自律防御の価値が上がる',
    [card('CrowdStrike', 'CRWD', 'NASDAQ', '業界の本命。AIネイティブなFalcon基盤でシェア首位'),
     card('SentinelOne', 'S', 'NYSE', 'AIで自律的に防御する2番手。相対的に割安とされる局面が多い')],
    [card('トレンドマイクロ', '4704.T', '東証プライム', '国内最大手で海外売上も大きい。AIに置き換えられる懸念で売られた局面もある'),
     card('FFRIセキュリティ', '3692.T', '東証グロース', '純国産EDR「yarai」。防衛・官公庁向けが柱。この中では移動平均線からの乖離が小さめ')]))

cats.append(cat('②', 'ネットワーク／SASE・ゼロトラスト', '侵入の入口がVPNやIDに集中 → VPN置き換えと統合基盤（プラットフォーム化）が進む',
    [card('Palo Alto Networks', 'PANW', 'NASDAQ', '総合型の最大手。CyberArk買収でID管理と証明書管理（Venafi）も傘下に'),
     card('Zscaler', 'ZS', 'NASDAQ', 'VPNを置き換えるゼロトラストの代表格。※現在はCrowdStrikeによる買収条件で株価が連動する局面'),
     card('Fortinet', 'FTNT', 'NASDAQ', '中堅・中小企業に強く、利益率が高い。自社ASICが強み'),
     card('Netskope', 'NTSK', 'NASDAQ', 'クラウド経由のセキュリティ（SSE）。2025年上場。200日線から+154%と、このリストで最も乖離が大きい')],
    []))

cats.append(cat('③', 'ID管理', '入口がIDに集中＋AIエージェントのID管理という新需要',
    [card('Okta', 'OKTA', 'NASDAQ', 'ID管理の大手。AIエージェントのID管理も追い風'),
     card('SailPoint', 'SAIL', 'NASDAQ', '社員の権限管理（IGA）。2025年に再上場')],
    [card('HENNGE', '4475.T', '東証プライム', 'クラウドID管理「HENNGE One」。解約率が低い継続課金型。75日線から+51%、200日線から+111%と急騰の反動待ち'),
     card('ソリトンシステムズ', '3040.T', '東証プライム', '認証とネットワークセキュリティ。国産ベンダー')]))

cats.append(cat('④', 'Web防御（WAF）・クラウド', 'Webサービスやクラウドへの攻撃が増え、アプリ層の防御が必須に',
    [card('Cloudflare', 'NET', 'NYSE', 'Web防御・通信網・証明書の自動化をまとめて提供'),
     card('Akamai', 'AKAM', 'NASDAQ', 'Web防御とDDoS対策。このリストで唯一200日線を下回っており、テクニカルには最も「割安」寄り')],
    [card('サイバーセキュリティクラウド', '4493.T', '東証グロース', 'WAFの国内大手（攻撃遮断くん／WafCharm）。75日線・25日線を下回る数少ない銘柄。買いライン作り直し済み')]))

cats.append(cat('⑤', 'バックアップ・データ保護', 'ランサムウェア被害の長期化・高額化 → 「侵入前提で復旧できるか」が経営課題に',
    [card('Rubrik', 'RBRK', 'NYSE', 'ランサムウェアからの復旧に特化したデータ保護'),
     card('Varonis', 'VRNS', 'NASDAQ', '機密データの監視・分類（DSPM）。75日線乖離+4.7%と押し目に最も近い部類')],
    [],
    '<p class="note">日本側は専業が見当たらない「空白地帯」。国内ではバックアップ大手やSIerの一部門が担う構造で、専業の上場プレイヤーが出てくれば希少性が高い。</p>'))

cats.append(cat('⑥', '脆弱性管理', '脆弱性の急増が直接の追い風。一方でスキャンの自動化が進むとAIに置き換えられるリスクもある',
    [card('Tenable', 'TENB', 'NASDAQ', '脆弱性管理の代表格（Nessus）'),
     card('Qualys', 'QLYS', 'NASDAQ', 'クラウド型の脆弱性管理・コンプライアンス。利益率が高い'),
     card('Rapid7', 'RPD', 'NASDAQ', '脆弱性管理＋検知対応（MDR）。200日線から+85%と乖離大')],
    []))

cats.append(cat('⑦', '監視（SOC・ログ）', 'ランサムウェアの長期化 → 24時間監視とログ保全の需要。中小企業向けはSCS評価制度も追い風',
    [],
    [card('網屋', '4258.T', '東証グロース', 'ログ監視（ALog）と内部不正対策'),
     card('セキュアヴェイル', '3042.T', '東証グロース', '監視サービス（SOC）。小型株で値動きが極端に荒い（3か月+138%の後、1か月-28%。すでに25日線を割っている）')]))

cats.append(cat('⑧', '証明書・認証・暗号', 'TLS証明書の有効期間短縮（398日→47日へ段階移行）と、耐量子暗号（PQC）移行の二重の追い風',
    [card('Palo Alto Networks（Venafi）', 'PANW', 'NASDAQ', '②と重複。CyberArk傘下のVenafiが証明書ライフサイクル管理（CLM）の最大手'),
     card('Cloudflare', 'NET', 'NYSE', '④と重複。証明書の自動更新を基盤サービスとして提供')],
    [card('GMOグローバルサインHD', '3788.T', '東証プライム', '証明書の短縮と耐量子暗号の二重の追い風。※ファンド監視中のGMOインターネットグループ（9449）とは別会社（グループ会社）'),
     card('サイバートラスト', '4498.T', '東証グロース', '電子認証とLinux。11期連続の増収増益。75日線から+40%と走った後'),
     card('ZenmuTech', '338A.T', '東証グロース', '秘密分散技術でデータを「無意味化」して保護する')]))

cats.append(cat('⑨', '国策・防衛／大手SI', '能動的サイバー防御の法制化と、政府のSCS評価制度（セキュリティ対策評価制度）が国産・大手に追い風',
    [],
    [card('NEC', '6701.T', '東証プライム', '防衛やサイバーの国家案件'),
     card('日鉄ソリューションズ', '2327.T', '東証プライム', '大企業向けのセキュリティ運用。乖離が小さく値動きが穏やか'),
     card('テクマトリックス', '3762.T', '東証プライム', '海外製品の販売代理＋医療IT')]))

cats.append(cat('総合', 'プラットフォーム／その他', '守りが堅い総合型。セキュリティ単体の伸びは専業より緩やか',
    [card('Microsoft', 'MSFT', 'NASDAQ', 'セキュリティ売上は巨大だが全体の一部。唯一75日線を大きく下回り、200日線（$447）の攻防。テクニカル割安度ではリスト最上位'),
     card('Check Point', 'CHKP', 'NASDAQ', '老舗ファイアウォール。堅実な収益性')],
    [card('デジタルアーツ', '2326.T', '東証プライム', '【メール・Web】Webとメールのフィルタリング。官公庁と学校に強い'),
     card('サイバーソリューションズ', '436A.T', '東証グロース', '【メール】メールセキュリティ専業。25日線乖離+2.3%と線に近い'),
     card('インテリジェントウェイブ', '4847.T', '東証プライム', '【決済系】大日本印刷の傘下で、カード決済と不正検知')]))

NAMES = {
    'CRWD': 'CrowdStrike', 'S': 'SentinelOne', 'PANW': 'Palo Alto', 'ZS': 'Zscaler', 'FTNT': 'Fortinet',
    'NTSK': 'Netskope', 'OKTA': 'Okta', 'SAIL': 'SailPoint', 'NET': 'Cloudflare', 'AKAM': 'Akamai',
    'RBRK': 'Rubrik', 'VRNS': 'Varonis', 'TENB': 'Tenable', 'QLYS': 'Qualys', 'RPD': 'Rapid7',
    'MSFT': 'Microsoft', 'CHKP': 'Check Point', '4704.T': 'トレンドマイクロ', '3692.T': 'FFRI',
    '4475.T': 'HENNGE', '3040.T': 'ソリトン', '4493.T': 'サイバーセキュリティクラウド', '4258.T': '網屋',
    '3042.T': 'セキュアヴェイル', '3788.T': 'GMOグローバルサインHD', '4498.T': 'サイバートラスト',
    '338A.T': 'ZenmuTech', '2326.T': 'デジタルアーツ', '436A.T': 'サイバーソリューションズ',
    '6701.T': 'NEC', '2327.T': '日鉄ソリューションズ', '3762.T': 'テクマトリックス', '4847.T': 'インテリジェントウェイブ',
}
rows = []
for t, d in F.items():
    if not d:
        continue
    avg, lab, _ = cheapness(d)
    z1, _ = dip_lines(t, d)
    rows.append((avg, t, d, lab, z1))
rows.sort(key=lambda x: x[0])
rank_rows = ''
for i, (avg, t, d, lab, z1) in enumerate(rows, 1):
    rank_rows += (f'<tr><td>{i}</td><td><b>{NAMES[t]}</b> <span class="tick">{t.replace(".T", "")}</span></td>'
                  f'<td>{fp(t, d["close"])}</td><td>{d["dev75"]:+.1f}%</td><td>{d["dev200"]:+.1f}%</td>'
                  f'<td>{lab}</td><td>{z1}</td></tr>')

html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>サイバーセキュリティ 日米ランドスケープ｜追い風×カテゴリ×銘柄別 乖離・押し目ライン（2026-12-06）</title>
<style>
  body {{ font-family: "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif; margin: 0; background: #f6f7fb; color: #1f2430; }}
  .wrap {{ max-width: 920px; margin: 0 auto; padding: 20px 16px 48px; }}
  h1 {{ font-size: 24px; margin: 10px 0 4px; line-height: 1.4; }}
  .sub {{ color: #6b7280; font-size: 13px; margin-bottom: 18px; line-height: 1.6; }}
  .hero {{ width: 100%; border-radius: 16px; box-shadow: 0 4px 18px rgba(0,0,0,.18); }}
  .wide {{ width: 100%; border-radius: 12px; margin: 10px 0 4px; }}
  .card {{ background: #fff; border-radius: 16px; padding: 18px; margin: 16px 0; box-shadow: 0 2px 10px rgba(0,0,0,.06); }}
  .card h2 {{ font-size: 19px; margin: 0 0 6px; }}
  .card h3 {{ font-size: 14.5px; margin: 8px 0 8px; }}
  .tailwind {{ font-size: 13px; color: #374151; background: #fffbeb; border: 1px solid #fde68a; border-radius: 8px; padding: 7px 10px; margin-bottom: 12px; line-height: 1.6; }}
  .cols {{ display: flex; flex-wrap: wrap; gap: 14px; }}
  .col {{ flex: 1 1 380px; }}
  .company {{ border: 1px solid #e5e7eb; border-radius: 12px; padding: 12px; margin-bottom: 12px; background: #fff; }}
  .chead {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
  .cname {{ font-weight: 700; font-size: 15px; }}
  .tick {{ font-size: 11.5px; font-weight: 700; color: #2563eb; background: #eff6ff; border-radius: 6px; padding: 1px 7px; }}
  .mkt {{ font-size: 11px; color: #6b7280; }}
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
  .kbtn {{ font-size: 11.5px; font-weight: 700; color: #047857; background: #ecfdf5; border: 1px solid #a7f3d0; border-radius: 6px; padding: 1px 7px; text-decoration: none; }}
  .badge {{ display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; color: #fff; }}
  .bg-blue {{ background: #2563eb; }} .bg-green {{ background: #16a34a; }}
  table {{ border-collapse: collapse; width: 100%; font-size: 12.8px; margin: 8px 0; }}
  th, td {{ border: 1px solid #e5e7eb; padding: 6px 8px; text-align: left; }}
  th {{ background: #f3f4f6; }}
  .twrap {{ overflow-x: auto; }}
  .flow {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0; }}
  .flow .box {{ flex: 1 1 250px; border-radius: 12px; padding: 10px 12px; font-size: 13px; line-height: 1.65; background: #f9fafb; border: 1px solid #e5e7eb; }}
  .note {{ font-size: 12.5px; color: #6b7280; line-height: 1.7; }}
  .verdict {{ border-left: 5px solid #2563eb; background: #eff6ff; padding: 12px 14px; border-radius: 0 10px 10px 0; font-size: 14.5px; line-height: 1.8; }}
  .warn {{ border-left: 5px solid #dc2626; background: #fef2f2; padding: 12px 14px; border-radius: 0 10px 10px 0; font-size: 14px; line-height: 1.8; }}
  .src {{ font-size: 12.5px; line-height: 1.9; }}
  .src a {{ color: #2563eb; }}
</style>
</head>
<body>
<div class="wrap">
<h1>🛡️ サイバーセキュリティ 日米ランドスケープ<br>― 追い風 × カテゴリ × 銘柄別の乖離・押し目ライン</h1>
<div class="sub">2026年12月6日作成（v2：銘柄別チャート・移動平均線乖離・割安度・推奨押し目ライン・株探リンクを追加）／ 分類と各社のポイントはユーザー調査リストに基づく。株価・移動平均線は2026年12月4日終値までのYahoo Finance日次データ（1年分）から算出。<b>バリュエーション（PER等）は未検証</b>。ここでの「割安度」はファンダメンタルズではなく、移動平均線からの乖離で測ったテクニカルな位置づけ。<span class="badge bg-blue">ファンド監視中</span> は小林ファンドのウォッチリスト登録済み。</div>

<div class="card">
<h2>🗺️ 追い風 → カテゴリの対応</h2>
<div class="flow">
  <div class="box"><b>AIで攻撃が自動化・高速化</b><br>→ ①エンドポイント／XDR、⑥脆弱性管理</div>
  <div class="box"><b>侵入の入口がVPN・IDに集中</b><br>→ ②ネットワーク／SASE、③ID管理</div>
  <div class="box"><b>Web・クラウドへの攻撃</b><br>→ ④Web防御（WAF）・クラウド</div>
  <div class="box"><b>ランサムウェアの長期化・高額化</b><br>→ ⑤バックアップ・データ保護、⑦監視（SOC・ログ）</div>
  <div class="box"><b>証明書の短縮・耐量子暗号</b><br>→ ⑧証明書・認証・暗号</div>
  <div class="box"><b>能動的サイバー防御・SCS評価制度</b><br>→ ⑨国策・防衛、中小企業向けサービス</div>
</div>
<div class="verdict"><b>ごまの所見</b>：乖離で見るとセクターの過熱ぶりがはっきりする。33銘柄中18銘柄が75日線から+20%以上にあり、Netskopeは200日線から+154%、HENNGEは+111%。逆に<b>押し目らしい位置にいるのは Microsoft（75日線−11.8%、200日線の攻防）、サイバーセキュリティクラウド（75日線−9.5%）、Akamai（200日線−2.4%）、Varonis（75日線+4.7%）</b>くらい。つまりこのマップの実用的な読み方は「テーマの地図」＋「各銘柄が押し目まであと何%か」の二段構えで、ラインに着くまでは眺めるだけ、が基本姿勢になる。</div>
</div>

<div class="card">
<h2>📊 押し目に近い順ランキング（全33銘柄）</h2>
<p class="note">75日線・200日線からの乖離平均が小さい順。上位ほど「すでに押し目圏／ラインが近い」。推奨押し目ラインの第1ラインのみ抜粋（詳細は各カード）。</p>
<div class="twrap"><table>
<tr><th>#</th><th>銘柄</th><th>現在値</th><th>75日線乖離</th><th>200日線乖離</th><th>割安度（テクニカル）</th><th>推奨押し目 第1ライン</th></tr>
{rank_rows}
</table></div>
</div>

{''.join(cats)}

<div class="card">
<h2>🔥 今のテーマで特に追い風が強いところ</h2>
<table>
<tr><th>テーマ</th><th>米国</th><th>日本</th></tr>
<tr><td>AIで自律的に守る</td><td>CrowdStrike、SentinelOne</td><td>トレンドマイクロ</td></tr>
<tr><td>入口の守り（VPN→ゼロトラスト）</td><td>Zscaler、Palo Alto Networks</td><td>HENNGE</td></tr>
<tr><td>被害からの復旧</td><td>Rubrik</td><td>該当する専業がない（空白地帯）</td></tr>
<tr><td>証明書・耐量子暗号</td><td>Palo Alto（Venafi）、Cloudflare</td><td>GMOグローバルサインHD、サイバートラスト</td></tr>
<tr><td>中小企業とSCS評価制度</td><td>Fortinet</td><td>サイバーセキュリティクラウド、網屋</td></tr>
</table>
<div class="warn"><b>注意書き</b>：①元の調査リストにある「CrowdStrikeの予想PER 171倍」は未検証。171倍はGAAP実績ベースの可能性が高く、ファンドで使うNon-GAAP予想PER（約60倍前後）とは基準が別物なので混同しないこと。②推奨押し目ラインは移動平均線（第1ライン=75日線、第2ライン=200日線または直近安値）に基づく機械的な目安で、業績の裏づけは別途必要。ラインに触れたら自動で買いではなく、反発確認と組み合わせる前提。③ZscalerはCrowdStrikeによる買収が進行中で、株価は買収条件に連動する局面。④サイバーセキュリティクラウドの第1ライン ¥1,930〜1,950 は200日線（¥1,945）付近で、ファンドに登録済みのライン（当初「75日線」と記録したが算出ミスのため訂正済み。正しい75日線は¥2,312）。</div>
</div>

<div class="card">
<h2>🔗 出典・データ</h2>
<p class="src">
・分類・追い風・各社のポイント：ユーザー調査リスト（2026-12-06共有）<br>
・株価・移動平均線（25/75/200日）・乖離率・直近安値：Yahoo Finance 日次データ（2026-12-04終値まで1年分）から算出<br>
・関連ページ：<a href="https://kobayashi-kei.github.io/html-repo/us-cybersecurity-analysis.html">米国サイバーセキュリティ銘柄分析</a>／<a href="https://kobayashi-kei.github.io/html-repo/watchlist-overview-2026-12-06.html">ウォッチリスト全銘柄の状況</a>
</p>
<p class="note">本ページは調べる候補の整理を目的としたもので、売買の推奨ではありません。</p>
</div>

</div>
</body>
</html>'''

open('/home/hatch/workspace/html-repo/cybersecurity-landscape-2026-12-06.html', 'w').write(html)
print('written', len(html))
