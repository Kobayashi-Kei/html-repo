#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""サイバーセキュリティ 日米ランドスケープ可視化。分類・ポイントはユーザー調査リスト（2026-12-06）、株価は Yahoo 2026-12-04終値。"""
import json

P = json.load(open('/tmp/sec_prices.json'))
WATCH = {'CRWD', 'PANW', 'ZS', 'NET', 'AKAM', '4704.T', '3692.T', '4493.T', '4498.T'}

def fmt_price(t, v):
    if t.endswith('.T'):
        return f"¥{v:,.0f}"
    return f"${v:,.2f}"

def ret_html(v):
	if v is None: return '<span class="na">―</span>'
	cls = 'up' if v >= 0 else 'down'
	arrow = '▲' if v >= 0 else '▼'
	return f'<span class="{cls}">{arrow} {abs(v):.1f}%</span>'

def heat(v):
	if v is None: return ''
	if v >= 60: return 'background:#dcfce7;'
	if v >= 30: return 'background:#f0fdf4;'
	if v >= 0: return 'background:#f9fafb;'
	return 'background:#fef2f2;'

def card(name, ticker, market, point, note=None):
	d = P.get(ticker)
	badge = ''
	if ticker in WATCH:
		badge = '<span class="badge bg-blue">ファンド監視中</span>'
	if ticker == '4493.T':
		badge += ' <span class="badge bg-green">買いライン設定済み</span>'
	if d:
		price = fmt_price(ticker, d['close'])
		r1, r3 = ret_html(d['r1m']), ret_html(d['r3m'])
		style = heat(d['r3m'])
	else:
		price, r1, r3 = '―', '―', '―'
		style = ''
	n = f'<div class="cnote">{note}</div>' if note else ''
	return f'''<div class="company" style="{style}">
	<div class="chead"><span class="cname">{name}</span><span class="tick">{ticker.replace('.T','')}</span><span class="mkt">{market}</span>{badge}</div>
	<div class="cpoint">{point}</div>
	<div class="cprice">株価 {price} ／ 1か月 {r1} ／ 3か月 {r3}</div>{n}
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
card('FFRIセキュリティ', '3692.T', '東証グロース', '純国産EDR「yarai」。防衛・官公庁向けが柱')]))

cats.append(cat('②', 'ネットワーク／SASE・ゼロトラスト', '侵入の入口がVPNやIDに集中 → VPN置き換えと統合基盤（プラットフォーム化）が進む',
[card('Palo Alto Networks', 'PANW', 'NASDAQ', '総合型の最大手。CyberArk買収でID管理と証明書管理（Venafi）も傘下に'),
card('Zscaler', 'ZS', 'NASDAQ', 'VPNを置き換えるゼロトラストの代表格。※現在はCrowdStrikeによる買収条件で株価が連動する局面'),
card('Fortinet', 'FTNT', 'NASDAQ', '中堅・中小企業に強く、利益率が高い。自社ASICが強み'),
card('Netskope', 'NTSK', 'NASDAQ', 'クラウド経由のセキュリティ（SSE）。2025年上場。3か月で+165%と急騰しており過熱感は強い')],
[]))

cats.append(cat('③', 'ID管理', '入口がIDに集中＋AIエージェントのID管理という新需要',
[card('Okta', 'OKTA', 'NASDAQ', 'ID管理の大手。AIエージェントのID管理も追い風'),
card('SailPoint', 'SAIL', 'NASDAQ', '社員の権限管理（IGA）。2025年に再上場')],
[card('HENNGE', '4475.T', '東証プライム', 'クラウドID管理「HENNGE One」。解約率が低い継続課金型。直近1か月で+63%と急騰'),
card('ソリトンシステムズ', '3040.T', '東証プライム', '認証とネットワークセキュリティ。国産ベンダー')]))

cats.append(cat('④', 'Web防御（WAF）・クラウド', 'Webサービスやクラウドへの攻撃が増え、アプリ層の防御が必須に',
[card('Cloudflare', 'NET', 'NYSE', 'Web防御・通信網・証明書の自動化をまとめて提供'),
card('Akamai', 'AKAM', 'NASDAQ', 'Web防御とDDoS対策。相対的にPERが低めとされる')],
[card('サイバーセキュリティクラウド', '4493.T', '東証グロース', 'WAFの国内大手（攻撃遮断くん／WafCharm）。情報漏えい第二報で範囲は限定と確認。買いライン作り直し済み（1段目 ¥1,930〜1,950）')]))

cats.append(cat('⑤', 'バックアップ・データ保護', 'ランサムウェア被害の長期化・高額化 → 「侵入前提で復旧できるか」が経営課題に',
[card('Rubrik', 'RBRK', 'NYSE', 'ランサムウェアからの復旧に特化したデータ保護'),
card('Varonis', 'VRNS', 'NASDAQ', '機密データの監視・分類（DSPM）')],
[],
'<p class="note">日本側は専業が見当たらない「空白地帯」。国内ではバックアップ大手やSIerの一部門が担う構造で、専業の上場プレイヤーが出てくれば希少性が高い。</p>'))

cats.append(cat('⑥', '脆弱性管理', '脆弱性の急増が直接の追い風。一方でスキャンの自動化が進むとAIに置き換えられるリスクもある',
[card('Tenable', 'TENB', 'NASDAQ', '脆弱性管理の代表格（Nessus）'),
card('Qualys', 'QLYS', 'NASDAQ', 'クラウド型の脆弱性管理・コンプライアンス。利益率が高い'),
card('Rapid7', 'RPD', 'NASDAQ', '脆弱性管理＋検知対応（MDR）')],
[]))

cats.append(cat('⑦', '監視（SOC・ログ）', 'ランサムウェアの長期化 → 24時間監視とログ保全の需要。中小企業向けはSCS評価制度も追い風',
[],
[card('網屋', '4258.T', '東証グロース', 'ログ監視（ALog）と内部不正対策'),
card('セキュアヴェイル', '3042.T', '東証グロース', '監視サービス（SOC）。小型株で値動きが極端に荒い（3か月+138%の後、1か月-28%）')]))

cats.append(cat('⑧', '証明書・認証・暗号', 'TLS証明書の有効期間短縮（398日→47日へ段階移行）と、耐量子暗号（PQC）移行の二重の追い風',
[card('Palo Alto Networks（Venafi）', 'PANW', 'NASDAQ', '②と重複。CyberArk傘下のVenafiが証明書ライフサイクル管理（CLM）の最大手'),
card('Cloudflare', 'NET', 'NYSE', '④と重複。証明書の自動更新を基盤サービスとして提供')],
[card('GMOグローバルサインHD', '3788.T', '東証プライム', '証明書の短縮と耐量子暗号の二重の追い風。※ファンド監視中のGMOインターネットグループ（9449）とは別会社（グループ会社）'),
card('サイバートラスト', '4498.T', '東証グロース', '電子認証とLinux。11期連続の増収増益'),
card('ZenmuTech', '338A.T', '東証グロース', '秘密分散技術でデータを「無意味化」して保護する')]))

cats.append(cat('⑨', '国策・防衛／大手SI', '能動的サイバー防御の法制化と、政府のSCS評価制度（セキュリティ対策評価制度）が国産・大手に追い風',
[],
[card('NEC', '6701.T', '東証プライム', '防衛やサイバーの国家案件'),
card('日鉄ソリューションズ', '2327.T', '東証プライム', '大企業向けのセキュリティ運用'),
card('テクマトリックス', '3762.T', '東証プライム', '海外製品の販売代理＋医療IT')]))

cats.append(cat('総合', 'プラットフォーム／その他', '守りが堅い総合型。セキュリティ単体の伸びは専業より緩やか',
[card('Microsoft', 'MSFT', 'NASDAQ', 'セキュリティ売上は巨大だが全体の一部。直近は軟調（1か月-19%）で、このリストで唯一の明確な下げ'),
card('Check Point', 'CHKP', 'NASDAQ', '老舗ファイアウォール。堅実な収益性')],
[card('デジタルアーツ', '2326.T', '東証プライム', 'Webとメールのフィルタリング。官公庁と学校に強い'),
card('サイバーソリューションズ', '436A.T', '東証グロース', 'メールセキュリティ専業'),
card('インテリジェントウェイブ', '4847.T', '東証プライム', '大日本印刷の傘下で、カード決済と不正検知')]))

html = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>サイバーセキュリティ 日米ランドスケープ｜追い風×カテゴリ×代表銘柄（2026-12-06）</title>
<style>
body {{ font-family: "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif; margin: 0; background: #f6f7fb; color: #1f2430;}}
.wrap {{ max-width: 920px; margin: 0 auto; padding: 20px 16px 48px;}}
h1 {{ font-size: 24px; margin: 8px 0 4px; line-height: 1.4;}}
.sub {{ color: #6b7280; font-size: 13px; margin-bottom: 18px; line-height: 1.6;}}
.card {{ background: #fff; border-radius: 16px; padding: 18px; margin: 16px 0; box-shadow: 0 2px 10px rgba(0,0,0,.06);}}
.card h2 {{ font-size: 19px; margin: 0 0 6px;}}
.card h3 {{ font-size: 14.5px; margin: 8px 0 8px;}}
.tailwind {{ font-size: 13px; color: #374151; background: #fffbeb; border: 1px solid #fde68a; border-radius: 8px; padding: 7px 10px; margin-bottom: 12px; line-height: 1.6;}}
.cols {{ display: flex; flex-wrap: wrap; gap: 14px;}}
.col {{ flex: 1 1 380px;}}
.company {{ border: 1px solid #e5e7eb; border-radius: 12px; padding: 10px 12px; margin-bottom: 10px;}}
.chead {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center;}}
.cname {{ font-weight: 700; font-size: 15px;}}
.tick {{ font-size: 11.5px; font-weight: 700; color: #2563eb; background: #eff6ff; border-radius: 6px; padding: 1px 7px;}}
.mkt {{ font-size: 11px; color: #6b7280;}}
.cpoint {{ font-size: 13.5px; line-height: 1.7; margin-top: 5px;}}
.cprice {{ font-size: 12.5px; color: #374151; margin-top: 5px;}}
.cnote {{ font-size: 12px; color: #6b7280; margin-top: 3px;}}
.none {{ font-size: 13px; color: #9ca3af; border: 1px dashed #d1d5db; border-radius: 12px; padding: 12px;}}
.up {{ color: #16a34a; font-weight: 700;}}
.down {{ color: #dc2626; font-weight: 700;}}
.badge {{ display: inline-block; padding: 2px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; color: #fff;}}
.bg-blue {{ background: #2563eb;}}.bg-green {{ background: #16a34a;}}.bg-amber {{ background: #d97706;}}
table {{ border-collapse: collapse; width: 100%; font-size: 13.5px; margin: 8px 0;}}
th, td {{ border: 1px solid #e5e7eb; padding: 7px 9px; text-align: left;}}
th {{ background: #f3f4f6;}}
.flow {{ display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0;}}
.flow.box {{ flex: 1 1 250px; border-radius: 12px; padding: 10px 12px; font-size: 13px; line-height: 1.65; background: #f9fafb; border: 1px solid #e5e7eb;}}
.legend {{ font-size: 12px; color: #6b7280; margin-top: 6px; line-height: 1.6;}}
.note {{ font-size: 12.5px; color: #6b7280; line-height: 1.7;}}
.verdict {{ border-left: 5px solid #2563eb; background: #eff6ff; padding: 12px 14px; border-radius: 0 10px 10px 0; font-size: 14.5px; line-height: 1.8;}}
.warn {{ border-left: 5px solid #dc2626; background: #fef2f2; padding: 12px 14px; border-radius: 0 10px 10px 0; font-size: 14px; line-height: 1.8;}}
ul {{ margin: 6px 0; padding-left: 20px; line-height: 1.85; font-size: 14px;}}
.src {{ font-size: 12.5px; line-height: 1.9;}}
.src a {{ color: #2563eb;}}
</style>
</head>
<body>
<div class="wrap">
<h1>🛡️ サイバーセキュリティ 日米ランドスケープ<br>― 追い風 × カテゴリ × 代表銘柄マップ</h1>
<div class="sub">2026年12月6日作成 ／ 分類と各社のポイントはユーザー調査リストに基づく。株価・騰落率は2026年12月4日終値（Yahoo Finance日次）で付加。<b>バリュエーションは未検証</b>（調査リスト自体が「今回は確認していない」と明記）。<span class="badge bg-blue">ファンド監視中</span> は小林ファンドのウォッチリスト登録済みの銘柄。</div>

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
<div class="verdict"><b>ごまの所見</b>：セクター全体のモメンタムが極端に強い。掲載33銘柄の3か月騰落率の中央値は約 <b>+38%</b> で、Netskope（+165%）、セキュアヴェイル（+138%）、ZenmuTech（+87%）のように「テーマで先に株価が走った」銘柄が多い。逆に言えば、このマップは“買うリスト”ではなく“押し目が来たときにどこを見るか”の地図として使うのが正解。ファンドの既存カバーは ①CRWD ②PANW・ZS ④NET・AKAM・CSC ⑧サイバートラスト＋トレンドマイクロ・FFRI と厚く、<b>手薄なのは ③ID管理（Okta／SailPoint／HENNGE）、⑤データ保護（Rubrik）、⑥脆弱性管理</b>。</div>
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
<div class="warn"><b>注意書き（検証メモ）</b>：元の調査リストにある「CrowdStrikeの予想PER 171倍」という記述は未検証です。171倍はGAAP実績ベースの可能性が高く、小林ファンドで使ってきたNon-GAAP予想PER（約60倍前後）とは基準が別物なので、混同しないこと。バリュエーションを根拠に判断する前に、各社の決算で個別に確認が必要。また Zscaler は CrowdStrike による買収が進行中で、株価は買収条件（CRWD株との連動）に支配される局面にある点も、②の代表として見る際の注意点。</div>
</div>

<div class="card">
<h2>🔗 出典・データ</h2>
<p class="src">
・分類・追い風・各社のポイント：ユーザー調査リスト（2026-12-06共有）<br>
・株価・1か月／3か月騰落率：Yahoo Finance 日次データ（2026-12-04終値）から算出<br>
・関連する既存ページ：<a href="https://kobayashi-kei.github.io/html-repo/us-cybersecurity-analysis.html">米国サイバーセキュリティ銘柄分析</a>／<a href="https://kobayashi-kei.github.io/html-repo/watchlist-overview-2026-12-06.html">ウォッチリスト全銘柄の状況</a>
</p>
<p class="note">本ページは調べる候補の整理を目的としたもので、売買の推奨ではありません。</p>
</div>

</div>
</body>
</html>'''

open('/home/hatch/workspace/html-repo/cybersecurity-landscape-2026-12-06.html', 'w').write(html)
print('written', len(html))
