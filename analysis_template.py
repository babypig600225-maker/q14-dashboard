"""Q14 不良根因分析 — 獨立的第二個 App 用的頁面模板。

讀取與原本「Q14 產品品質儀表板」完全相同的 data.json(只讀),
不修改原本 App 的任何檔案。不良率一律採用公司 Excel 的定義:
    不良率 = 不良數 ÷ (完工量 + 不良數)
"""
import json

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Q14 不良根因分析</title>
<style>
  :root {
    --surface-1: #fcfcfb;
    --page-plane: #f9f9f7;
    --text-primary: #0b0b0b;
    --text-secondary: #52514e;
    --text-muted: #898781;
    --gridline: #e1e0d9;
    --baseline: #c3c2b7;
    --border: rgba(11,11,11,0.10);
    --series-1: #2a78d6;
    --series-1-wash: rgba(42,120,214,0.10);
    --good: #0ca30c;
    --critical: #d03b3b;
    --success-text: #006300;
    --heat-0: #eef4fc; --heat-0-ink: #52514e;
    --heat-1: #cfe1f7; --heat-1-ink: #0b0b0b;
    --heat-2: #92bcec; --heat-2-ink: #0b0b0b;
    --heat-3: #4a8fdf; --heat-3-ink: #ffffff;
    --heat-4: #1d5fae; --heat-4-ink: #ffffff;
    --tip-bg: #0b0b0b; --tip-ink: #ffffff;
    color-scheme: light;
  }
  :root[data-theme="dark"] {
    --surface-1: #1a1a19;
    --page-plane: #0d0d0d;
    --text-primary: #ffffff;
    --text-secondary: #c3c2b7;
    --text-muted: #898781;
    --gridline: #2c2c2a;
    --baseline: #383835;
    --border: rgba(255,255,255,0.10);
    --series-1: #3987e5;
    --series-1-wash: rgba(57,135,229,0.14);
    --good: #0ca30c;
    --critical: #e66767;
    --success-text: #0ca30c;
    --heat-0: #1e2329; --heat-0-ink: #c3c2b7;
    --heat-1: #1f3550; --heat-1-ink: #ffffff;
    --heat-2: #24538a; --heat-2-ink: #ffffff;
    --heat-3: #3f82d6; --heat-3-ink: #ffffff;
    --heat-4: #8fbdf3; --heat-4-ink: #0b0b0b;
    --tip-bg: #ffffff; --tip-ink: #0b0b0b;
    color-scheme: dark;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: system-ui, -apple-system, "Segoe UI", "PingFang TC", "Microsoft JhengHei", sans-serif;
    background: var(--page-plane); color: var(--text-primary); line-height: 1.5;
  }
  .wrap { max-width: 1180px; margin: 0 auto; padding: 28px 20px 64px; }
  header.top { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; margin-bottom: 22px; flex-wrap: wrap; }
  h1 { font-size: 21px; font-weight: 650; margin: 0 0 4px; }
  .subtitle { font-size: 13px; color: var(--text-secondary); margin: 0; }
  .theme-toggle {
    border: 1px solid var(--border); background: var(--surface-1); color: var(--text-secondary);
    border-radius: 8px; padding: 7px 12px; font-size: 12.5px; cursor: pointer; font-family: inherit;
  }
  .theme-toggle:hover { color: var(--text-primary); }

  .usage-guide { border: 1px solid var(--border); border-radius: 12px; background: var(--surface-1); margin-bottom: 16px; padding: 2px 16px; }
  .usage-guide summary { cursor: pointer; font-size: 13px; font-weight: 650; color: var(--text-secondary); padding: 11px 2px; list-style: none; }
  .usage-guide summary::-webkit-details-marker { display: none; }
  .usage-guide summary::before { content: '▸ '; }
  .usage-guide[open] summary::before { content: '▾ '; }
  .usage-guide .guide-body { font-size: 12.5px; color: var(--text-secondary); line-height: 1.75; padding: 2px 2px 14px; }
  .usage-guide .guide-body p { margin: 0 0 8px; }
  .usage-guide .guide-body b { color: var(--text-primary); }

  .tabs { display: flex; gap: 4px; margin-bottom: 18px; border-bottom: 1px solid var(--border); flex-wrap: wrap; }
  .tab-btn { font-family: inherit; font-size: 13.5px; font-weight: 600; color: var(--text-secondary); background: transparent; border: none; padding: 10px 16px; cursor: pointer; border-bottom: 2px solid transparent; margin-bottom: -1px; }
  .tab-btn:hover { color: var(--text-primary); }
  .tab-btn.active { color: var(--series-1); border-bottom-color: var(--series-1); }
  .tab-badge { display: inline-block; font-size: 9.5px; font-weight: 700; color: #fff; background: var(--series-1); border-radius: 999px; padding: 1px 6px; margin-left: 5px; vertical-align: 2px; }

  .filter-row { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px; padding: 12px 16px; margin-bottom: 18px; }
  .filter-group { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .filter-group label { font-size: 12px; color: var(--text-secondary); }
  .seg { display: flex; border: 1px solid var(--border); border-radius: 8px; overflow: hidden; flex-wrap: wrap; }
  .seg button { font-family: inherit; font-size: 12.5px; padding: 6px 13px; border: none; cursor: pointer; background: var(--surface-1); color: var(--text-secondary); border-right: 1px solid var(--border); }
  .seg button:last-child { border-right: none; }
  .seg button.active { background: var(--series-1); color: #fff; }
  .card-caption { font-size: 12px; color: var(--text-muted); }
  .cat-select { font-family: inherit; font-size: 12.5px; padding: 6px 28px 6px 10px; border: 1px solid var(--border); border-radius: 8px; background: var(--surface-1); color: var(--text-primary); cursor: pointer; max-width: 100%; }

  .kpi-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 22px; }
  .stat-tile { background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px; }
  .stat-label { font-size: 12.5px; color: var(--text-secondary); margin-bottom: 8px; }
  .stat-value { font-size: 26px; font-weight: 650; letter-spacing: -0.02em; font-variant-numeric: tabular-nums; }
  .stat-sub { font-size: 12px; color: var(--text-muted); margin-top: 6px; }

  .card { background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px; padding: 18px 20px 20px; margin-bottom: 18px; }
  .card-head { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; margin-bottom: 14px; flex-wrap: wrap; }
  .card-title { font-size: 14.5px; font-weight: 650; }
  .sub-title { font-size: 13px; font-weight: 650; color: var(--text-secondary); margin: 0 0 8px; }
  .empty-note { font-size: 12.5px; color: var(--text-muted); padding: 18px 4px; text-align: center; }

  /* 本月重點 */
  .hl-row { display: flex; gap: 10px; font-size: 13px; line-height: 1.75; padding: 8px 0; border-bottom: 1px solid var(--gridline); }
  .hl-row:last-child { border-bottom: none; }
  .hl-num { width: 20px; height: 20px; margin-top: 3px; border-radius: 50%; background: var(--series-1-wash); color: var(--series-1); font-size: 11px; font-weight: 700; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
  .hl-tag { font-size: 11px; color: var(--text-muted); margin-right: 6px; }

  /* 不良集中度 */
  .two-col { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); gap: 22px; }
  .mini-stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 10px; }
  .mini-stat { border: 1px solid var(--border); border-radius: 10px; padding: 8px 10px; background: var(--page-plane); }
  .mini-stat .k { font-size: 11.5px; color: var(--text-secondary); }
  .mini-stat .v { font-size: 19px; font-weight: 650; font-variant-numeric: tabular-nums; }
  .mini-stat .s { font-size: 11px; color: var(--text-muted); }
  .chart-svg { width: 100%; height: auto; overflow: visible; display: block; }
  .ax-label { font-size: 10.5px; fill: var(--text-muted); }
  .ax-title { font-size: 11px; fill: var(--text-secondary); }
  .grid-line { stroke: var(--gridline); stroke-width: 1; }
  .hit { fill: transparent; }

  table.data-table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  table.data-table th { text-align: left; font-weight: 600; color: var(--text-secondary); font-size: 11.5px; padding: 7px 8px; border-bottom: 1px solid var(--border); white-space: nowrap; }
  table.data-table td { padding: 6px 8px; border-bottom: 1px solid var(--gridline); vertical-align: middle; }
  table.data-table .num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
  table.data-table tbody tr:hover { background: var(--series-1-wash); }
  .muted { color: var(--text-muted); }
  .mono { font-variant-numeric: tabular-nums; }
  .table-scroll { overflow-x: auto; }

  /* 料號排行 */
  .prod-row { display: grid; grid-template-columns: 22px minmax(120px, 210px) 1fr 150px 14px; gap: 10px; align-items: center; padding: 7px 6px; border-bottom: 1px solid var(--gridline); cursor: pointer; border-radius: 6px; }
  .prod-row:hover, .prod-row.open { background: var(--series-1-wash); }
  .prod-rank { font-size: 11.5px; color: var(--text-muted); text-align: right; font-variant-numeric: tabular-nums; }
  .prod-name { min-width: 0; }
  .prod-name .code { font-size: 13px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; display: block; }
  .prod-name .cat { font-size: 11px; color: var(--text-muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; display: block; }
  .prod-track { height: 14px; position: relative; }
  .prod-fill { position: absolute; left: 0; top: 1px; height: 12px; border-radius: 0 4px 4px 0; background: var(--series-1); min-width: 3px; }
  .prod-val { font-size: 12px; text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .prod-val .s { color: var(--text-muted); font-size: 11px; }
  .chev { font-size: 9px; color: var(--text-muted); }
  .chip { display: inline-block; font-size: 10.5px; font-weight: 650; padding: 0 7px; border-radius: 999px; background: var(--series-1-wash); color: var(--series-1); margin-left: 6px; vertical-align: 1px; line-height: 18px; }
  .prod-detail { padding: 10px 8px 16px 38px; border-bottom: 1px solid var(--gridline); display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; }
  .prod-detail h4 { margin: 0 0 6px; font-size: 12px; color: var(--text-secondary); font-weight: 650; }
  .strip { display: flex; gap: 3px; }
  .strip .heat-cell { flex: 1; min-width: 0; }
  .strip-labels { display: flex; gap: 3px; margin-top: 3px; }
  .strip-labels span { flex: 1; font-size: 10px; color: var(--text-muted); text-align: center; }
  .defect-chip { display: inline-block; font-size: 11.5px; border: 1px solid var(--border); border-radius: 6px; padding: 2px 7px; margin: 0 4px 4px 0; color: var(--text-secondary); }
  .defect-chip b { color: var(--text-primary); font-variant-numeric: tabular-nums; }
  .mini-list { font-size: 11.5px; color: var(--text-secondary); }
  .mini-list div { display: flex; justify-content: space-between; gap: 8px; padding: 2px 0; border-bottom: 1px dashed var(--gridline); }

  /* 熱度表 */
  .heat-cell { height: 26px; border-radius: 4px; font-size: 11px; display: flex; align-items: center; justify-content: center; font-variant-numeric: tabular-nums; font-weight: 600; }
  .heat-empty { background: transparent; color: var(--text-muted); border: 1px dashed var(--gridline); font-weight: 400; }
  .h0 { background: var(--heat-0); color: var(--heat-0-ink); }
  .h1 { background: var(--heat-1); color: var(--heat-1-ink); }
  .h2 { background: var(--heat-2); color: var(--heat-2-ink); }
  .h3 { background: var(--heat-3); color: var(--heat-3-ink); }
  .h4 { background: var(--heat-4); color: var(--heat-4-ink); }
  table.heat-table td.hc { padding: 3px 2px; min-width: 52px; }
  table.heat-table th.mh { text-align: center; }
  .legend-row { display: flex; gap: 14px; flex-wrap: wrap; margin-bottom: 12px; font-size: 12px; color: var(--text-secondary); align-items: center; }
  .legend-item { display: flex; align-items: center; gap: 6px; }
  .legend-sw { width: 22px; height: 12px; border-radius: 3px; display: inline-block; }

  /* 不良項目變化 */
  .dumb-label { font-size: 12px; fill: var(--text-primary); }
  .dumb-val { font-size: 11.5px; fill: var(--text-secondary); font-variant-numeric: tabular-nums; }
  .legend-dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }

  .link-btn { border: none; background: transparent; color: var(--series-1); font: inherit; font-weight: 650; cursor: pointer; padding: 0; text-decoration: underline; text-underline-offset: 3px; }
  .drill-row { cursor: pointer; outline: none; }
  .drill-row:hover .hit, .drill-row:focus .hit { fill: var(--series-1-wash); }
  .drill-pick { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-top: 14px; }
  .drill-head .drill-pick { margin-top: 0; }
  .drill-panel { margin-top: 18px; border: 1px solid var(--border); border-radius: 12px; padding: 16px 18px 18px; background: var(--page-plane); scroll-margin-top: 16px; }
  .drill-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; flex-wrap: wrap; }
  .drill-summary { font-size: 13px; line-height: 1.8; margin: 12px 0 14px; }
  .drill-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 22px; }
  .dbar-row { display: grid; grid-template-columns: minmax(0, 120px) 1fr 86px; gap: 8px; align-items: center; padding: 4px 0; border-bottom: 1px solid var(--gridline); }
  .dbar-name { min-width: 0; }
  .dbar-name .code { font-size: 12px; font-weight: 600; display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .dbar-name .cat { font-size: 10.5px; color: var(--text-muted); display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  footer.note { font-size: 11.5px; color: var(--text-muted); margin-top: 26px; line-height: 1.7; }

  #tip { position: fixed; pointer-events: none; z-index: 50; background: var(--tip-bg); color: var(--tip-ink); font-size: 12px; line-height: 1.55; padding: 7px 10px; border-radius: 8px; white-space: pre-line; max-width: 260px; opacity: 0; transition: opacity .08s; box-shadow: 0 4px 14px rgba(0,0,0,.18); }
  #tip.show { opacity: 1; }

  @media (max-width: 860px) {
    .kpi-row { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .two-col { grid-template-columns: minmax(0, 1fr); }
    .mini-stats { gap: 6px; }
    .mini-stat .v { font-size: 16px; }
    .wrap { padding: 20px 16px 48px; }
    .prod-row { grid-template-columns: 22px minmax(0, 1fr) 120px 12px; }
    .prod-row .prod-track { grid-column: 2 / 4; grid-row: 2; }
    .prod-detail { grid-template-columns: 1fr; padding-left: 12px; }
    .drill-grid { grid-template-columns: minmax(0, 1fr); }
  }
</style>
</head>
<body>
<div class="wrap">
  <header class="top">
    <div>
      <h1>Q14 不良根因分析</h1>
      <p class="subtitle" id="subtitleNote"></p>
    </div>
    <button class="theme-toggle" id="themeToggle" type="button">切換深色模式</button>
  </header>

  <details class="usage-guide">
    <summary>使用說明</summary>
    <div class="guide-body">
      <p><b>這個頁面和「Q14 產品品質儀表板」的分工:</b>儀表板回答「這個月好不好」,本頁回答「問題集中在哪裡、是不是老問題、哪些在變嚴重」。兩者讀同一份資料,每月在儀表板上傳後本頁自動更新。</p>
      <p><b>不良率定義:</b>本頁一律採用公司 Excel 報表的算法 = 不良數 ÷(完工量 + 不良數)。因此和儀表板上的不良率可能有些微差異。</p>
      <p><b>大類篩選:</b>選擇某個大類後,下方所有區塊(料號排行、慢性料號、不良項目變化等)都只看該大類,方便各產品線負責人追蹤自己的部分。</p>
      <p><b>集中型/分散型:</b>某大類的不良若有一大半來自少數 2–3 個料號,屬於「集中型」,針對那幾個料號改善即可;若前 3 個料號占不到 40%、不良分散在很多料號,屬於「分散型」,比較可能是共用製程、材料或設備的問題。</p>
      <p><b>不良集中度:</b>把當月工單依不良數由多到少排列,看「前幾 % 的工單造成了多少 % 的不良」。曲線越陡,代表問題越集中在少數工單。</p>
      <p><b>慢性問題料號:</b>近 6 個月內,至少 3 個月不良率超過 5%(只計算當月產出 200 件以上的月份)。慢性問題通常要從製程或設計面改善,和單張工單的偶發異常處理方式不同。</p>
      <p><b>不良項目變化:</b>以「每萬件產出的不良件數」比較本月和前 6 個月平均,扣除產量高低的影響。</p>
    </div>
  </details>

  <nav class="tabs" id="tabNav"></nav>

  <div class="filter-row">
    <div class="filter-group">
      <label>當月焦點</label>
      <div class="seg" id="monthSeg"></div>
    </div>
    <div class="filter-group">
      <label for="catSelect">大類</label>
      <select id="catSelect" class="cat-select"></select>
    </div>
    <span class="card-caption" id="scopeNote"></span>
  </div>

  <section class="kpi-row" id="kpiRow"></section>

  <section class="card">
    <div class="card-head"><div>
      <div class="card-title" id="hlTitle">本月重點</div>
      <div class="card-caption">依目前分頁與「當月焦點」自動產生</div>
    </div></div>
    <div id="hlBody"></div>
  </section>

  <section class="card">
    <div class="card-head"><div>
      <div class="card-title">不良集中度</div>
      <div class="card-caption">工單依不良數由多到少排列,累計占全月不良的比例</div>
    </div></div>
    <div class="two-col">
      <div>
        <div class="mini-stats" id="concStats"></div>
        <div id="concChart"></div>
      </div>
      <div>
        <p class="sub-title">不良數最多的 10 張工單</p>
        <div class="table-scroll" id="concTable"></div>
      </div>
    </div>
  </section>

  <section class="card">
    <div class="card-head"><div>
      <div class="card-title">料號別不良排行</div>
      <div class="card-caption">當月不良件數前 10 名的料號;點一下可展開近 6 個月走勢、主要不良項目與工單</div>
    </div></div>
    <div id="prodRank"></div>
  </section>

  <section class="card">
    <div class="card-head"><div>
      <div class="card-title">慢性問題料號</div>
      <div class="card-caption">近 6 個月內至少 3 個月不良率超過 5%(當月產出 ≥200 件才計入)</div>
    </div></div>
    <div class="legend-row" id="heatLegend"></div>
    <div class="table-scroll" id="chronicTable"></div>
  </section>

  <section class="card">
    <div class="card-head"><div>
      <div class="card-title">不良項目變化</div>
      <div class="card-caption">每萬件產出的不良件數:本月 vs 前 6 個月平均;點任一項目可看產品類別、料號與工單明細</div>
    </div></div>
    <div class="legend-row">
      <span class="legend-item"><span class="legend-dot" style="border:2px solid var(--text-muted);"></span>前 6 個月平均</span>
      <span class="legend-item"><span class="legend-dot" style="background:var(--critical);"></span>本月(↑ 上升)</span>
      <span class="legend-item"><span class="legend-dot" style="background:var(--good);"></span>本月(↓ 下降)</span>
    </div>
    <div class="two-col" id="changeBody"></div>
    <div id="defectDrill"></div>
  </section>

  <footer class="note" id="footerNote"></footer>
</div>
<div id="tip" role="tooltip"></div>

<script id="analysis-data" type="application/json">__DATA_JSON__</script>
<script>
const DATA = JSON.parse(document.getElementById('analysis-data').textContent);
const MONTHS = DATA.months || [];
const MLABEL = m => (DATA.month_display || {})[m] || m;
const TYPE_PRIORITY = ['半成品', '成品', '物料', '樣品', '重工'];
const CHRONIC = { window: 6, minMonths: 3, rate: 5, minQty: 200 };
const BASELINE_MONTHS = 6;

const WO = (DATA.work_orders || []).filter(w => (w.completed || 0) + (w.bad || 0) > 0);
const typesPresent = new Set(WO.map(w => w.type));
const TABS = ['overview',
  ...TYPE_PRIORITY.filter(t => typesPresent.has(t)),
  ...Array.from(typesPresent).filter(t => !TYPE_PRIORITY.includes(t)).sort()];

const state = { tab: 'overview', month: MONTHS[MONTHS.length - 1], openProduct: null, cat: 'all', drillDefect: null };
const DISPERSED = { top3Below: 40, minProducts: 6, minShare: 5 };

/* ---------- helpers ---------- */
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmtInt = n => Math.round(n).toLocaleString('en-US');
const fmtPct = (n, d = 1) => `${n.toFixed(d)}%`;
const rateOf = (bad, completed) => (completed + bad) > 0 ? bad / (completed + bad) * 100 : 0;
const inTab = w => state.tab === 'overview' || w.type === state.tab;
const inScope = w => inTab(w) && (state.cat === 'all' || w.category === state.cat);
const scopeLabel = () => (state.tab === 'overview' ? '全部類型' : state.tab) + (state.cat === 'all' ? '' : ` · ${state.cat}`);
const rowsFor = m => WO.filter(w => w.month === m && inScope(w));
function windowMonths(m, n) {
  const i = MONTHS.indexOf(m);
  return MONTHS.slice(Math.max(0, i - n + 1), i + 1);
}
function heatClass(rate) {
  if (rate < 1) return 'h0';
  if (rate < 5) return 'h1';
  if (rate < 10) return 'h2';
  if (rate < 20) return 'h3';
  return 'h4';
}

/* ---------- aggregations ---------- */
function productMonthTable(months) {
  // product -> { category, months: { m: {completed, bad, orders} } }
  const set = new Set(months);
  const map = new Map();
  for (const w of WO) {
    if (!set.has(w.month) || !inScope(w)) continue;
    let p = map.get(w.product);
    if (!p) { p = { product: w.product, cats: {}, months: {} }; map.set(w.product, p); }
    p.cats[w.category] = (p.cats[w.category] || 0) + 1;
    const a = p.months[w.month] || (p.months[w.month] = { completed: 0, bad: 0, orders: 0 });
    a.completed += w.completed; a.bad += w.bad; a.orders += 1;
  }
  for (const p of map.values()) {
    p.category = Object.entries(p.cats).sort((a, b) => b[1] - a[1])[0][0];
  }
  return map;
}

function chronicFor(m) {
  const win = windowMonths(m, CHRONIC.window);
  const table = productMonthTable(win);
  const out = [];
  for (const p of table.values()) {
    const hi = win.filter(mm => {
      const a = p.months[mm];
      return a && (a.completed + a.bad) >= CHRONIC.minQty && rateOf(a.bad, a.completed) > CHRONIC.rate;
    });
    if (hi.length >= CHRONIC.minMonths) {
      const badSum = Object.values(p.months).reduce((s, a) => s + a.bad, 0);
      out.push({ ...p, hiMonths: hi, badSum });
    }
  }
  out.sort((a, b) => b.badSum - a.badSum);
  return { win, list: out };
}

function concentration(rows) {
  const sorted = rows.slice().sort((a, b) => b.bad - a.bad);
  const total = sorted.reduce((s, w) => s + w.bad, 0);
  const n = sorted.length;
  let cum = 0;
  const pts = [{ x: 0, y: 0 }];
  sorted.forEach((w, i) => { cum += w.bad; pts.push({ x: (i + 1) / n * 100, y: total ? cum / total * 100 : 0 }); });
  const at = frac => {
    const k = Math.max(1, Math.round(n * frac));
    const s = sorted.slice(0, k).reduce((a, w) => a + w.bad, 0);
    return { k, pct: total ? s / total * 100 : 0 };
  };
  const zero = sorted.filter(w => w.bad === 0).length;
  return { sorted, total, n, pts, p2: at(0.02), p5: at(0.05), p10: at(0.10), zero };
}

function productRank(rows) {
  const map = new Map();
  for (const w of rows) {
    let p = map.get(w.product);
    if (!p) { p = { product: w.product, category: w.category, bad: 0, completed: 0, orders: [], defects: {} }; map.set(w.product, p); }
    p.bad += w.bad; p.completed += w.completed; p.orders.push(w);
    for (const [k, v] of Object.entries(w.defects || {})) p.defects[k] = (p.defects[k] || 0) + v;
  }
  return Array.from(map.values()).filter(p => p.bad > 0).sort((a, b) => b.bad - a.bad);
}

function defectPer10k(rows) {
  const out = {};
  const qty = rows.reduce((s, w) => s + w.completed + w.bad, 0);
  if (!qty) return { qty: 0, rates: out };
  for (const w of rows) for (const [k, v] of Object.entries(w.defects || {})) out[k] = (out[k] || 0) + v;
  for (const k in out) out[k] = out[k] / qty * 1e4;
  return { qty, rates: out };
}

function defectChange(m) {
  const i = MONTHS.indexOf(m);
  const prior = MONTHS.slice(Math.max(0, i - BASELINE_MONTHS), i);
  if (!prior.length) return { prior, items: [] };
  const cur = defectPer10k(rowsFor(m)).rates;
  const priorRates = prior.map(pm => defectPer10k(rowsFor(pm))).filter(r => r.qty > 0).map(r => r.rates);
  if (!priorRates.length) return { prior, items: [] };
  const names = new Set([...Object.keys(cur), ...priorRates.flatMap(r => Object.keys(r))]);
  const items = [];
  for (const k of names) {
    const base = priorRates.reduce((s, r) => s + (r[k] || 0), 0) / priorRates.length;
    const now = cur[k] || 0;
    if (Math.max(base, now) < 0.3) continue;  // 太小的項目不列
    items.push({ name: k, base, now, delta: now - base });
  }
  return { prior, items };
}

function catDispersion(rows) {
  const total = rows.reduce((s, w) => s + w.bad, 0);
  const map = new Map();
  for (const w of rows) {
    let c = map.get(w.category);
    if (!c) { c = { category: w.category, bad: 0, prods: new Map() }; map.set(w.category, c); }
    c.bad += w.bad;
    if (w.bad > 0) c.prods.set(w.product, (c.prods.get(w.product) || 0) + w.bad);
  }
  return Array.from(map.values()).filter(c => c.bad > 0).map(c => {
    const vals = Array.from(c.prods.values()).sort((a, b) => b - a);
    const top3 = vals.slice(0, 3).reduce((s, v) => s + v, 0) / c.bad * 100;
    const dispersed = top3 < DISPERSED.top3Below && vals.length >= DISPERSED.minProducts;
    return { category: c.category, bad: c.bad, share: total ? c.bad / total * 100 : 0, nProd: vals.length, top3, dispersed };
  }).sort((a, b) => b.bad - a.bad);
}


function groupSum(list, keyFn) {
  const m = new Map();
  for (const w of list) { const k = keyFn(w); const a = m.get(k) || { key: k, v: 0, n: 0, cat: w.category }; a.v += w.dc; a.n += 1; m.set(k, a); }
  return Array.from(m.values()).sort((a, b) => b.v - a.v);
}

function renderDrill() {
  const el = document.getElementById('defectDrill');
  const rows = rowsFor(state.month);
  const counts = {};
  for (const w of rows) for (const [k, v] of Object.entries(w.defects || {})) counts[k] = (counts[k] || 0) + v;
  const names = Object.entries(counts).sort((a, b) => b[1] - a[1]).map(e => e[0]);
  if (state.drillDefect && !names.includes(state.drillDefect)) names.unshift(state.drillDefect);
  const select = `<select id="drillSelect" class="cat-select"><option value="">請選擇不良項目…</option>${
    names.map(n => `<option value="${esc(n)}" ${n === state.drillDefect ? 'selected' : ''}>${esc(n)}(${fmtInt(counts[n] || 0)} 件)</option>`).join('')}</select>`;
  if (!state.drillDefect) {
    el.innerHTML = names.length ? `<div class="drill-pick"><span class="sub-title" style="margin:0">查看不良項目明細</span>${select}<span class="card-caption">或直接點上方圖表中的任一項目</span></div>` : '';
    return;
  }
  const name = state.drillDefect;
  const ml = MLABEL(state.month);
  const hits = rows.filter(w => ((w.defects || {})[name] || 0) > 0).map(w => ({ ...w, dc: w.defects[name] }));
  const total = hits.reduce((s, w) => s + w.dc, 0);
  const head = `<div class="drill-head"><div><div class="card-title">「${esc(name)}」明細</div><div class="card-caption">${esc(ml)} · ${esc(scopeLabel())}</div></div>
    <div class="drill-pick">${select}<button class="theme-toggle" data-drill-close type="button">關閉</button></div></div>`;
  if (!total) { el.innerHTML = `<div class="drill-panel">${head}<div class="empty-note">${esc(ml)}「${esc(scopeLabel())}」沒有「${esc(name)}」的紀錄</div></div>`; return; }

  const qty = rows.reduce((s, w) => s + w.completed + w.bad, 0);
  const win = windowMonths(state.month, 6);
  const trend = win.map(m => {
    const r = rowsFor(m);
    const q = r.reduce((s, w) => s + w.completed + w.bad, 0);
    const c = r.reduce((s, w) => s + ((w.defects || {})[name] || 0), 0);
    return { m, c, v: q ? c / q * 1e4 : null };
  });
  const mi = MONTHS.indexOf(state.month);
  const prior = MONTHS.slice(Math.max(0, mi - BASELINE_MONTHS), mi).map(pm => {
    const r = rowsFor(pm); const q = r.reduce((s, w) => s + w.completed + w.bad, 0);
    return q ? r.reduce((s, w) => s + ((w.defects || {})[name] || 0), 0) / q * 1e4 : null;
  }).filter(v => v !== null);
  const base = prior.length ? prior.reduce((s, v) => s + v, 0) / prior.length : null;
  const now = qty ? total / qty * 1e4 : 0;
  const byCat = groupSum(hits, w => w.category);
  const byProd = groupSum(hits, w => w.product);
  const byType = groupSum(hits, w => w.type);

  const summary = `本月共 <b>${fmtInt(total)}</b> 件,每萬件 <b>${now.toFixed(1)}</b> 件${base !== null ? `(前 ${prior.length} 個月平均 ${base.toFixed(1)} 件)` : ''},出現在 ${hits.length} 張工單、${byProd.length} 個料號。`
    + `主要集中在「<b>${esc(byCat[0].key)}</b>」(${fmtPct(byCat[0].v / total * 100, 0)})`
    + `,料號 <b>${esc(byProd[0].key)}</b> 占 ${fmtPct(byProd[0].v / total * 100, 0)}`
    + (byType.length > 1 ? `;依類型:${byType.map(t => `${esc(t.key)} ${fmtPct(t.v / total * 100, 0)}`).join('、')}。` : `;全部發生在「${esc(byType[0].key)}」。`);

  // trend bars
  const W = 520, H = 130, L = 8, R = 8, T = 18, B = 22;
  const iw = W - L - R, bw = iw / trend.length;
  const maxV = Math.max(...trend.map(t => t.v || 0), 0.1);
  let g = '';
  trend.forEach((t, i) => {
    const x = L + i * bw + bw * 0.22, w = bw * 0.56;
    const label = `<text class="ax-label" x="${x + w / 2}" y="${H - 6}" text-anchor="middle">${esc(MLABEL(t.m))}</text>`;
    if (t.v === null) { g += label + `<text class="ax-label" x="${x + w / 2}" y="${H - B - 4}" text-anchor="middle">—</text>`; return; }
    const h = Math.max(2, t.v / maxV * (H - T - B));
    const y = H - B - h;
    const fill = t.m === state.month ? 'var(--series-1)' : 'var(--baseline)';
    g += `<g data-tip="${esc(MLABEL(t.m))}:${esc(name)} ${fmtInt(t.c)} 件\n每萬件 ${t.v.toFixed(1)} 件"><rect class="hit" x="${L + i * bw}" y="0" width="${bw}" height="${H}"/>`
      + `<path d="M${x},${H - B}V${y + 4}Q${x},${y} ${x + 4},${y}H${x + w - 4}Q${x + w},${y} ${x + w},${y + 4}V${H - B}Z" fill="${fill}"/>`
      + `<text class="ax-label" x="${x + w / 2}" y="${y - 5}" text-anchor="middle" style="fill:var(--text-secondary);font-weight:600">${t.v.toFixed(1)}</text></g>` + label;
  });
  g += `<line x1="${L}" x2="${W - R}" y1="${H - B}" y2="${H - B}" stroke="var(--baseline)"/>`;
  const trendSvg = `<svg class="chart-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(name)} 近 6 個月每萬件不良件數">${g}</svg>`;

  const bars = (list, max, labelFn) => list.slice(0, 8).map(a => `<div class="dbar-row" data-tip="${esc(a.key)}\n${esc(name)} ${fmtInt(a.v)} 件 · ${a.n} 張工單">
      <span class="dbar-name">${labelFn(a)}</span>
      <span class="prod-track"><span class="prod-fill" style="width:${(a.v / max * 100).toFixed(1)}%"></span></span>
      <span class="prod-val">${fmtInt(a.v)} <span class="s">· ${fmtPct(a.v / total * 100, 0)}</span></span></div>`).join('');
  const catHtml = bars(byCat, byCat[0].v, a => `<span class="code">${esc(a.key)}</span>`);
  const prodHtml = bars(byProd, byProd[0].v, a => `<span class="code">${esc(a.key)}</span><span class="cat">${esc(a.cat)}</span>`);

  const orders = hits.slice().sort((a, b) => b.dc - a.dc);
  const shown = orders.slice(0, 15);
  const table = `<table class="data-table"><thead><tr><th>工單</th><th>料號</th><th>大類</th><th>類型</th><th class="num">${esc(name)}</th><th class="num">占該項</th><th class="num">工單不良數</th><th class="num">工單不良率</th></tr></thead><tbody>${
    shown.map(w => `<tr><td class="mono">${esc(w.pd)}</td><td>${esc(w.product)}</td><td class="muted">${esc(w.category)}</td><td class="muted">${esc(w.type)}</td><td class="num"><b>${fmtInt(w.dc)}</b></td><td class="num">${fmtPct(w.dc / total * 100)}</td><td class="num">${fmtInt(w.bad)}</td><td class="num">${fmtPct(rateOf(w.bad, w.completed))}</td></tr>`).join('')
  }</tbody></table>${orders.length > shown.length ? `<div class="card-caption" style="margin-top:6px">共 ${orders.length} 張工單有「${esc(name)}」,依件數列出前 ${shown.length} 張</div>` : ''}`;

  el.innerHTML = `<div class="drill-panel">${head}
    <p class="drill-summary">${summary}</p>
    <div class="drill-grid">
      <div><p class="sub-title">近 6 個月走勢(每萬件)</p>${trendSvg}</div>
      <div><p class="sub-title">依大類</p>${catHtml}</div>
      <div><p class="sub-title">依料號(前 8 名)</p>${prodHtml}</div>
    </div>
    <p class="sub-title" style="margin-top:16px">工單明細</p>
    <div class="table-scroll">${table}</div>
  </div>`;
}

function openDrill(name) {
  state.drillDefect = name; renderAll();
  document.getElementById('defectDrill').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/* ---------- tooltip ---------- */
const tip = document.getElementById('tip');
document.addEventListener('mouseover', e => {
  const t = e.target.closest('[data-tip]');
  if (!t) { tip.classList.remove('show'); return; }
  tip.textContent = t.getAttribute('data-tip');
  tip.classList.add('show');
});
document.addEventListener('mousemove', e => {
  if (!tip.classList.contains('show')) return;
  const pad = 14, w = tip.offsetWidth, h = tip.offsetHeight;
  let x = e.clientX + pad, y = e.clientY + pad;
  if (x + w > window.innerWidth - 8) x = e.clientX - w - pad;
  if (y + h > window.innerHeight - 8) y = e.clientY - h - pad;
  tip.style.left = x + 'px'; tip.style.top = y + 'px';
});
document.addEventListener('mouseout', e => {
  if (!e.relatedTarget || !e.relatedTarget.closest || !e.relatedTarget.closest('[data-tip]')) tip.classList.remove('show');
});

/* ---------- renderers ---------- */
function renderTabs() {
  document.getElementById('tabNav').innerHTML = TABS.map(t => {
    const label = t === 'overview' ? '總覽' : t;
    const badge = t === '半成品' ? '<span class="tab-badge">重點</span>' : '';
    return `<button class="tab-btn ${state.tab === t ? 'active' : ''}" data-tab="${esc(t)}">${esc(label)}${badge}</button>`;
  }).join('');
}

function renderMonthSeg() {
  document.getElementById('monthSeg').innerHTML = MONTHS.map(m =>
    `<button class="${m === state.month ? 'active' : ''}" data-month="${esc(m)}">${esc(MLABEL(m))}</button>`).join('');
  document.getElementById('scopeNote').textContent = `目前顯示 — ${scopeLabel()}`;
}

function renderCatSelect() {
  const tot = new Map();
  for (const w of WO) if (inTab(w)) tot.set(w.category, (tot.get(w.category) || 0) + w.bad);
  const cats = Array.from(tot.entries()).sort((a, b) => b[1] - a[1]).map(e => e[0]);
  if (state.cat !== 'all' && !cats.includes(state.cat)) state.cat = 'all';
  document.getElementById('catSelect').innerHTML = ['<option value="all">全部大類</option>',
    ...cats.map(c => `<option value="${esc(c)}" ${c === state.cat ? 'selected' : ''}>${esc(c)}</option>`)].join('');
}

function renderAll() {
  renderCatSelect(); renderTabs(); renderMonthSeg();
  const rows = rowsFor(state.month);
  const conc = concentration(rows);
  const rank = productRank(rows);
  const chronic = chronicFor(state.month);
  const chronicSet = new Set(chronic.list.map(p => p.product));
  const change = defectChange(state.month);
  renderKPIs(rows, conc, chronic, change);
  renderHighlights(rows, conc, rank, chronic, chronicSet, change);
  renderConcentration(conc);
  renderProductRank(rank, conc.total, chronicSet);
  renderChronic(chronic);
  renderChange(change);
  renderDrill();
  const first = MONTHS[0], last = MONTHS[MONTHS.length - 1];
  document.getElementById('subtitleNote').textContent =
    `資料範圍:${MLABEL(first)}–${MLABEL(last)} · 與 Q14 產品品質儀表板同一份資料 · 問題在哪裡、是不是老問題、哪些在變嚴重`;
  document.getElementById('footerNote').innerHTML =
    `不良率 = 不良數 ÷(完工量 + 不良數),與公司 Excel 報表一致。<br>${esc(DATA.generated_note || '')}`;
}

function rising(change) {
  return change.items.filter(d => d.delta >= 0.5 && d.now >= d.base * 1.3).sort((a, b) => b.delta - a.delta);
}

function renderKPIs(rows, conc, chronic, change) {
  const qty = rows.reduce((s, w) => s + w.completed + w.bad, 0);
  const up = rising(change);
  const ml = MLABEL(state.month);
  const tiles = [
    { label: `${ml}不良件數`, value: fmtInt(conc.total), sub: `產出 ${fmtInt(qty)} 件 · ${fmtInt(conc.n)} 張工單` },
    { label: '前 10% 工單占不良', value: conc.total ? fmtPct(conc.p10.pct) : '—', sub: `${fmtInt(conc.p10.k)} 張工單` },
    { label: '慢性問題料號', value: String(chronic.list.length), sub: `近 ${chronic.win.length} 個月 ≥${CHRONIC.minMonths} 個月超過 ${CHRONIC.rate}%` },
    { label: '明顯上升的不良項目', value: change.prior.length ? String(up.length) : '—', sub: up.length ? `最多:${up[0].name}` : (change.prior.length ? '本月沒有明顯上升' : '第一個月無可比較資料') },
  ];
  document.getElementById('kpiRow').innerHTML = tiles.map(t => `
    <div class="stat-tile"><div class="stat-label">${esc(t.label)}</div>
    <div class="stat-value">${esc(t.value)}</div><div class="stat-sub">${esc(t.sub)}</div></div>`).join('');
}

function renderHighlights(rows, conc, rank, chronic, chronicSet, change) {
  const ml = MLABEL(state.month);
  document.getElementById('hlTitle').textContent = `${ml}「${scopeLabel()}」本月重點`;
  if (!rows.length || !conc.total) {
    document.getElementById('hlBody').innerHTML = `<div class="empty-note">${esc(ml)}「${esc(scopeLabel())}」沒有不良紀錄</div>`;
    return;
  }
  const items = [];
  items.push(['集中度', `前 <b>${conc.p2.k}</b> 張工單(2%)就造成本月 <b>${fmtPct(conc.p2.pct)}</b> 的不良;前 10%(${conc.p10.k} 張)占 <b>${fmtPct(conc.p10.pct)}</b>。另有 ${fmtInt(conc.zero)} 張工單(${fmtPct(conc.zero / conc.n * 100, 0)})完全沒有不良。`]);
  const top = rank[0];
  if (top) {
    const tag = chronicSet.has(top.product) ? ',而且是<b>慢性問題料號</b>(近幾個月反覆超標)' : '';
    items.push(['料號', `不良最多的料號是 <b>${esc(top.product)}</b>(${esc(top.category)}),${fmtInt(top.bad)} 件、占${state.cat === 'all' ? '' : '本大類'}本月不良 <b>${fmtPct(top.bad / conc.total * 100)}</b>${tag}。`]);
  }
  const disp = catDispersion(rows);
  if (state.cat === 'all') {
    const ds = disp.filter(c => c.dispersed && c.share >= DISPERSED.minShare);
    if (ds.length) {
      const c = ds[0];
      const more = ds.length > 1 ? `(另有 ${ds.slice(1).map(x => '「' + esc(x.category) + '」').join('、')} 也是分散型)` : '';
      items.push(['分散', `「<b>${esc(c.category)}</b>」占本月不良 ${fmtPct(c.share)},但分散在 ${c.nProd} 個料號,前 3 個料號只占 <b>${fmtPct(c.top3, 0)}</b>,屬於<b>分散型</b>,比較像共用製程、材料或設備的問題,建議從共用環節查起${more}。`]);
    }
  } else if (disp[0]) {
    const c = disp[0];
    items.push([c.dispersed ? '分散' : '集中', c.dispersed
      ? `本大類的不良分散在 ${c.nProd} 個料號,前 3 個料號只占 <b>${fmtPct(c.top3, 0)}</b>,屬於<b>分散型</b>,建議從共用的製程、材料或設備查起。`
      : `本大類的不良有 <b>${fmtPct(c.top3, 0)}</b> 集中在前 3 個料號(共 ${c.nProd} 個料號有不良),屬於<b>集中型</b>,針對下方排行前幾名的料號改善效果最大。`]);
  }
  const up = rising(change);
  if (up.length) {
    const d = up[0];
    items.push(['上升', `上升最多的不良項目是「<button class="link-btn" data-drill="${esc(d.name)}">${esc(d.name)}</button>」:每萬件從前 ${change.prior.length} 個月平均 ${d.base.toFixed(1)} 件,升到本月 <b>${d.now.toFixed(1)}</b> 件。`]);
  } else if (change.prior.length) {
    items.push(['上升', '和前幾個月相比,本月沒有明顯上升的不良項目。']);
  }
  const down = change.items.slice().sort((a, b) => a.delta - b.delta)[0];
  if (down && down.delta < -0.5) {
    items.push(['下降', `改善最多的是「<button class="link-btn" data-drill="${esc(down.name)}">${esc(down.name)}</button>」:每萬件 ${down.base.toFixed(1)} → <b>${down.now.toFixed(1)}</b> 件。`]);
  }
  if (chronic.list.length) {
    items.push(['慢性', `近 ${chronic.win.length} 個月有 <b>${chronic.list.length}</b> 個料號至少 ${CHRONIC.minMonths} 個月不良率超過 ${CHRONIC.rate}%,累計不良最多的是 <b>${esc(chronic.list[0].product)}</b>。這類問題通常要從製程或設計面改善。`]);
  }
  document.getElementById('hlBody').innerHTML = items.map(([tag, html], i) =>
    `<div class="hl-row"><span class="hl-num">${i + 1}</span><div><span class="hl-tag">${tag}</span>${html}</div></div>`).join('');
}

function renderConcentration(conc) {
  const stats = document.getElementById('concStats');
  const chart = document.getElementById('concChart');
  const table = document.getElementById('concTable');
  if (!conc.total) {
    stats.innerHTML = ''; chart.innerHTML = '<div class="empty-note">本月沒有不良</div>'; table.innerHTML = '';
    return;
  }
  stats.innerHTML = [['前 2% 工單', conc.p2], ['前 5% 工單', conc.p5], ['前 10% 工單', conc.p10]].map(([k, v]) =>
    `<div class="mini-stat"><div class="k">${k}</div><div class="v">${fmtPct(v.pct)}</div><div class="s">${v.k} 張 · 占全月不良</div></div>`).join('');

  const W = 560, H = 290, L = 44, R = 14, T = 12, B = 38;
  const iw = W - L - R, ih = H - T - B;
  const X = x => L + x / 100 * iw, Y = y => T + ih - y / 100 * ih;
  let g = '';
  for (const t of [0, 25, 50, 75, 100]) {
    g += `<line class="grid-line" x1="${L}" x2="${W - R}" y1="${Y(t)}" y2="${Y(t)}"/>`;
    g += `<text class="ax-label" x="${L - 6}" y="${Y(t) + 3.5}" text-anchor="end">${t}%</text>`;
    g += `<text class="ax-label" x="${X(t)}" y="${H - B + 16}" text-anchor="middle">${t}%</text>`;
  }
  g += `<text class="ax-title" x="${L + iw / 2}" y="${H - 4}" text-anchor="middle">工單累計占比(依不良數由多到少)</text>`;
  g += `<line x1="${X(0)}" y1="${Y(0)}" x2="${X(100)}" y2="${Y(100)}" stroke="var(--baseline)" stroke-width="1.5" stroke-dasharray="4 4"/>`;
  g += `<text class="ax-label" x="${X(70)}" y="${Y(70) + 16}" text-anchor="middle" transform="rotate(${-Math.atan(ih / iw) * 180 / Math.PI} ${X(70)} ${Y(70) + 16})">若不良平均分散在每張工單</text>`;
  const d = conc.pts.map((p, i) => `${i ? 'L' : 'M'}${X(p.x).toFixed(1)},${Y(p.y).toFixed(1)}`).join('');
  g += `<path d="${d}L${X(100)},${Y(0)}L${X(0)},${Y(0)}Z" fill="var(--series-1-wash)" stroke="none"/>`;
  g += `<path d="${d}" fill="none" stroke="var(--series-1)" stroke-width="2" stroke-linejoin="round"/>`;
  for (const [lab, v] of [['2%', conc.p2], ['5%', conc.p5], ['10%', conc.p10]]) {
    const x = v.k / conc.n * 100;
    g += `<circle cx="${X(x)}" cy="${Y(v.pct)}" r="4.5" fill="var(--series-1)" stroke="var(--surface-1)" stroke-width="2"/>`;
  }
  const v10 = conc.p10, x10 = v10.k / conc.n * 100;
  g += `<text x="${X(x10) + 9}" y="${Y(v10.pct) + 14}" font-size="11.5" font-weight="600" fill="var(--text-primary)">前 10% 工單 → ${fmtPct(v10.pct)}</text>`;
  // hover hit-strips every 2%
  for (let s = 0; s < 100; s += 2) {
    const k = Math.max(1, Math.round(conc.n * (s + 2) / 100));
    const y = conc.pts[Math.min(k, conc.pts.length - 1)].y;
    g += `<rect class="hit" x="${X(s)}" y="${T}" width="${iw / 50}" height="${ih}" data-tip="前 ${s + 2}% 工單(${k} 張)\n累計占全月不良 ${fmtPct(y)}"/>`;
  }
  chart.innerHTML = `<svg class="chart-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="不良集中度曲線:前 10% 工單占 ${fmtPct(v10.pct)} 的不良">${g}</svg>`;

  const top = conc.sorted.slice(0, 10);
  table.innerHTML = `<table class="data-table"><thead><tr><th>工單</th><th>料號</th><th class="num">不良數</th><th class="num">占全月</th><th class="num">不良率</th></tr></thead><tbody>${
    top.map(w => `<tr><td class="mono">${esc(w.pd)}<div class="muted" style="font-size:11px">${esc(w.category)}</div></td><td>${esc(w.product)}</td><td class="num">${fmtInt(w.bad)}</td><td class="num">${fmtPct(w.bad / conc.total * 100)}</td><td class="num">${fmtPct(rateOf(w.bad, w.completed))}</td></tr>`).join('')
  }</tbody></table>`;
}

function renderProductRank(rank, total, chronicSet) {
  const el = document.getElementById('prodRank');
  if (!rank.length) { el.innerHTML = '<div class="empty-note">本月沒有不良</div>'; return; }
  const top = rank.slice(0, 10);
  const max = top[0].bad;
  const win = windowMonths(state.month, 6);
  const hist = productMonthTable(win);
  el.innerHTML = top.map((p, i) => {
    const open = state.openProduct === p.product;
    const share = p.bad / total * 100;
    const chip = chronicSet.has(p.product) ? '<span class="chip">慢性</span>' : '';
    let detail = '';
    if (open) {
      const h = hist.get(p.product);
      const cells = win.map(m => {
        const a = h && h.months[m];
        if (!a) return `<div class="heat-cell heat-empty" data-tip="${esc(MLABEL(m))}:無生產">—</div>`;
        const r = rateOf(a.bad, a.completed);
        return `<div class="heat-cell ${heatClass(r)}" data-tip="${esc(MLABEL(m))}:不良率 ${fmtPct(r)}\n不良 ${fmtInt(a.bad)} 件 / 產出 ${fmtInt(a.completed + a.bad)} 件 · ${a.orders} 張工單">${r.toFixed(1)}</div>`;
      }).join('');
      const defs = Object.entries(p.defects).sort((a, b) => b[1] - a[1]).slice(0, 5)
        .map(([k, v]) => `<span class="defect-chip">${esc(k)} <b>${fmtInt(v)}</b></span>`).join('') || '<span class="muted">無細項</span>';
      const orders = p.orders.slice().sort((a, b) => b.bad - a.bad).slice(0, 5)
        .map(w => `<div><span class="mono">${esc(w.pd)}</span><span class="mono">${fmtInt(w.bad)} 件 · ${fmtPct(rateOf(w.bad, w.completed))}</span></div>`).join('');
      detail = `<div class="prod-detail">
        <div><h4>近 6 個月不良率(%)</h4><div class="strip">${cells}</div><div class="strip-labels">${win.map(m => `<span>${esc(MLABEL(m))}</span>`).join('')}</div></div>
        <div><h4>本月主要不良項目</h4>${defs}</div>
        <div><h4>本月工單(${p.orders.length} 張)</h4><div class="mini-list">${orders}</div></div>
      </div>`;
    }
    return `<div class="prod-row ${open ? 'open' : ''}" data-product="${esc(p.product)}" tabindex="0" role="button" aria-expanded="${open}">
        <span class="prod-rank">${i + 1}</span>
        <span class="prod-name"><span class="code">${esc(p.product)}${chip}</span><span class="cat">${esc(p.category)} · ${p.orders.length} 張工單</span></span>
        <span class="prod-track" data-tip="${esc(p.product)}\n不良 ${fmtInt(p.bad)} 件,占本月 ${fmtPct(share)}\n不良率 ${fmtPct(rateOf(p.bad, p.completed))}"><span class="prod-fill" style="width:${(p.bad / max * 100).toFixed(1)}%"></span></span>
        <span class="prod-val">${fmtInt(p.bad)} 件 <span class="s">· ${fmtPct(share)}</span></span>
        <span class="chev">${open ? '▾' : '▸'}</span>
      </div>${detail}`;
  }).join('');
}

function renderChronic(chronic) {
  document.getElementById('heatLegend').innerHTML = [['h0', '<1%'], ['h1', '1–5%'], ['h2', '5–10%'], ['h3', '10–20%'], ['h4', '≥20%']]
    .map(([c, l]) => `<span class="legend-item"><span class="legend-sw ${c}"></span>${l}</span>`).join('')
    + '<span class="legend-item"><span class="legend-sw heat-empty"></span>當月無生產</span>';
  const el = document.getElementById('chronicTable');
  if (chronic.win.length < CHRONIC.minMonths) {
    el.innerHTML = `<div class="empty-note">資料不足 ${CHRONIC.minMonths} 個月,還無法判斷慢性問題</div>`; return;
  }
  if (!chronic.list.length) { el.innerHTML = '<div class="empty-note">目前沒有符合條件的慢性問題料號</div>'; return; }
  const rows = chronic.list.slice(0, 12);
  el.innerHTML = `<table class="data-table heat-table"><thead><tr><th>料號</th><th>大類</th>${
    chronic.win.map(m => `<th class="mh">${esc(MLABEL(m))}</th>`).join('')}<th class="num">超標月數</th><th class="num">期間不良數</th></tr></thead><tbody>${
    rows.map(p => `<tr><td style="font-weight:600;white-space:nowrap">${esc(p.product)}</td><td class="muted" style="white-space:nowrap">${esc(p.category)}</td>${
      chronic.win.map(m => {
        const a = p.months[m];
        if (!a) return `<td class="hc"><div class="heat-cell heat-empty" data-tip="${esc(MLABEL(m))}:無生產">—</div></td>`;
        const r = rateOf(a.bad, a.completed);
        const note = (a.completed + a.bad) < CHRONIC.minQty ? '\n(產出未滿 200 件,不計入超標月數)' : '';
        return `<td class="hc"><div class="heat-cell ${heatClass(r)}" data-tip="${esc(p.product)} · ${esc(MLABEL(m))}\n不良率 ${fmtPct(r)}\n不良 ${fmtInt(a.bad)} 件 / 產出 ${fmtInt(a.completed + a.bad)} 件${note}">${r.toFixed(1)}</div></td>`;
      }).join('')}<td class="num"><b>${p.hiMonths.length}</b> / ${chronic.win.length}</td><td class="num">${fmtInt(p.badSum)}</td></tr>`).join('')
  }</tbody></table>${chronic.list.length > rows.length ? `<div class="card-caption" style="margin-top:8px">另有 ${chronic.list.length - rows.length} 個料號符合條件,依期間不良數只列前 ${rows.length} 名</div>` : ''}`;
}

function renderChange(change) {
  const el = document.getElementById('changeBody');
  if (!change.prior.length) { el.innerHTML = '<div class="empty-note" style="grid-column:1/-1">第一個月沒有前期資料可以比較</div>'; return; }
  const ups = change.items.filter(d => d.delta > 0).sort((a, b) => b.delta - a.delta).slice(0, 5);
  const downs = change.items.filter(d => d.delta < 0).sort((a, b) => a.delta - b.delta).slice(0, 5);
  const block = (title, list, up) => {
    const max = Math.max(...list.flatMap(d => [d.base, d.now]), 1) * 1.08;
    if (!list.length) return `<div><p class="sub-title">${title}</p><div class="empty-note">沒有${up ? '上升' : '下降'}的項目</div></div>`;
    const W = 520, rowH = 34, L = 104, R = 118, T = 6;
    const H = T + list.length * rowH + 22;
    const iw = W - L - R;
    const X = v => L + v / max * iw;
    const color = up ? 'var(--critical)' : 'var(--good)';
    let g = '';
    for (const t of [0, 0.5, 1]) {
      const v = max / 1.08 * t;
      g += `<line class="grid-line" x1="${X(v)}" x2="${X(v)}" y1="${T}" y2="${H - 20}"/>`;
      g += `<text class="ax-label" x="${X(v)}" y="${H - 6}" text-anchor="middle">${v.toFixed(v < 10 ? 1 : 0)}</text>`;
    }
    list.forEach((d, i) => {
      const y = T + i * rowH + rowH / 2;
      g += `<g class="drill-row" data-defect="${esc(d.name)}" tabindex="0" role="button" aria-label="查看${esc(d.name)}明細" data-tip="點一下看明細\n${esc(d.name)}\n前 ${change.prior.length} 個月平均:每萬件 ${d.base.toFixed(1)} 件\n本月:每萬件 ${d.now.toFixed(1)} 件(${d.delta >= 0 ? '+' : ''}${d.delta.toFixed(1)})">`;
      g += `<rect class="hit" x="0" y="${y - rowH / 2}" width="${W}" height="${rowH}"/>`;
      g += `<text class="dumb-label" x="${L - 10}" y="${y + 4}" text-anchor="end">${esc(d.name.length > 7 ? d.name.slice(0, 7) + '…' : d.name)}</text>`;
      g += `<line x1="${X(d.base)}" x2="${X(d.now)}" y1="${y}" y2="${y}" stroke="${color}" stroke-width="2"/>`;
      g += `<circle cx="${X(d.base)}" cy="${y}" r="5" fill="var(--surface-1)" stroke="var(--text-muted)" stroke-width="2"/>`;
      g += `<circle cx="${X(d.now)}" cy="${y}" r="5.5" fill="${color}" stroke="var(--surface-1)" stroke-width="1.5"/>`;
      g += `<text class="dumb-val" x="${W - R + 12}" y="${y + 4}">${d.base.toFixed(1)} → <tspan font-weight="650" fill="var(--text-primary)">${d.now.toFixed(1)}</tspan> ${up ? '↑' : '↓'}</text>`;
      g += `</g>`;
    });
    return `<div><p class="sub-title">${title}</p><svg class="chart-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${title}">${g}</svg></div>`;
  };
  el.innerHTML = block('上升最多的 5 項', ups, true) + block('下降最多的 5 項', downs, false);
}

/* ---------- events ---------- */
document.getElementById('tabNav').addEventListener('click', e => {
  const b = e.target.closest('[data-tab]'); if (!b) return;
  state.tab = b.dataset.tab; state.openProduct = null; renderAll();
});
document.getElementById('monthSeg').addEventListener('click', e => {
  const b = e.target.closest('[data-month]'); if (!b) return;
  state.month = b.dataset.month; state.openProduct = null; renderAll();
});
document.getElementById('catSelect').addEventListener('change', e => {
  state.cat = e.target.value; state.openProduct = null; renderAll();
});
document.getElementById('changeBody').addEventListener('click', e => {
  const r = e.target.closest('[data-defect]'); if (r) openDrill(r.dataset.defect);
});
document.getElementById('changeBody').addEventListener('keydown', e => {
  const r = e.target.closest('[data-defect]');
  if (r && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); openDrill(r.dataset.defect); }
});
document.getElementById('hlBody').addEventListener('click', e => {
  const b = e.target.closest('[data-drill]'); if (b) openDrill(b.dataset.drill);
});
const drillEl = document.getElementById('defectDrill');
drillEl.addEventListener('change', e => {
  if (e.target.id === 'drillSelect') { state.drillDefect = e.target.value || null; renderAll(); }
});
drillEl.addEventListener('click', e => {
  if (e.target.closest('[data-drill-close]')) { state.drillDefect = null; renderAll(); }
});
const prodEl = document.getElementById('prodRank');
function toggleProduct(e) {
  const r = e.target.closest('.prod-row'); if (!r) return;
  const p = r.dataset.product;
  state.openProduct = state.openProduct === p ? null : p;
  renderAll();
}
prodEl.addEventListener('click', toggleProduct);
prodEl.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggleProduct(e); } });

const themeToggle = document.getElementById('themeToggle');
function applyTheme(mode) {
  document.documentElement.setAttribute('data-theme', mode);
  themeToggle.textContent = mode === 'dark' ? '切換淺色模式' : '切換深色模式';
}
let initialTheme = 'light';
try { initialTheme = localStorage.getItem('q14-analysis-theme') || (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'); } catch (e) {}
applyTheme(initialTheme);
themeToggle.addEventListener('click', () => {
  const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  applyTheme(next);
  try { localStorage.setItem('q14-analysis-theme', next); } catch (e) {}
});

if (MONTHS.length) renderAll();
else document.querySelector('.wrap').insertAdjacentHTML('beforeend', '<div class="empty-note">目前還沒有資料</div>');
</script>
</body>
</html>
"""


def render_analysis_html(data: dict) -> str:
    """Render the self-contained analysis page for the given data dict
    (same schema as data.json used by the original dashboard)."""
    data_json = json.dumps(data, ensure_ascii=False).replace('</script>', '<\\/script>')
    return TEMPLATE.replace('__DATA_JSON__', data_json)
