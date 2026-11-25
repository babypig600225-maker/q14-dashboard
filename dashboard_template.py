import json

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Q14 產品品質儀表板</title>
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
    --warning: #fab219;
    --serious: #ec835a;
    --critical: #d03b3b;
    --success-text: #006300;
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
    --warning: #fab219;
    --serious: #ec835a;
    --critical: #e66767;
    --success-text: #0ca30c;
    color-scheme: dark;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: system-ui, -apple-system, "Segoe UI", "PingFang TC", "Microsoft JhengHei", sans-serif;
    background: var(--page-plane);
    color: var(--text-primary);
    line-height: 1.5;
  }
  .wrap { max-width: 1180px; margin: 0 auto; padding: 28px 20px 64px; }
  header.top { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; margin-bottom: 22px; flex-wrap: wrap; }
  h1 { font-size: 21px; font-weight: 650; margin: 0 0 4px; }
  .subtitle { font-size: 13px; color: var(--text-secondary); margin: 0; }
  .theme-toggle {
    border: 1px solid var(--border); background: var(--surface-1); color: var(--text-secondary);
    border-radius: 8px; padding: 7px 12px; font-size: 12.5px; cursor: pointer;
  }
  .theme-toggle:hover { color: var(--text-primary); }

  .usage-guide {
    border: 1px solid var(--border); border-radius: 12px; background: var(--surface-1);
    margin-bottom: 16px; padding: 2px 16px;
  }
  .usage-guide summary {
    cursor: pointer; font-size: 13px; font-weight: 650; color: var(--text-secondary);
    padding: 11px 2px; list-style: none;
  }
  .usage-guide summary::-webkit-details-marker { display: none; }
  .usage-guide summary::before { content: '▸ '; display: inline-block; }
  .usage-guide[open] summary::before { content: '▾ '; }
  .usage-guide[open] summary { color: var(--text-primary); }
  .usage-guide .guide-body { font-size: 12.5px; color: var(--text-secondary); line-height: 1.75; padding: 2px 2px 14px; }
  .usage-guide .guide-body p { margin: 0 0 8px; }
  .usage-guide .guide-body b { color: var(--text-primary); }

  .tabs { display: flex; gap: 4px; margin-bottom: 18px; border-bottom: 1px solid var(--border); flex-wrap: wrap; }
  .tab-btn {
    font-family: inherit; font-size: 13.5px; font-weight: 600; color: var(--text-secondary);
    background: transparent; border: none; padding: 10px 16px; cursor: pointer;
    border-bottom: 2px solid transparent; margin-bottom: -1px;
  }
  .tab-btn:hover { color: var(--text-primary); }
  .tab-btn.active { color: var(--series-1); border-bottom-color: var(--series-1); }
  .tab-badge {
    display: inline-block; font-size: 9.5px; font-weight: 700; color: #ffffff;
    background: var(--series-1); border-radius: 999px; padding: 1px 6px; margin-left: 5px;
    vertical-align: 2px; letter-spacing: 0.02em;
  }

  .kpi-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 22px; }
  .stat-tile {
    background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px;
    padding: 16px 18px;
  }
  .stat-label { font-size: 12.5px; color: var(--text-secondary); margin-bottom: 8px; }
  .stat-value { font-size: 26px; font-weight: 650; letter-spacing: -0.02em; }
  .stat-delta { font-size: 12px; margin-top: 6px; display: flex; align-items: center; gap: 4px; }
  .stat-delta.good { color: var(--success-text); }
  .stat-delta.bad { color: var(--critical); }
  .stat-delta.flat { color: var(--text-muted); }

  .card {
    background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px;
    padding: 18px 20px 20px; margin-bottom: 18px;
  }
  .card-head { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; margin-bottom: 14px; flex-wrap: wrap; }
  .card-title { font-size: 14.5px; font-weight: 650; }
  .card-caption { font-size: 12px; color: var(--text-muted); }
  .link-btn {
    border: none; background: transparent; color: var(--series-1); font-size: 12px; cursor: pointer;
    padding: 2px 0; text-decoration: underline; text-underline-offset: 2px;
  }

  .filter-row {
    display: flex; align-items: center; gap: 12px; flex-wrap: wrap;
    background: var(--surface-1); border: 1px solid var(--border); border-radius: 12px;
    padding: 12px 16px; margin-bottom: 18px;
  }
  .filter-group { display: flex; align-items: center; gap: 6px; }
  .filter-group label { font-size: 12px; color: var(--text-secondary); white-space: nowrap; }
  .seg { display: flex; flex-wrap: wrap; border: 1px solid var(--border); border-radius: 8px; overflow: hidden; }
  .seg button {
    white-space: nowrap;
    font-family: inherit; font-size: 12.5px; padding: 6px 13px; border: none; cursor: pointer;
    background: var(--surface-1); color: var(--text-secondary); border-right: 1px solid var(--border);
  }
  .seg button:last-child { border-right: none; }
  .seg button.active { background: var(--series-1); color: #ffffff; }
  .seg button.year-btn { font-weight: 650; background: var(--page-plane); }
  .seg button.year-btn.year-active { background: var(--series-1-wash); color: var(--series-1); box-shadow: inset 0 -2px 0 var(--series-1); }

  /* Trend line chart */
  .trend-svg { width: 100%; height: auto; overflow: visible; }
  .trend-dot { cursor: pointer; }
  .trend-point-label { font-size: 11px; fill: var(--text-secondary); font-weight: 600; }
  .trend-month-label { font-size: 11.5px; fill: var(--text-muted); }
  .trend-gridline { stroke: var(--gridline); stroke-width: 1; }

  /* Bar rows (used inside expanded card detail) */
  .bar-row { display: grid; grid-template-columns: 100px 1fr 50px; align-items: center; gap: 8px; padding: 4px 0; }
  .bar-row .name { font-size: 12px; color: var(--text-secondary); text-align: right; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .bar-track { position: relative; height: 16px; }
  .bar-fill { position: absolute; left: 0; top: 2px; height: 12px; border-radius: 0 3px 3px 0; min-width: 3px; }
  .bar-row .val { font-size: 11.5px; color: var(--text-primary); font-variant-numeric: tabular-nums; }

  .legend-row { display: flex; gap: 16px; flex-wrap: wrap; margin-bottom: 10px; font-size: 12px; color: var(--text-secondary); }
  .legend-item { display: flex; align-items: center; gap: 6px; }
  .legend-dot { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }
  .legend-line { width: 14px; height: 2px; background: var(--text-secondary); display: inline-block; border-radius: 1px; }

  table.data-table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  table.data-table th {
    text-align: left; font-weight: 600; color: var(--text-secondary); font-size: 11.5px;
    padding: 7px 9px; border-bottom: 1px solid var(--border); white-space: nowrap;
  }
  table.data-table th.num, table.data-table td.num { text-align: right; font-variant-numeric: tabular-nums; }
  table.data-table td { padding: 6px 9px; border-bottom: 1px solid var(--gridline); vertical-align: middle; }
  table.data-table tbody tr:hover { background: var(--series-1-wash); }

  .status-pill { display: inline-flex; align-items: center; gap: 6px; font-size: 12px; white-space: nowrap; }
  .status-dot { width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0; display: inline-block; }

  .table-scroll { max-height: 320px; overflow-y: auto; overflow-x: auto; border: 1px solid var(--border); border-radius: 8px; }
  .table-scroll table.data-table { min-width: 420px; }
  .table-scroll table.data-table th { position: sticky; top: 0; background: var(--surface-1); z-index: 1; }

  .empty-note { font-size: 12.5px; color: var(--text-muted); padding: 18px 4px; text-align: center; }

  /* Auto-generated monthly summary */
  .summary-lead { font-size: 13px; line-height: 1.8; color: var(--text-primary); margin: 0; }
  .summary-block { margin-top: 16px; }
  .rank-row { display: flex; align-items: center; gap: 10px; font-size: 12.5px; padding: 6px 0; border-bottom: 1px solid var(--gridline); }
  .rank-num {
    width: 18px; height: 18px; border-radius: 50%; background: var(--series-1-wash); color: var(--series-1);
    font-size: 11px; font-weight: 700; display: flex; align-items: center; justify-content: center; flex-shrink: 0;
  }
  .rank-name { flex: 1; color: var(--text-primary); font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .rank-rate { font-variant-numeric: tabular-nums; font-weight: 650; }
  .rank-meta { font-size: 11px; color: var(--text-muted); white-space: nowrap; }
  .defect-row-clickable { cursor: pointer; border-radius: 6px; padding-left: 4px; padding-right: 4px; margin: 0 -4px; }
  .defect-row-clickable:hover { background: var(--series-1-wash); }
  .defect-row-clickable .val { display: flex; align-items: center; gap: 4px; justify-content: flex-end; }
  .defect-row-clickable .val .chev { font-size: 9px; color: var(--text-muted); }
  .defect-detail { padding: 2px 4px 10px; }

  /* Pareto chart (defect items) */
  .pareto-wrap { margin-top: 2px; }
  .pareto-svg { width: 100%; height: auto; overflow: visible; }
  .pareto-grid { stroke: var(--gridline); stroke-width: 1; }
  .pareto-axis-label { font-size: 10.5px; fill: var(--text-muted); }
  .pareto-cat-label { font-size: 11px; fill: var(--text-secondary); }
  .pareto-bar-clickable { cursor: pointer; }
  .pareto-bar-clickable:hover .pareto-bar-fill { opacity: 0.85; }
  .pareto-bar-hit { fill: transparent; }
  .pareto-direct-label { font-size: 11px; fill: var(--text-primary); font-weight: 600; }
  .pareto-eighty-label { font-size: 10px; fill: var(--text-muted); }

  footer.note { font-size: 11.5px; color: var(--text-muted); margin-top: 26px; line-height: 1.7; }

  /* Category status cards */
  .card-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
  .category-card { border: 1px solid var(--border); border-radius: 12px; background: var(--page-plane); overflow: hidden; }
  .category-card.expanded { grid-column: 1 / -1; }
  .card-summary { padding: 20px 22px; cursor: pointer; }
  .card-summary:hover { background: var(--series-1-wash); }
  .card-card-top { display: flex; align-items: center; gap: 9px; margin-bottom: 12px; }
  .status-dot-lg { width: 15px; height: 15px; border-radius: 50%; flex-shrink: 0; }
  .card-name { font-size: 16px; font-weight: 600; color: var(--text-primary); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .card-rate { font-size: 34px; font-weight: 650; letter-spacing: -0.02em; margin-bottom: 4px; font-variant-numeric: normal; }
  .card-delta-row { min-height: 20px; margin-bottom: 10px; font-size: 13px; }
  .card-spark { display: block; width: 100%; height: 40px; margin-bottom: 10px; }
  .card-meta { font-size: 13px; color: var(--text-muted); }
  .card-detail { padding: 6px 22px 22px; border-top: 1px solid var(--border); }
  .card-detail-title { font-size: 13px; font-weight: 650; color: var(--text-secondary); margin-bottom: 6px; }
  .anomaly-row { display: flex; align-items: center; gap: 8px; font-size: 12px; padding: 4px 0; border-bottom: 1px solid var(--gridline); }
  .anomaly-pd { color: var(--text-secondary); flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .anomaly-rate { font-variant-numeric: tabular-nums; font-weight: 600; }

  @media (max-width: 760px) {
    .kpi-row { grid-template-columns: repeat(2, 1fr); }
  }
</style>
</head>
<body>
<div class="wrap">

  <header class="top">
    <div>
      <h1>Q14 產品品質儀表板</h1>
      <p class="subtitle" id="subtitleNote">依類型檢視,聚焦趨勢與大類健康狀態</p>
    </div>
    <button class="theme-toggle" id="themeToggle" type="button">切換深色模式</button>
  </header>

  <details class="usage-guide" id="usageGuide">
    <summary>使用說明</summary>
    <div class="guide-body">
      <p><b>分頁:</b>「總覽」呈現全部類型彙總;其餘分頁依產品類型(半成品/成品/物料/樣品/重工)各自呈現不良率趨勢與大類健康狀態。<b>半成品</b>涵蓋成型、加工段製程,是目前重點關注的分頁;<b>成品</b>則為包裝段製程。</p>
      <p><b>當月焦點:</b>點選上方的月份按鈕,或直接點選趨勢圖上的資料點,可切換要檢視的月份,KPI 與下方健康狀態卡片會同步更新。</p>
      <p><b>不良分析摘要:</b>依目前分頁與「當月焦點」自動產生,內容包含:整體不良率較前月的變化、表現最差大類排行(標示「n=」代表樣本數偏少僅供參考)、跨大類彙總的不良項目柏拉圖(長條=佔比、折線=累計百分比;列出累計達 80% 的不良項目,其餘歸類為「其他」),以及依不良率排序的異常工單清單。點擊柏拉圖中的長條,可展開該不良原因前 3 名的工單明細。</p>
      <p><b>不良率定義:</b>本儀表板的不良率一律採用公司 Excel 報表的算法 = 不良數 ÷(完工量 + 不良數),工單、大類、次類與整體數字都用同一套算法。</p>
      <p><b>大類健康狀態卡片:</b>顏色代表當月不良率等級(綠色正常、黃色需留意、橘色偏高、紅色嚴重);點擊卡片可展開該大類的不良項目柏拉圖、當月異常工單,以及次類細項(依代碼自動對照名稱顯示)。標示「n=」的卡片代表當月工單數偏少,數字僅供參考。</p>
    </div>
  </details>

  <nav class="tabs" id="tabNav"></nav>

  <div class="filter-row">
    <div class="filter-group">
      <label>當月焦點</label>
      <div class="seg" id="monthSeg"></div>
    </div>
    <span class="card-caption" id="scopeNote"></span>
  </div>

  <section class="kpi-row" id="kpiRow"></section>

  <section class="card" id="summaryCard">
    <div class="card-head">
      <div>
        <div class="card-title" id="summaryTitle">不良分析摘要</div>
        <div class="card-caption">依目前分頁與「當月焦點」自動產生</div>
      </div>
    </div>
    <div id="summaryBody"></div>
  </section>

  <section class="card">
    <div class="card-head">
      <div>
        <div class="card-title" id="trendTitle">不良率趨勢</div>
        <div class="card-caption">點選任一資料點可切換上方「當月焦點」</div>
      </div>
    </div>
    <div id="heroTrend" style="position:relative;"></div>
    <div id="trendEmptyNote" class="empty-note" style="display:none;"></div>
  </section>

  <section class="card">
    <div class="card-head">
      <div>
        <div class="card-title">大類健康狀態</div>
        <div class="card-caption">依當月不良率高到低排序;點卡片可展開不良明細、異常工單與次類資料</div>
      </div>
    </div>
    <div class="legend-row" id="statusLegend"></div>
    <div class="card-grid" id="cardGrid"></div>
  </section>

  <footer class="note" id="footerNote"></footer>

</div>

<script id="dashboard-data" type="application/json">__DATA_JSON__</script>
<script>
const DATA = JSON.parse(document.getElementById('dashboard-data').textContent);
const MONTHS = DATA.months;
const YEARS = Array.from(new Set(MONTHS.map(m => m.slice(0, 4))));
const MULTI_YEAR = YEARS.length > 1;  // 資料跨年度時,月份一律帶年份,避免出現兩個「1月」
const MSHORT = Object.fromEntries(MONTHS.map(m => [m, `${parseInt(m.slice(5), 10)}月`]));
const MLABEL = Object.fromEntries(MONTHS.map(m => [m,
  MULTI_YEAR ? `${m.slice(0, 4)}年${parseInt(m.slice(5), 10)}月` : ((DATA.month_display || {})[m] || MSHORT[m])]));
const SUBCAT_NAMES = DATA.subcategory_names || {};

const TYPE_PRIORITY = ['半成品', '成品', '物料', '樣品', '重工'];
const existingTypes = new Set(DATA.work_orders.map(w => w.type));
const orderedTypes = [
  ...TYPE_PRIORITY.filter(t => existingTypes.has(t)),
  ...Array.from(existingTypes).filter(t => !TYPE_PRIORITY.includes(t)).sort(),
];
const TABS = ['overview', ...orderedTypes];
const TAB_LABEL = { overview: '總覽' };
orderedTypes.forEach(t => { TAB_LABEL[t] = t; });
const PROCESS_NOTE = { '半成品': '製程範圍:成型、加工段', '成品': '製程範圍:包裝段' };

const state = {
  activeTab: 'overview',
  focusMonth: MONTHS[MONTHS.length - 1],
  expandedCat: {},   // tab -> category name currently expanded (or undefined)
  subShown: {},       // "tab|category" -> bool
  expandedDefect: {}, // tab -> defect name currently expanded in summary (or undefined)
  expandedCardDefect: {}, // "tab|category" -> defect name currently expanded in card detail (or undefined)
};

function fmtInt(n) { return Math.round(n).toLocaleString('zh-Hant'); }
function fmtRate(n) { return (Math.round(n * 100) / 100).toFixed(2) + '%'; }
function fmtPct1(n) { return (Math.round(n * 10) / 10).toFixed(1) + '%'; }

function statusForRate(rate) {
  if (rate <= 1) return { level: 'good', color: 'var(--good)', label: '正常' };
  if (rate <= 5) return { level: 'warning', color: 'var(--warning)', label: '需留意' };
  if (rate <= 15) return { level: 'serious', color: 'var(--serious)', label: '偏高' };
  return { level: 'critical', color: 'var(--critical)', label: '嚴重' };
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}
function truncateLabel(s, maxChars) {
  const str = String(s);
  return str.length > maxChars ? str.slice(0, maxChars) + '…' : str;
}

// ---------- derived data ----------
function ordersForMonth(month) {
  return DATA.work_orders.filter(w => w.month === month);
}
function applyType(rows, type) {
  return type === 'all' ? rows : rows.filter(w => w.type === type);
}
function applyCategory(rows, cat) {
  return cat === 'all' ? rows : rows.filter(w => w.category === cat);
}
function aggregate(rows) {
  const completed = rows.reduce((a, r) => a + r.completed, 0);
  const bad = rows.reduce((a, r) => a + r.bad, 0);
  // 不良率 = 不良數 ÷ (完工量 + 不良數),與公司 Excel 報表的「當月不良率」算法一致
  return { completed, bad, rate: (completed + bad) ? (bad / (completed + bad) * 100) : 0, count: rows.length };
}
function categoryAgg(month, type) {
  const rows = applyType(ordersForMonth(month), type);
  const groups = {};
  rows.forEach(r => {
    if (!groups[r.category]) groups[r.category] = [];
    groups[r.category].push(r);
  });
  return Object.entries(groups).map(([category, rs]) => {
    const a = aggregate(rs);
    return { category, ...a };
  }).sort((a, b) => b.rate - a.rate);
}
function defectAgg(rows) {
  const totals = {};
  rows.forEach(r => {
    Object.entries(r.defects).forEach(([name, cnt]) => {
      totals[name] = (totals[name] || 0) + cnt;
    });
  });
  return Object.entries(totals).map(([defect, count]) => ({ defect, count })).sort((a, b) => b.count - a.count);
}
function currentTypeKey() { return state.activeTab === 'overview' ? 'all' : state.activeTab; }
function topOrdersForDefect(rows, defectName, n) {
  return rows
    .filter(r => (r.defects[defectName] || 0) > 0)
    .slice()
    .sort((a, b) => (b.defects[defectName] || 0) - (a.defects[defectName] || 0))
    .slice(0, n);
}

// ---------- Pareto chart (bars = share of total, line = cumulative %, single 0-100% axis) ----------
function roundedTopRectPath(x, y, w, h, r) {
  const rr = Math.max(0, Math.min(r, h, w / 2));
  const top = y, bottom = y + h, left = x, right = x + w;
  if (rr <= 0.5) {
    return `M ${left} ${bottom} L ${left} ${top} L ${right} ${top} L ${right} ${bottom} Z`;
  }
  return `M ${left} ${bottom} L ${left} ${top + rr} Q ${left} ${top} ${left + rr} ${top} L ${right - rr} ${top} Q ${right} ${top} ${right} ${top + rr} L ${right} ${bottom} Z`;
}

function buildParetoChart(items, opts) {
  if (!items.length) return '<div class="empty-note">當月無不良紀錄</div>';
  const total = items.reduce((a, d) => a + d.count, 0) || 1;
  let cum = 0;
  const data = items.map(d => {
    cum += d.count;
    return { ...d, pct: d.count / total * 100, cumPct: cum / total * 100 };
  });

  const n = data.length;
  const bandW = 92, barW = 24;
  const padL = 40, padR = 14, padT = 26, padB = 44;
  const plotH = 164;
  const W = padL + padR + n * bandW;
  const H = padT + plotH + padB;
  const xC = i => padL + i * bandW + bandW / 2;
  const yFor = pct => padT + plotH - (plotH * Math.min(100, pct) / 100);
  const plotBottom = padT + plotH;

  let grid = '';
  for (let p = 0; p <= 100; p += 20) {
    const yy = yFor(p);
    grid += `<line x1="${padL}" y1="${yy.toFixed(1)}" x2="${W - padR}" y2="${yy.toFixed(1)}" class="pareto-grid" pointer-events="none"></line>`;
    grid += `<text x="${padL - 8}" y="${(yy + 3.5).toFixed(1)}" text-anchor="end" class="pareto-axis-label" pointer-events="none">${p}%</text>`;
  }

  const bars = data.map((d, i) => {
    const barH = Math.max(1, plotH * d.pct / 100);
    const bx = xC(i) - barW / 2;
    const by = plotBottom - barH;
    const path = roundedTopRectPath(bx, by, barW, barH, 4);
    const clickable = !d.isOther;
    const title = `${escapeHtml(d.label)}:${fmtInt(d.count)} 件・佔比 ${fmtPct1(d.pct)}・累計 ${fmtPct1(d.cumPct)}`;
    const catLabel = d.isOther ? d.label : truncateLabel(d.label, 6);
    const isFirst = i === 0;
    const directLabel = isFirst
      ? `<text x="${xC(i).toFixed(1)}" y="${(by - 8).toFixed(1)}" text-anchor="middle" class="pareto-direct-label" pointer-events="none">${fmtPct1(d.pct)}</text>`
      : '';
    return `
      <g class="${clickable ? 'pareto-bar-clickable' : ''}" ${clickable ? `data-defect="${escapeHtml(d.label)}" data-group="${escapeHtml(opts.group)}" tabindex="0" role="button" aria-label="${title}"` : ''}>
        <title>${title}</title>
        ${clickable ? `<rect class="pareto-bar-hit" x="${(xC(i) - bandW / 2).toFixed(1)}" y="${padT}" width="${bandW}" height="${plotH}"></rect>` : ''}
        <path class="pareto-bar-fill" d="${path}" fill="var(--series-1)"></path>
        ${directLabel}
        <text x="${xC(i).toFixed(1)}" y="${(plotBottom + 16).toFixed(1)}" text-anchor="middle" class="pareto-cat-label"><title>${escapeHtml(d.label)}</title>${escapeHtml(catLabel)}</text>
      </g>`;
  }).join('');

  // cumulative line
  let linePath = '';
  data.forEach((d, i) => {
    linePath += `${i === 0 ? 'M' : 'L'} ${xC(i).toFixed(1)} ${yFor(d.cumPct).toFixed(1)} `;
  });
  const lineDots = data.map((d, i) => `<circle cx="${xC(i).toFixed(1)}" cy="${yFor(d.cumPct).toFixed(1)}" r="4" fill="var(--text-secondary)" stroke="var(--surface-1)" stroke-width="2" pointer-events="none"></circle>`).join('');

  // selective label: first point where cumulative crosses 80%
  let eightyLabel = '';
  const crossIdx = data.findIndex(d => d.cumPct >= 80);
  if (crossIdx >= 0) {
    const cx = xC(crossIdx), cy = yFor(data[crossIdx].cumPct);
    eightyLabel = `<text x="${cx.toFixed(1)}" y="${(cy - 10).toFixed(1)}" text-anchor="middle" class="pareto-eighty-label" pointer-events="none">累計 ${fmtPct1(data[crossIdx].cumPct)}</text>`;
  }

  const legend = `<div class="legend-row">
    <span class="legend-item"><span class="legend-dot" style="background:var(--series-1)"></span>不良占比(長條)</span>
    <span class="legend-item"><span class="legend-line"></span>累計百分比(折線)</span>
  </div>`;

  return `
    <div class="pareto-wrap" data-paretogroup="${escapeHtml(opts.group)}">
      ${legend}
      <svg class="pareto-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="不良項目柏拉圖">
        ${grid}
        ${bars}
        <path d="${linePath}" fill="none" stroke="var(--text-secondary)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" pointer-events="none"></path>
        ${lineDots}
        ${eightyLabel}
      </svg>
    </div>`;
}

// ---------- Tabs & month selector ----------
function renderTabNav() {
  const el = document.getElementById('tabNav');
  el.innerHTML = TABS.map(t => {
    const badge = t === '半成品' ? '<span class="tab-badge">重點</span>' : '';
    return `<button class="tab-btn ${state.activeTab === t ? 'active' : ''}" data-tab="${escapeHtml(t)}" type="button">${escapeHtml(TAB_LABEL[t])}${badge}</button>`;
  }).join('');
  el.querySelectorAll('button').forEach(b => {
    b.addEventListener('click', () => setActiveTab(b.dataset.tab));
  });
}
function setActiveTab(tab) {
  state.activeTab = tab;
  renderAll();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
function renderMonthSeg() {
  const el = document.getElementById('monthSeg');
  let html = '', months = MONTHS;
  if (MULTI_YEAR) {
    // 跨年度:先選年份,再選該年的月份
    const fy = state.focusMonth.slice(0, 4);
    months = MONTHS.filter(m => m.startsWith(fy));
    html = YEARS.map(y => `<button data-year="${y}" class="year-btn ${y === fy ? 'year-active' : ''}">${y}年</button>`).join('');
  }
  html += months.map(m =>
    `<button data-month="${m}" class="${state.focusMonth === m ? 'active' : ''}">${MULTI_YEAR ? MSHORT[m] : MLABEL[m]}</button>`
  ).join('');
  el.innerHTML = html;
  el.querySelectorAll('button[data-month]').forEach(b => {
    b.addEventListener('click', () => { state.focusMonth = b.dataset.month; renderAll(); });
  });
  el.querySelectorAll('button[data-year]').forEach(b => {
    b.addEventListener('click', () => {
      const same = `${b.dataset.year}-${state.focusMonth.slice(5)}`;
      const inYear = MONTHS.filter(m => m.startsWith(b.dataset.year));
      state.focusMonth = MONTHS.includes(same) ? same : inYear[inYear.length - 1];
      renderAll();
    });
  });
}
function renderScopeNote() {
  const label = state.activeTab === 'overview' ? '全部類型' : `類型:${state.activeTab}`;
  const note = PROCESS_NOTE[state.activeTab] ? `(${PROCESS_NOTE[state.activeTab]})` : '';
  document.getElementById('scopeNote').textContent = `目前顯示 — ${label}${note}`;
}
function fmtMonthFull(m) {
  const [y, mm] = m.split('-');
  return `${y}年${parseInt(mm, 10)}月`;
}
function renderSubtitle() {
  const el = document.getElementById('subtitleNote');
  if (!MONTHS.length) { el.textContent = '依類型檢視,聚焦趨勢與大類健康狀態'; return; }
  const firstM = MONTHS[0], lastM = MONTHS[MONTHS.length - 1];
  const fy = firstM.split('-')[0], ly = lastM.split('-')[0];
  let range;
  if (MONTHS.length === 1) { range = fmtMonthFull(firstM); }
  else if (fy === ly) { range = `${fy}年${parseInt(firstM.split('-')[1], 10)}–${parseInt(lastM.split('-')[1], 10)}月`; }
  else { range = `${fmtMonthFull(firstM)} – ${fmtMonthFull(lastM)}`; }
  el.textContent = `資料範圍:${range}・依類型檢視,聚焦趨勢與大類健康狀態`;
}

// ---------- KPI ----------
function renderKPI() {
  const typeKey = currentTypeKey();
  const idx = MONTHS.indexOf(state.focusMonth);
  const rows = applyType(ordersForMonth(state.focusMonth), typeKey);
  const cur = aggregate(rows);
  const el = document.getElementById('kpiRow');

  if (cur.count === 0) {
    el.innerHTML = `<div class="empty-note" style="grid-column:1/-1;">${MLABEL[state.focusMonth]}「${escapeHtml(TAB_LABEL[state.activeTab])}」沒有工單資料,可切換上方月份查看。</div>`;
    return;
  }

  let prevDeltaHtml = '';
  if (idx > 0) {
    const prevRows = applyType(ordersForMonth(MONTHS[idx - 1]), typeKey);
    const prev = aggregate(prevRows);
    if (prev.count > 0) {
      const diff = cur.rate - prev.rate;
      const cls = Math.abs(diff) < 0.01 ? 'flat' : (diff > 0 ? 'bad' : 'good');
      const arrow = diff > 0 ? '↑' : (diff < 0 ? '↓' : '→');
      prevDeltaHtml = `<div class="stat-delta ${cls}">${arrow} 較${MLABEL[MONTHS[idx-1]]}${diff>=0?'+':''}${diff.toFixed(2)} 個百分點</div>`;
    }
  }
  const tiles = [
    { label: `${MLABEL[state.focusMonth]}完工量`, value: fmtInt(cur.completed), delta: '' },
    { label: `${MLABEL[state.focusMonth]}不良數`, value: fmtInt(cur.bad), delta: '' },
    { label: `${MLABEL[state.focusMonth]}不良率`, value: fmtRate(cur.rate), delta: prevDeltaHtml },
    { label: `${MLABEL[state.focusMonth]}工單數`, value: fmtInt(cur.count), delta: '' },
  ];
  el.innerHTML = tiles.map(t => `
    <div class="stat-tile">
      <div class="stat-label">${t.label}</div>
      <div class="stat-value">${t.value}</div>
      ${t.delta}
    </div>
  `).join('');
}

// ---------- Auto-generated monthly summary ----------
function buildDefectOrdersHtml(rows, defectName, showCategory) {
  const ORDER_N = 3;
  const top = topOrdersForDefect(rows, defectName, ORDER_N);
  const rowsHtml = top.length ? top.map(r => {
    const s = statusForRate(r.rate);
    const label = showCategory ? `${escapeHtml(r.category)} · ${escapeHtml(r.pd)} · ${escapeHtml(r.product)}` : `${escapeHtml(r.pd)} · ${escapeHtml(r.product)}`;
    return `<div class="anomaly-row">
      <span class="status-dot" style="background:${s.color}"></span>
      <span class="anomaly-pd">${label}</span>
      <span class="anomaly-rate">${fmtInt(r.defects[defectName])} 件・整單不良率 ${fmtRate(r.rate)}</span>
    </div>`;
  }).join('') : '<div class="empty-note">找不到相關工單</div>';
  return `<div class="defect-detail">
    <div class="card-detail-title" style="font-size:12px;margin-bottom:4px;">「${escapeHtml(defectName)}」前 ${top.length} 名工單</div>
    ${rowsHtml}
  </div>`;
}

function renderSummary() {
  const typeKey = currentTypeKey();
  const scopeLabel = state.activeTab === 'overview' ? '全部類型' : state.activeTab;
  const idx = MONTHS.indexOf(state.focusMonth);
  const scopedRows = applyType(ordersForMonth(state.focusMonth), typeKey);
  const cur = aggregate(scopedRows);

  document.getElementById('summaryTitle').textContent = `${MLABEL[state.focusMonth]}「${scopeLabel}」不良分析摘要`;
  const body = document.getElementById('summaryBody');

  if (cur.count === 0) {
    body.innerHTML = `<div class="empty-note">${MLABEL[state.focusMonth]}「${escapeHtml(scopeLabel)}」沒有工單資料,無法產生摘要。</div>`;
    return;
  }

  // 1) 整體不良率與趨勢
  let leadHtml;
  if (idx > 0) {
    const prev = aggregate(applyType(ordersForMonth(MONTHS[idx - 1]), typeKey));
    if (prev.count > 0) {
      const diff = cur.rate - prev.rate;
      const absDiff = Math.abs(diff).toFixed(2);
      const trendWord = Math.abs(diff) < 0.01 ? '持平' : (diff > 0 ? `上升 ${absDiff} 個百分點` : `下降 ${absDiff} 個百分點`);
      const trendColor = Math.abs(diff) < 0.01 ? 'var(--text-muted)' : (diff > 0 ? 'var(--critical)' : 'var(--success-text)');
      leadHtml = `${MLABEL[state.focusMonth]}「${escapeHtml(scopeLabel)}」不良率為 <b>${fmtRate(cur.rate)}</b>,較${MLABEL[MONTHS[idx-1]]}(${fmtRate(prev.rate)})<b style="color:${trendColor}">${trendWord}</b>。本月共完工 ${fmtInt(cur.completed)} 件,其中不良 ${fmtInt(cur.bad)} 件,涉及 ${fmtInt(cur.count)} 張工單。`;
    } else {
      leadHtml = `${MLABEL[state.focusMonth]}「${escapeHtml(scopeLabel)}」不良率為 <b>${fmtRate(cur.rate)}</b>(${MLABEL[MONTHS[idx-1]]}此範圍無資料,無法比較)。本月共完工 ${fmtInt(cur.completed)} 件,其中不良 ${fmtInt(cur.bad)} 件,涉及 ${fmtInt(cur.count)} 張工單。`;
    }
  } else {
    leadHtml = `${MLABEL[state.focusMonth]}「${escapeHtml(scopeLabel)}」不良率為 <b>${fmtRate(cur.rate)}</b>。目前為資料起始月份,尚無前月數據可比較。本月共完工 ${fmtInt(cur.completed)} 件,其中不良 ${fmtInt(cur.bad)} 件,涉及 ${fmtInt(cur.count)} 張工單。`;
  }

  // 2) 表現最差大類排行(含低樣本數標記)
  const RANK_N = 3;
  const catRows = categoryAgg(state.focusMonth, typeKey).slice(0, RANK_N);
  const rankHtml = catRows.length ? catRows.map((r, i) => {
    const lowSample = r.count < 10;
    return `<div class="rank-row">
      <span class="rank-num">${i + 1}</span>
      <span class="rank-name">${escapeHtml(r.category)}</span>
      <span class="rank-rate" style="color:${statusForRate(r.rate).color}">${fmtRate(r.rate)}</span>
      <span class="rank-meta">n=${fmtInt(r.count)}${lowSample ? '(樣本偏少,僅供參考)' : ''}</span>
    </div>`;
  }).join('') : '<div class="empty-note">當月無大類資料</div>';

  // 3) 不良項目柏拉圖(跨大類彙總;長條=佔比,折線=累計百分比;列出累計達80%的不良項目,其餘歸類為「其他」;可點擊展開該項目前幾名工單)
  const PARETO_THRESHOLD = 80;
  const defects = defectAgg(scopedRows);
  const defectTotal = defects.reduce((a, d) => a + d.count, 0) || 1;
  let cumCount = 0;
  let cutIdx = defects.length;
  for (let i = 0; i < defects.length; i++) {
    cumCount += defects[i].count;
    if (cumCount / defectTotal * 100 >= PARETO_THRESHOLD) { cutIdx = i + 1; break; }
  }
  const topDefects = defects.slice(0, cutIdx);
  const restDefects = defects.slice(cutIdx);
  const restSum = restDefects.reduce((a, d) => a + d.count, 0);
  const paretoItems = topDefects.map(d => ({ label: d.defect, count: d.count, isOther: false }));
  if (restSum > 0) paretoItems.push({ label: `其他 ${restDefects.length} 項`, count: restSum, isOther: true });
  const defectChartHtml = buildParetoChart(paretoItems, { group: 'summary' });
  const openDefect = state.expandedDefect[state.activeTab];
  const openDetailHtml = openDefect ? buildDefectOrdersHtml(scopedRows, openDefect, true) : '';

  // 4) 異常工單(跨大類,依不良率排序)
  const ANOM_N = 5;
  const anomalies = scopedRows.filter(r => r.bad > 0).slice().sort((a, b) => b.rate - a.rate).slice(0, ANOM_N);
  const anomalyHtml = anomalies.length ? anomalies.map(r => {
    const s = statusForRate(r.rate);
    return `<div class="anomaly-row">
      <span class="status-dot" style="background:${s.color}"></span>
      <span class="anomaly-pd">${escapeHtml(r.category)} · ${escapeHtml(r.pd)} · ${escapeHtml(r.product)}</span>
      <span class="anomaly-rate">${fmtRate(r.rate)}</span>
    </div>`;
  }).join('') : '<div class="empty-note">本月此範圍沒有異常工單</div>';

  body.innerHTML = `
    <p class="summary-lead">${leadHtml}</p>
    <div class="summary-block">
      <div class="card-detail-title">表現最差大類 Top ${catRows.length}</div>
      ${rankHtml}
    </div>
    <div class="summary-block">
      <div class="card-detail-title">不良項目柏拉圖(「${escapeHtml(scopeLabel)}」跨大類彙總)</div>
      ${defectChartHtml}
      ${openDetailHtml}
    </div>
    <div class="summary-block">
      <div class="card-detail-title">異常工單 前 ${anomalies.length} 筆(「${escapeHtml(scopeLabel)}」,依不良率排序)</div>
      ${anomalyHtml}
    </div>`;

  body.querySelectorAll('.pareto-bar-clickable').forEach(el => {
    const activate = () => {
      const name = el.dataset.defect;
      const cur2 = state.expandedDefect[state.activeTab];
      state.expandedDefect[state.activeTab] = (cur2 === name) ? null : name;
      renderSummary();
    };
    el.addEventListener('click', activate);
    el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); activate(); } });
  });
}

// ---------- Hero trend (single line, gaps where a type has no data that month) ----------
function niceAxis(maxVal, targetSteps) {
  if (maxVal <= 0) return { step: 1, max: targetSteps };
  const rough = maxVal / targetSteps;
  const mag = Math.pow(10, Math.floor(Math.log10(rough)));
  const norm = rough / mag;
  let niceNorm;
  if (norm < 1.5) niceNorm = 1;
  else if (norm < 3) niceNorm = 2;
  else if (norm < 7) niceNorm = 5;
  else niceNorm = 10;
  const step = niceNorm * mag;
  let max = step * targetSteps;
  while (max < maxVal) max += step;
  return { step, max };
}

function renderHeroTrend() {
  const typeKey = currentTypeKey();
  document.getElementById('trendTitle').textContent =
    `${state.activeTab === 'overview' ? '全部類型' : state.activeTab} 不良率趨勢`;

  const pts = MONTHS.map(m => {
    const rows = applyType(ordersForMonth(m), typeKey);
    return rows.length ? aggregate(rows).rate : null;
  });
  const chartEl = document.getElementById('heroTrend');
  const noticeEl = document.getElementById('trendEmptyNote');
  const vals = pts.filter(v => v !== null);
  if (!vals.length) {
    noticeEl.style.display = 'block';
    noticeEl.textContent = '此類型目前沒有任何月份的資料。';
    chartEl.innerHTML = '';
    return;
  }
  noticeEl.style.display = 'none';

  const w = 1100, h = MULTI_YEAR ? 236 : 220, padL = 46, padR = 30, padT = 26, padB = MULTI_YEAR ? 50 : 34;
  const manyMonths = MONTHS.length > 12;  // 月份多時,省略「(焦點)」字樣與部分數值標籤,避免文字擠在一起
  const plotW = w - padL - padR, plotH = h - padT - padB;
  const rawMax = Math.max(...vals, 0.01) * 1.15;
  const { step: axisStep, max: maxRate } = niceAxis(rawMax, 4);
  const insetX = 28; // 讓第一個/最後一個資料點的數值標籤不會壓到左側座標軸文字
  const x = i => padL + insetX + ((plotW - 2 * insetX) * i / Math.max(1, MONTHS.length - 1));
  const y = v => padT + plotH - (plotH * v / maxRate);

  let gridlines = '';
  for (let val = 0; val <= maxRate + 1e-9; val += axisStep) {
    const yy = y(val);
    gridlines += `<line class="trend-gridline" x1="${padL}" y1="${yy}" x2="${w - padR}" y2="${yy}"></line>`;
    gridlines += `<text x="${padL - 10}" y="${yy + 4}" text-anchor="end" font-size="11" fill="var(--text-muted)">${val.toFixed(1)}%</text>`;
  }

  let d = ''; let started = false;
  pts.forEach((v, i) => {
    if (v === null) { started = false; return; }
    d += `${started ? 'L' : 'M'} ${x(i).toFixed(1)} ${y(v).toFixed(1)} `;
    started = true;
  });

  let dots = pts.map((v, i) => {
    const isFocus = MONTHS[i] === state.focusMonth;
    const isYearStart = MULTI_YEAR && (i === 0 || MONTHS[i].endsWith('-01'));
    const monthLabel = `<text class="trend-month-label" x="${x(i).toFixed(1)}" y="${h - (MULTI_YEAR ? 26 : 10)}" text-anchor="middle" ${isFocus && manyMonths ? 'style="fill:var(--text-primary);font-weight:700"' : ''}>${MULTI_YEAR ? MSHORT[MONTHS[i]] : MLABEL[MONTHS[i]]}${isFocus && !manyMonths ? '（焦點）' : ''}</text>`
      + (isYearStart ? `<text x="${x(i).toFixed(1)}" y="${h - 8}" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--text-secondary)">${MONTHS[i].slice(0, 4)}年</text>` : '')
      + (MULTI_YEAR && i > 0 && MONTHS[i].endsWith('-01') ? `<line x1="${((x(i) + x(i - 1)) / 2).toFixed(1)}" x2="${((x(i) + x(i - 1)) / 2).toFixed(1)}" y1="${padT - 6}" y2="${h - 4}" stroke="var(--baseline)" stroke-dasharray="3 4"></line>` : '');
    if (v === null) {
      return `<g class="trend-dot" data-month="${MONTHS[i]}" tabindex="0" role="button" aria-label="${MLABEL[MONTHS[i]]} 無資料">
        <circle cx="${x(i).toFixed(1)}" cy="${y(0).toFixed(1)}" r="16" fill="transparent"></circle>
        ${monthLabel}
      </g>`;
    }
    const r = isFocus ? 7 : 5;
    return `
      <g class="trend-dot" data-month="${MONTHS[i]}" tabindex="0" role="button" aria-label="${MLABEL[MONTHS[i]]} 不良率 ${fmtRate(v)}">
        <circle cx="${x(i).toFixed(1)}" cy="${y(v).toFixed(1)}" r="16" fill="transparent"></circle>
        <circle cx="${x(i).toFixed(1)}" cy="${y(v).toFixed(1)}" r="${r}" fill="var(--series-1)" stroke="var(--surface-1)" stroke-width="2"></circle>
        ${(!manyMonths || isFocus || i === 0 || i === MONTHS.length - 1) ? `<text class="trend-point-label" x="${x(i).toFixed(1)}" y="${y(v).toFixed(1) - 14}" text-anchor="middle">${fmtRate(v)}</text>` : ''}
        ${monthLabel}
      </g>`;
  }).join('');

  chartEl.innerHTML = `
    <svg class="trend-svg" viewBox="0 0 ${w} ${h}" role="img" aria-label="不良率趨勢折線圖">
      ${gridlines}
      <path d="${d}" fill="none" stroke="var(--series-1)" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"></path>
      ${dots}
    </svg>
  `;
  chartEl.querySelectorAll('.trend-dot').forEach(dot => {
    dot.addEventListener('click', () => { state.focusMonth = dot.dataset.month; renderAll(); });
    dot.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { state.focusMonth = dot.dataset.month; renderAll(); } });
  });
}

// ---------- Status legend ----------
function renderStatusLegend() {
  const items = [
    { label: '正常 (≤1%)', color: 'var(--good)' },
    { label: '需留意 (1–5%)', color: 'var(--warning)' },
    { label: '偏高 (5–15%)', color: 'var(--serious)' },
    { label: '嚴重 (>15%)', color: 'var(--critical)' },
  ];
  document.getElementById('statusLegend').innerHTML = items.map(i =>
    `<span class="legend-item"><span class="legend-dot" style="background:${i.color}"></span>${i.label}</span>`
  ).join('');
}

// ---------- Sparkline ----------
function sparklineSvg(points) {
  const w = 140, h = 40, pad = 4;
  const vals = points.filter(v => v !== null);
  if (!vals.length) return `<svg class="card-spark" viewBox="0 0 ${w} ${h}"></svg>`;
  const max = Math.max(...vals, 0.01) * 1.2;
  const n = points.length;
  const x = i => pad + (w - 2 * pad) * i / (n - 1);
  const y = v => h - pad - (h - 2 * pad) * v / max;
  let d = ''; let started = false;
  points.forEach((v, i) => {
    if (v === null) { started = false; return; }
    d += `${started ? 'L' : 'M'} ${x(i).toFixed(1)} ${y(v).toFixed(1)} `;
    started = true;
  });
  const dots = points.map((v, i) => {
    if (v === null) return '';
    const r = i === n - 1 ? 4 : 2.6;
    const op = i === n - 1 ? '1' : '0.55';
    return `<circle cx="${x(i).toFixed(1)}" cy="${y(v).toFixed(1)}" r="${r}" fill="var(--series-1)" opacity="${op}"></circle>`;
  }).join('');
  return `<svg class="card-spark" viewBox="0 0 ${w} ${h}" aria-hidden="true"><path d="${d}" fill="none" stroke="var(--series-1)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"></path>${dots}</svg>`;
}

// ---------- Category status cards ----------
function renderCardGrid() {
  const typeKey = currentTypeKey();
  const rows = categoryAgg(state.focusMonth, typeKey);
  const grid = document.getElementById('cardGrid');

  if (!rows.length) {
    grid.innerHTML = `<div class="empty-note" style="grid-column:1/-1;">${MLABEL[state.focusMonth]}「${escapeHtml(TAB_LABEL[state.activeTab])}」沒有工單資料,可切換上方月份查看。</div>`;
    return;
  }

  grid.innerHTML = rows.map(row => cardHtml(row, typeKey)).join('');

  grid.querySelectorAll('.card-summary').forEach(el => {
    el.addEventListener('click', () => {
      const cat = el.dataset.category;
      const cur = state.expandedCat[state.activeTab];
      state.expandedCat[state.activeTab] = (cur === cat) ? null : cat;
      renderCardGrid();
    });
  });
  grid.querySelectorAll('.pareto-bar-clickable').forEach(el => {
    const activate = () => {
      const catKey = el.dataset.group;
      const name = el.dataset.defect;
      const cur = state.expandedCardDefect[catKey];
      state.expandedCardDefect[catKey] = (cur === name) ? null : name;
      renderCardGrid();
    };
    el.addEventListener('click', activate);
    el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); activate(); } });
  });
  grid.querySelectorAll('.sub-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const k = btn.dataset.subkey;
      state.subShown[k] = !state.subShown[k];
      renderCardGrid();
    });
  });
}

function cardHtml(row, typeKey) {
  const st = statusForRate(row.rate);
  const idx = MONTHS.indexOf(state.focusMonth);
  const pts = MONTHS.map(m => {
    const r2 = applyCategory(applyType(ordersForMonth(m), typeKey), row.category);
    return r2.length ? aggregate(r2).rate : null;
  });
  let deltaHtml = '';
  if (idx > 0 && pts[idx] !== null && pts[idx - 1] !== null) {
    const diff = pts[idx] - pts[idx - 1];
    const cls = Math.abs(diff) < 0.01 ? 'flat' : (diff > 0 ? 'bad' : 'good');
    const arrow = diff > 0 ? '↑' : (diff < 0 ? '↓' : '→');
    deltaHtml = `<span class="stat-delta ${cls}" style="margin-top:0;">${arrow} ${diff>=0?'+':''}${diff.toFixed(2)} 個百分點</span>`;
  }
  const lowSample = row.count < 10;
  const isExpanded = state.expandedCat[state.activeTab] === row.category;

  return `
    <div class="category-card ${isExpanded ? 'expanded' : ''}">
      <div class="card-summary" data-category="${escapeHtml(row.category)}">
        <div class="card-card-top">
          <span class="status-dot-lg" style="background:${st.color}"></span>
          <span class="card-name">${escapeHtml(row.category)}</span>
        </div>
        <div class="card-rate">${fmtRate(row.rate)}</div>
        <div class="card-delta-row">${deltaHtml}</div>
        ${sparklineSvg(pts)}
        <div class="card-meta">完工量 ${fmtInt(row.completed)}${lowSample ? ` · n=${row.count}` : ''}</div>
      </div>
      ${isExpanded ? buildCardDetail(row, typeKey) : ''}
    </div>`;
}

function buildCardDetail(row, typeKey) {
  const rows = applyCategory(applyType(ordersForMonth(state.focusMonth), typeKey), row.category);
  const subKey = state.activeTab + '|' + row.category;
  const defects = defectAgg(rows);
  const TOP = 8;
  const top = defects.slice(0, TOP);
  const rest = defects.slice(TOP);
  const restSum = rest.reduce((a, d) => a + d.count, 0);
  const paretoItems = top.map(d => ({ label: d.defect, count: d.count, isOther: false }));
  if (restSum > 0) paretoItems.push({ label: `其他 ${rest.length} 項`, count: restSum, isOther: true });
  const defectChartHtml = buildParetoChart(paretoItems, { group: subKey });
  const openDefect = state.expandedCardDefect[subKey];
  const openDetailHtml = openDefect ? buildDefectOrdersHtml(rows, openDefect, false) : '';

  const ANOM_N = 8;
  const anomalies = rows.filter(r => r.bad > 0).slice().sort((a, b) => b.rate - a.rate).slice(0, ANOM_N);
  const anomalyHtml = anomalies.length ? anomalies.map(r => {
    const s = statusForRate(r.rate);
    return `<div class="anomaly-row">
      <span class="status-dot" style="background:${s.color}"></span>
      <span class="anomaly-pd">${escapeHtml(r.pd)} · ${escapeHtml(r.product)}</span>
      <span class="anomaly-rate">${fmtRate(r.rate)}</span>
    </div>`;
  }).join('') : '<div class="empty-note">本月此大類沒有異常工單</div>';

  const subShown = !!state.subShown[subKey];
  const subAgg = {};
  rows.forEach(r => {
    const k = r.subcategory;
    if (!subAgg[k]) subAgg[k] = { completed: 0, bad: 0, count: 0 };
    subAgg[k].completed += r.completed;
    subAgg[k].bad += r.bad;
    subAgg[k].count += 1;
  });
  const subRows = Object.entries(subAgg).map(([code, v]) => ({
    code,
    name: SUBCAT_NAMES[code] || code,
    completed: v.completed,
    bad: v.bad,
    count: v.count,
    rate: (v.completed + v.bad) ? v.bad / (v.completed + v.bad) * 100 : 0,
  })).sort((a, b) => b.rate - a.rate);

  const subTableHtml = subShown ? `
    <div class="table-scroll" style="margin-top:8px;">
      <table class="data-table">
        <thead><tr><th>次類</th><th class="num">完工量</th><th class="num">不良數</th><th class="num">不良率</th></tr></thead>
        <tbody>
          ${subRows.map(s => `<tr><td>${escapeHtml(s.name)} <span style="color:var(--text-muted);">(${escapeHtml(s.code)})</span></td><td class="num">${fmtInt(s.completed)}</td><td class="num">${fmtInt(s.bad)}</td><td class="num">${fmtRate(s.rate)}</td></tr>`).join('') || '<tr><td colspan="4" style="text-align:center;color:var(--text-muted);">無資料</td></tr>'}
        </tbody>
      </table>
    </div>` : '';

  return `
    <div class="card-detail">
      <div class="card-detail-title">不良項目柏拉圖</div>
      ${defectChartHtml}
      ${openDetailHtml}
      <div class="card-detail-title" style="margin-top:14px;">異常工單(前 ${anomalies.length} 筆)</div>
      ${anomalyHtml}
      <button class="link-btn sub-toggle" data-subkey="${escapeHtml(subKey)}" type="button" style="margin-top:14px;">${subShown ? '隱藏次類明細 ▴' : '顯示次類明細(依代碼查名稱) ▾'}</button>
      ${subTableHtml}
    </div>`;
}

// ---------- render orchestration ----------
function renderAll() {
  renderTabNav();
  renderMonthSeg();
  renderScopeNote();
  renderKPI();
  renderSummary();
  renderHeroTrend();
  renderStatusLegend();
  renderCardGrid();
}

const themeToggle = document.getElementById('themeToggle');
function applyTheme(mode) {
  if (mode === 'dark') { document.documentElement.setAttribute('data-theme', 'dark'); themeToggle.textContent = '切換淺色模式'; }
  else { document.documentElement.setAttribute('data-theme', 'light'); themeToggle.textContent = '切換深色模式'; }
}
let currentTheme = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
applyTheme(currentTheme);
themeToggle.addEventListener('click', () => {
  currentTheme = currentTheme === 'dark' ? 'light' : 'dark';
  applyTheme(currentTheme);
});

document.getElementById('footerNote').innerHTML =
  `資料來源:${escapeHtml(DATA.generated_note)}。分頁依產品類型呈現各自的不良率趨勢與大類健康狀態;點開大類卡片可查看不良項目柏拉圖、當月異常工單,以及依代碼對照名稱的次類明細。不良率 = 不良數 ÷(完工量 + 不良數)。`;

renderSubtitle();
renderAll();
</script>
</body>
</html>
"""

def render_dashboard_html(data: dict) -> str:
    """Render the full self-contained dashboard HTML for the given data dict.

    `data` must match the schema produced by pipeline_common.build_dataset():
    months, month_display, monthly_summary, category_summary, defect_summary,
    work_orders, subcategory_names, generated_note.
    """
    data_json = json.dumps(data, ensure_ascii=False).replace('</script>', '<\\/script>')
    return TEMPLATE.replace('__DATA_JSON__', data_json)
