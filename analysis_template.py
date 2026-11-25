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
  .seg button.year-btn { font-weight: 650; background: var(--page-plane); }
  .seg button.year-btn.year-active { background: var(--series-1-wash); color: var(--series-1); box-shadow: inset 0 -2px 0 var(--series-1); }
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
  /* 管制圖 */
  .spc-note { font-size: 13px; line-height: 1.8; margin: 0 0 10px; }
  .spc-flag-high { color: var(--critical); font-weight: 650; }
  .spc-flag-low { color: var(--success-text); font-weight: 650; }
  .spc-why { margin-top: 14px; border-top: 1px solid var(--gridline); padding-top: 10px; }
  .spc-why summary { cursor: pointer; font-size: 12.5px; font-weight: 650; color: var(--text-secondary); list-style: none; }
  .spc-why summary::-webkit-details-marker { display: none; }
  .spc-why summary::before { content: '▸ '; }
  .spc-why[open] summary::before { content: '▾ '; }
  .spc-why-body { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 20px; margin-top: 10px; }
  .spc-why-body p { font-size: 12.5px; color: var(--text-secondary); line-height: 1.75; margin: 0 0 6px; }
  .spc-mini-title { font-size: 12px; font-weight: 650; margin: 0 0 4px; }
  /* 不良項目關聯 */
  .cluster-row { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
  .cluster { border: 1px solid var(--border); border-radius: 10px; padding: 8px 12px; background: var(--page-plane); font-size: 12.5px; }
  .cluster b { color: var(--text-primary); }
  .cluster .muted { font-size: 11.5px; }
  .pair-row { display: grid; grid-template-columns: minmax(0, 300px) 1fr 150px 14px; gap: 10px; align-items: center; padding: 7px 6px; border-bottom: 1px solid var(--gridline); cursor: pointer; border-radius: 6px; }
  .pair-row:hover, .pair-row.open { background: var(--series-1-wash); }
  .pair-name { font-size: 13px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .pair-name .plus { color: var(--text-muted); font-weight: 400; margin: 0 4px; }
  .pair-detail { padding: 8px 8px 14px 14px; border-bottom: 1px solid var(--gridline); }
  /* 製程階段與重工 */
  .stage-spark { width: 110px; height: 26px; display: block; }
  .stage-note { font-size: 13px; line-height: 1.8; margin: 0 0 12px; }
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
    .spc-why-body { grid-template-columns: minmax(0, 1fr); }
    .pair-row { grid-template-columns: minmax(0, 1fr) 110px 12px; }
    .pair-row .prod-track { grid-column: 1 / 3; grid-row: 2; }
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
      <p><b>不良率管制圖:</b>藍色帶狀區是「正常波動範圍」,點落在範圍內屬於正常起伏;紅色 ▲ 超出上限代表真正的異常、需要追查,綠色 ▼ 低於下限代表表現明顯變好。採用適合大量生產的修正版 p 管制圖(Laney p′),資料累積越多,範圍越準。</p>
      <p><b>不良項目關聯:</b>統計焦點月份往前 6 個月,找出同一張工單裡經常一起出現的不良;「倍」代表實際一起出現的次數是「彼此無關」時預期的幾倍,越高越可能來自同一個源頭。標示「多為某料號」的配對,代表主要是該料號本身的問題。</p>
      <p><b>製程階段與重工:</b>比較半成品、成品等各階段的不良,並追蹤每月重工量;重工量達到前 6 個月中位數 2 倍以上時,本月重點會自動提醒。</p>
      <p><b>跨年度:</b>資料超過一個年度後,月份按鈕前會出現年份按鈕,所有文字也會標示年份(例如 2027年1月)。</p>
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
      <div class="card-title" id="spcTitle">不良率管制圖</div>
      <div class="card-caption">修正版 p 管制圖(Laney p′):藍色帶狀區是「正常波動範圍」,超出範圍的月份才是真正需要追查的異常</div>
    </div></div>
    <p class="spc-note" id="spcNote"></p>
    <div class="legend-row" id="spcLegend"></div>
    <div id="spcChart"></div>
    <details class="spc-why">
      <summary>為什麼要用「修正版」管制圖?</summary>
      <div class="spc-why-body">
        <div>
          <p>一般 p 管制圖的範圍會隨著產量變窄。我們每月產出上百萬件,範圍被壓得非常窄,結果<b>幾乎每個月都被判為異常</b>,等於沒有參考價值(右圖)。</p>
          <p>修正版(Laney p′)會先量出「月與月之間本來就有的自然起伏」,再把這個起伏算進範圍裡。這樣只有真正跳脫平常規律的月份才會被標出來。</p>
          <p class="muted">算法:中心線 = 期間總不良數 ÷ 期間總產出;管制界限 = 中心線 ± 3 × 一般標準差 × 修正係數(由相鄰月份差異的中位數估計)。</p>
        </div>
        <div>
          <p class="spc-mini-title" id="spcMiniTitle">對照:一般 p 管制圖</p>
          <div id="spcMini"></div>
        </div>
      </div>
    </details>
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

  <section class="card">
    <div class="card-head"><div>
      <div class="card-title">不良項目關聯</div>
      <div class="card-caption" id="pairCaption">同一張工單裡經常一起出現的不良,往往來自同一個源頭;點一下可看同時出現的工單</div>
    </div></div>
    <div id="pairBody"></div>
  </section>

  <section class="card">
    <div class="card-head"><div>
      <div class="card-title">製程階段與重工</div>
      <div class="card-caption" id="stageCaption">比較不良發生在哪個階段;重工是看不見的品質成本</div>
    </div></div>
    <div class="two-col">
      <div>
        <p class="sub-title" id="stageTitle">各階段不良</p>
        <div class="table-scroll" id="stageTable"></div>
      </div>
      <div>
        <p class="sub-title">重工量(每月重工產出件數)</p>
        <p class="stage-note" id="reworkNote"></p>
        <div id="reworkChart"></div>
      </div>
    </div>
    <p class="sub-title" style="margin-top:16px" id="reworkListTitle">本月重工工單</p>
    <div class="table-scroll" id="reworkList"></div>
  </section>

  <footer class="note" id="footerNote"></footer>
</div>
<div id="tip" role="tooltip"></div>

<script id="analysis-data" type="application/json">__DATA_JSON__</script>
<script>
const DATA = JSON.parse(document.getElementById('analysis-data').textContent);
const MONTHS = DATA.months || [];
const YEARS = Array.from(new Set(MONTHS.map(m => m.slice(0, 4))));
const MULTI_YEAR = YEARS.length > 1;  // 資料跨年度時,月份一律帶年份,避免出現兩個「1月」
const MSHORT = m => `${parseInt(m.slice(5), 10)}月`;
const MLABEL = m => MULTI_YEAR ? `${m.slice(0, 4)}年${parseInt(m.slice(5), 10)}月` : ((DATA.month_display || {})[m] || MSHORT(m));
// 圖表座標軸用:跨年度時,只在每段的第一個月與每年 1 月加上年份,其餘只寫「月」
const MAXIS = (m, i) => (MULTI_YEAR && (i === 0 || m.endsWith('-01'))) ? MLABEL(m) : MSHORT(m);
// 月份很多的圖表:座標軸只寫「月」,年份另外寫在下一行(每段第一個月與每年 1 月)
const YEAR_ROW = (m, i) => (MULTI_YEAR && (i === 0 || m.endsWith('-01'))) ? `${m.slice(0, 4)}年` : '';
const TYPE_PRIORITY = ['半成品', '成品', '物料', '樣品', '重工'];
const CHRONIC = { window: 6, minMonths: 3, rate: 5, minQty: 200 };
const BASELINE_MONTHS = 6;

const WO = (DATA.work_orders || []).filter(w => (w.completed || 0) + (w.bad || 0) > 0);
const typesPresent = new Set(WO.map(w => w.type));
const TABS = ['overview',
  ...TYPE_PRIORITY.filter(t => typesPresent.has(t)),
  ...Array.from(typesPresent).filter(t => !TYPE_PRIORITY.includes(t)).sort()];

const state = { tab: 'overview', month: MONTHS[MONTHS.length - 1], openProduct: null, cat: 'all', drillDefect: null, openPair: null };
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
    const label = `<text class="ax-label" x="${x + w / 2}" y="${H - 6}" text-anchor="middle">${esc(MAXIS(t.m, i))}</text>`;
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


/* ---------- 管制圖(Laney p′) ---------- */
function spcSeries() {
  const pts = MONTHS.map(m => {
    const r = rowsFor(m);
    const n = r.reduce((s, w) => s + w.completed + w.bad, 0);
    const b = r.reduce((s, w) => s + w.bad, 0);
    return { m, n, b, p: n ? b / n : null };
  });
  const valid = pts.filter(x => x.n > 0);
  if (valid.length < 5) return { ok: false, count: valid.length };
  const pbar = valid.reduce((s, x) => s + x.b, 0) / valid.reduce((s, x) => s + x.n, 0);
  if (pbar <= 0 || pbar >= 1) return { ok: false, count: valid.length, zero: true };
  valid.forEach(x => { x.sd = Math.sqrt(pbar * (1 - pbar) / x.n); x.z = (x.p - pbar) / x.sd; });
  const mr = [];
  for (let i = 1; i < valid.length; i++) mr.push(Math.abs(valid[i].z - valid[i - 1].z));
  const sorted = mr.slice().sort((a, b) => a - b);
  const med = sorted.length % 2 ? sorted[(sorted.length - 1) / 2] : (sorted[sorted.length / 2 - 1] + sorted[sorted.length / 2]) / 2;
  const sigmaZ = Math.max(1, med / 0.954);  // 不讓範圍比一般 p 管制圖更窄
  valid.forEach(x => {
    x.ucl = pbar + 3 * x.sd * sigmaZ; x.lcl = Math.max(0, pbar - 3 * x.sd * sigmaZ);
    x.ucl0 = pbar + 3 * x.sd; x.lcl0 = Math.max(0, pbar - 3 * x.sd);
    x.flag = x.p > x.ucl ? 'high' : (x.p < x.lcl ? 'low' : null);
    x.flag0 = (x.p > x.ucl0 || x.p < x.lcl0);
  });
  return { ok: true, pts, valid, pbar, sigmaZ };
}

function spcSvg(spc, mode, opts) {
  const W = opts.W, H = opts.H + (MULTI_YEAR ? 14 : 0), L = 46, R = 16, T = opts.T || 22, B = MULTI_YEAR ? 44 : 30;
  const iw = W - L - R, ih = H - T - B;
  const vals = spc.valid.flatMap(x => mode === 'laney' ? [x.p, x.ucl] : [x.p, x.ucl0]);
  const yMax = Math.max(...vals) * 1.12 * 100;
  const step = yMax > 8 ? 2 : yMax > 4 ? 1 : yMax > 2 ? 0.5 : 0.25;
  const top = Math.ceil(yMax / step) * step;
  const n = spc.pts.length, inset = 22;
  const X = i => L + inset + (iw - 2 * inset) * i / Math.max(1, n - 1);
  const Y = v => T + ih - v * 100 / top * ih;
  const half = (iw - 2 * inset) / Math.max(1, n - 1) / 2;
  let g = '';
  for (let v = 0; v <= top + 1e-9; v += step) {
    g += `<line class="grid-line" x1="${L}" x2="${W - R}" y1="${Y(v / 100)}" y2="${Y(v / 100)}"/>`;
    g += `<text class="ax-label" x="${L - 6}" y="${Y(v / 100) + 3.5}" text-anchor="end">${v.toFixed(step < 1 ? 2 : 0).replace(/\.?0+$/, '') || 0}%</text>`;
  }
  // 正常波動範圍(每月界限不同,畫成階梯帶)
  const up = [], lo = [];
  spc.pts.forEach((x, i) => {
    if (!x.n) return;
    const u = mode === 'laney' ? x.ucl : x.ucl0, l = mode === 'laney' ? x.lcl : x.lcl0;
    const x0 = Math.max(L, X(i) - half), x1 = Math.min(W - R, X(i) + half);
    up.push([x0, Y(u)], [x1, Y(u)]);
    lo.push([x0, Y(l)], [x1, Y(l)]);
  });
  const band = up.map(p => p.join(',')).join(' ') + ' ' + lo.reverse().map(p => p.join(',')).join(' ');
  g += `<polygon points="${band}" fill="var(--series-1-wash)" stroke="var(--series-1)" stroke-opacity="0.35" stroke-width="1"/>`;
  g += `<line x1="${L}" x2="${W - R}" y1="${Y(spc.pbar)}" y2="${Y(spc.pbar)}" stroke="var(--text-muted)" stroke-width="1.5" stroke-dasharray="5 4"/>`;
  if (opts.labels) g += `<text class="ax-label" x="${W - R}" y="${Y(spc.pbar) - 6}" text-anchor="end">平均 ${fmtPct(spc.pbar * 100, 2)}</text>`;
  // 折線
  let d = '', started = false;
  spc.pts.forEach((x, i) => { if (!x.n) { started = false; return; } d += `${started ? 'L' : 'M'}${X(i).toFixed(1)},${Y(x.p).toFixed(1)}`; started = true; });
  g += `<path d="${d}" fill="none" stroke="var(--text-secondary)" stroke-width="1.5" stroke-opacity="0.6"/>`;
  spc.pts.forEach((x, i) => {
    const yr = YEAR_ROW(x.m, i);
    const ml = `<text class="ax-label" x="${X(i)}" y="${H - (MULTI_YEAR ? 22 : 8)}" text-anchor="middle" ${x.m === state.month ? 'style="fill:var(--text-primary);font-weight:700"' : ''}>${esc(MSHORT(x.m))}</text>`
      + (yr ? `<text x="${X(i)}" y="${H - 6}" text-anchor="middle" font-size="11" font-weight="700" fill="var(--text-secondary)">${yr}</text>` : '');
    if (!x.n) { g += ml; return; }
    const flag = mode === 'laney' ? x.flag : (x.flag0 ? 'out' : null);
    const color = flag === 'high' || flag === 'out' ? 'var(--critical)' : flag === 'low' ? 'var(--good)' : 'var(--series-1)';
    const u = mode === 'laney' ? x.ucl : x.ucl0, l = mode === 'laney' ? x.lcl : x.lcl0;
    const status = flag === 'high' ? '超出上限:需要追查原因' : flag === 'low' ? '低於下限:表現明顯變好' : flag === 'out' ? '超出範圍' : '在正常波動範圍內';
    const r = x.m === state.month ? 6.5 : 5;
    g += `<g data-tip="${esc(MLABEL(x.m))}:不良率 ${fmtPct(x.p * 100, 2)}\n正常範圍 ${fmtPct(l * 100, 2)} – ${fmtPct(u * 100, 2)}\n${status}">`;
    g += `<rect class="hit" x="${X(i) - half}" y="${T}" width="${half * 2}" height="${ih}"/>`;
    if (x.m === state.month && opts.labels) g += `<circle cx="${X(i)}" cy="${Y(x.p)}" r="10" fill="none" stroke="${color}" stroke-opacity="0.35" stroke-width="2"/>`;
    g += `<circle cx="${X(i)}" cy="${Y(x.p)}" r="${r}" fill="${color}" stroke="var(--surface-1)" stroke-width="2"/>`;
    if (opts.labels && (spc.pts.length <= 15 || flag || x.m === state.month || i === 0 || i === spc.pts.length - 1)) {
      g += `<text x="${X(i)}" y="${Y(x.p) - 11}" text-anchor="middle" font-size="11" font-weight="600" fill="var(--text-secondary)">${fmtPct(x.p * 100, 2)}</text>`;
      if (flag === 'high') g += `<text x="${X(i)}" y="${Y(x.p) - 25}" text-anchor="middle" font-size="11" font-weight="700" fill="var(--critical)">▲ 超出上限</text>`;
      if (flag === 'low') g += `<text x="${X(i) - 13}" y="${Y(x.p) + 4}" text-anchor="end" font-size="11" font-weight="700" fill="var(--success-text)">▼ 低於下限</text>`;
    }
    g += `</g>` + ml;
  });
  return `<svg class="chart-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${mode === 'laney' ? '修正版' : '一般'} p 管制圖">${g}</svg>`;
}

function renderSPC() {
  const title = document.getElementById('spcTitle');
  const note = document.getElementById('spcNote');
  const chart = document.getElementById('spcChart');
  const mini = document.getElementById('spcMini');
  title.textContent = `「${scopeLabel()}」不良率管制圖`;
  document.getElementById('spcLegend').innerHTML = `
    <span class="legend-item"><span class="legend-sw" style="background:var(--series-1-wash);border:1px solid var(--series-1)"></span>正常波動範圍</span>
    <span class="legend-item"><span class="legend-line" style="width:16px;border-top:2px dashed var(--text-muted);height:0;display:inline-block"></span>期間平均</span>
    <span class="legend-item"><span class="legend-dot" style="background:var(--critical)"></span>▲ 超出上限(需追查)</span>
    <span class="legend-item"><span class="legend-dot" style="background:var(--good)"></span>▼ 低於下限(明顯變好)</span>`;
  const spc = spcSeries();
  if (!spc.ok) {
    note.textContent = spc.zero ? '這個範圍期間內沒有不良紀錄,不需要管制圖。' : `這個範圍只有 ${spc.count} 個月有生產資料,至少要 5 個月才能判斷正常波動範圍。`;
    chart.innerHTML = ''; mini.innerHTML = ''; return;
  }
  const highs = spc.valid.filter(x => x.flag === 'high').map(x => MLABEL(x.m));
  const lows = spc.valid.filter(x => x.flag === 'low').map(x => MLABEL(x.m));
  const cur = spc.valid.find(x => x.m === state.month);
  const parts = [];
  parts.push(`${spc.valid.length} 個月的平均不良率為 <b>${fmtPct(spc.pbar * 100, 2)}</b>。`);
  if (!highs.length && !lows.length) parts.push('所有月份都在正常波動範圍內,目前<b>沒有需要特別追查的月份</b>;數字的上下起伏屬於正常現象。');
  if (highs.length) parts.push(`<span class="spc-flag-high">▲ ${highs.join('、')}</span> 超出上限,屬於真正的異常,建議回頭追查當月原因。`);
  if (lows.length) parts.push(`<span class="spc-flag-low">▼ ${lows.join('、')}</span> 低於下限,代表表現明顯變好,值得找出做對了什麼並維持下去。`);
  if (cur) parts.push(`焦點月份(${esc(MLABEL(state.month))})${cur.flag === 'high' ? '<span class="spc-flag-high">超出上限</span>' : cur.flag === 'low' ? '<span class="spc-flag-low">低於下限</span>' : '在正常範圍內'}。`);
  note.innerHTML = parts.join('');
  chart.innerHTML = spcSvg(spc, 'laney', { W: 1100, H: 280, labels: true, T: 34 });
  const out0 = spc.valid.filter(x => x.flag0).length;
  document.getElementById('spcMiniTitle').textContent = `對照:一般 p 管制圖(${spc.valid.length} 個月中 ${out0} 個月被判為異常)`;
  mini.innerHTML = spcSvg(spc, 'basic', { W: 520, H: 200, labels: false, T: 10 });
}


/* ---------- 不良項目關聯 ---------- */
const PAIR_WINDOW = 6;
function pairAnalysis() {
  const win = windowMonths(state.month, PAIR_WINDOW);
  const set = new Set(win);
  const rows = WO.filter(w => set.has(w.month) && inScope(w));
  const N = rows.length;
  const single = new Map(), pair = new Map();
  for (const w of rows) {
    const ds = Object.keys(w.defects || {}).filter(k => w.defects[k] > 0).sort();
    for (const d of ds) single.set(d, (single.get(d) || 0) + 1);
    for (let i = 0; i < ds.length; i++) for (let j = i + 1; j < ds.length; j++) {
      const k = ds[i] + '||' + ds[j]; pair.set(k, (pair.get(k) || 0) + 1);
    }
  }
  const minCo = N >= 1000 ? 15 : N >= 300 ? 8 : 5;
  const pairs = [];
  for (const [k, c] of pair) {
    if (c < minCo) continue;
    const [a, b] = k.split('||');
    const lift = c * N / (single.get(a) * single.get(b));
    if (lift >= 2) pairs.push({ a, b, c, lift });
  }
  pairs.sort((x, y) => y.lift - x.lift);
  // 列表:關聯強度 ≥3 的配對,依「一起出現的工單數」排序(越常見越值得處理)
  const listPairs = pairs.filter(p => p.lift >= 3).sort((x, y) => y.c - x.c);
  // 可能同源的群組:3~4 項不良「兩兩之間」關聯強度都 ≥4,才算一群(避免一路串連成一大串)
  const strongMap = new Map();
  pairs.filter(p => p.lift >= 4).forEach(p => strongMap.set(p.a + '||' + p.b, p.lift));
  const linkLift = (x, y) => strongMap.get(x < y ? x + '||' + y : y + '||' + x) || 0;
  const used = new Set(), clusters = [];
  const seeds = pairs.filter(p => p.lift >= 4).slice().sort((x, y) => y.c - x.c);
  for (const sp of seeds) {
    if (used.has(sp.a) || used.has(sp.b)) continue;
    const g = [sp.a, sp.b];
    while (g.length < 4) {
      let best = null, bestScore = 0;
      for (const d of single.keys()) {
        if (g.includes(d) || used.has(d)) continue;
        const ls = g.map(x => linkLift(d, x));
        const mn = Math.min(...ls);
        if (mn > bestScore) { bestScore = mn; best = d; }
      }
      if (!best) break;
      g.push(best);
    }
    if (g.length >= 3) {
      g.forEach(d => used.add(d));
      const orders = rows.filter(w => g.filter(d => (w.defects || {})[d] > 0).length >= 2).length;
      clusters.push({ items: g.sort((x, y) => (single.get(y) || 0) - (single.get(x) || 0)), orders });
    }
    if (clusters.length >= 3) break;
  }
  return { win, rows, N, pairs, listPairs, clusters, minCo };
}

function renderPairs() {
  const el = document.getElementById('pairBody');
  const r = pairAnalysis();
  document.getElementById('pairCaption').textContent =
    `統計 ${MLABEL(r.win[0])}–${MLABEL(r.win[r.win.length - 1])}(共 ${fmtInt(r.N)} 張工單);同一張工單裡經常一起出現的不良,往往來自同一個源頭。點一下可看同時出現的工單`;
  if (!r.listPairs.length) { el.innerHTML = '<div class="empty-note">這個範圍沒有明顯會一起出現的不良項目</div>'; return; }
  const clusterHtml = r.clusters.length ? `<p class="sub-title">可能同源的不良群組</p><div class="cluster-row">${
    r.clusters.slice(0, 4).map(c => `<div class="cluster"><b>${c.items.map(esc).join(' · ')}</b><div class="muted">${fmtInt(c.orders)} 張工單同時出現其中 2 項以上</div></div>`).join('')}</div>` : '';
  const top = r.listPairs.slice(0, 8);
  const maxC = Math.max(...top.map(p => p.c));
  const rowsHtml = top.map(p => {
    const key = p.a + '||' + p.b;
    const open = state.openPair === key;
    const bothAll = r.rows.filter(w => (w.defects || {})[p.a] > 0 && (w.defects || {})[p.b] > 0);
    const pc = {}; bothAll.forEach(w => { pc[w.product] = (pc[w.product] || 0) + 1; });
    const topProd = Object.entries(pc).sort((x, y) => y[1] - x[1])[0];
    const prodTag = topProd && topProd[1] / bothAll.length >= 0.6 ? `<span class="chip" title="這組不良大多來自同一個料號,比較像該料號本身的問題">多為 ${esc(topProd[0])}</span>` : '';
    let detail = '';
    if (open) {
      const both = r.rows.filter(w => (w.defects || {})[p.a] > 0 && (w.defects || {})[p.b] > 0)
        .sort((x, y) => (y.defects[p.a] + y.defects[p.b]) - (x.defects[p.a] + x.defects[p.b]));
      detail = `<div class="pair-detail"><table class="data-table"><thead><tr><th>工單</th><th>月份</th><th>料號</th><th>大類</th><th class="num">${esc(p.a)}</th><th class="num">${esc(p.b)}</th><th class="num">工單不良率</th></tr></thead><tbody>${
        both.slice(0, 10).map(w => `<tr><td class="mono">${esc(w.pd)}</td><td class="muted">${esc(MLABEL(w.month))}</td><td>${esc(w.product)}</td><td class="muted">${esc(w.category)}</td><td class="num">${fmtInt(w.defects[p.a])}</td><td class="num">${fmtInt(w.defects[p.b])}</td><td class="num">${fmtPct(rateOf(w.bad, w.completed))}</td></tr>`).join('')
      }</tbody></table>${both.length > 10 ? `<div class="card-caption" style="margin-top:6px">共 ${both.length} 張,依兩項件數合計列出前 10 張</div>` : ''}</div>`;
    }
    return `<div class="pair-row ${open ? 'open' : ''}" data-pair="${esc(key)}" tabindex="0" role="button" aria-expanded="${open}">
        <span class="pair-name">${esc(p.a)}<span class="plus">+</span>${esc(p.b)}${prodTag}</span>
        <span class="prod-track" data-tip="${esc(p.a)} + ${esc(p.b)}\n一起出現在 ${fmtInt(p.c)} 張工單\n是「彼此無關」時預期次數的 ${p.lift.toFixed(1)} 倍"><span class="prod-fill" style="width:${(p.c / maxC * 100).toFixed(1)}%"></span></span>
        <span class="prod-val">${fmtInt(p.c)} 張 <span class="s">· ${p.lift.toFixed(1)} 倍</span></span>
        <span class="chev">${open ? '▾' : '▸'}</span>
      </div>${detail}`;
  }).join('');
  el.innerHTML = clusterHtml + `<p class="sub-title">最常一起出現的配對 <span class="muted" style="font-weight:400">(長條 = 一起出現的工單數;「倍」= 實際一起出現次數是彼此無關時預期的幾倍,越高代表越可能同源)</span></p>` + rowsHtml;
}

/* ---------- 製程階段與重工 ---------- */
const inCat = w => state.cat === 'all' || w.category === state.cat;
function renderStages() {
  const ml = MLABEL(state.month);
  const catTxt = state.cat === 'all' ? '全部大類' : state.cat;
  document.getElementById('stageCaption').textContent =
    `比較不良發生在哪個階段;重工是看不見的品質成本。本區塊固定比較所有類型(${catTxt})${state.tab === 'overview' ? '' : ',不受上方分頁影響'}`;
  document.getElementById('stageTitle').textContent = `${ml} 各階段不良`;
  const monthRows = WO.filter(w => w.month === state.month && inCat(w));
  const totalBad = monthRows.reduce((s, w) => s + w.bad, 0);
  const types = TABS.filter(t => t !== 'overview');
  const win = windowMonths(state.month, 6);
  const stageRows = types.map(t => {
    const r = monthRows.filter(w => w.type === t);
    const bad = r.reduce((s, w) => s + w.bad, 0), out = r.reduce((s, w) => s + w.completed + w.bad, 0);
    const trend = win.map(m => {
      const rr = WO.filter(w => w.month === m && w.type === t && inCat(w));
      const b = rr.reduce((s, w) => s + w.bad, 0), o = rr.reduce((s, w) => s + w.completed + w.bad, 0);
      return o ? b / o * 100 : null;
    });
    return { t, n: r.length, bad, out, trend };
  }).filter(x => x.out > 0 || x.trend.some(v => v !== null));
  const spark = vals => {
    const v = vals.filter(x => x !== null); if (!v.length) return '';
    const max = Math.max(...v, 0.01), W = 110, H = 26;
    let d = '', on = false;
    vals.forEach((x, i) => { if (x === null) { on = false; return; } const px = 4 + i * (W - 8) / Math.max(1, vals.length - 1), py = H - 3 - x / max * (H - 8); d += `${on ? 'L' : 'M'}${px.toFixed(1)},${py.toFixed(1)}`; on = true; });
    const li = vals.length - 1, lv = vals[li];
    const dot = lv !== null ? `<circle cx="${W - 4}" cy="${(H - 3 - lv / max * (H - 8)).toFixed(1)}" r="2.8" fill="var(--series-1)"/>` : '';
    return `<svg class="stage-spark" viewBox="0 0 ${W} ${H}" aria-hidden="true"><path d="${d}" fill="none" stroke="var(--series-1)" stroke-width="1.6"/>${dot}</svg>`;
  };
  document.getElementById('stageTable').innerHTML = stageRows.length ? `<table class="data-table"><thead><tr><th>類型</th><th class="num">產出</th><th class="num">不良件數</th><th class="num">占全部不良</th><th class="num">不良率</th><th>近 6 個月不良率</th></tr></thead><tbody>${
    stageRows.map(x => `<tr><td style="font-weight:600">${esc(x.t)}</td><td class="num">${fmtInt(x.out)}</td><td class="num">${fmtInt(x.bad)}</td><td class="num">${totalBad ? fmtPct(x.bad / totalBad * 100) : '—'}</td><td class="num">${x.out ? fmtPct(rateOf(x.bad, x.out - x.bad), 2) : '—'}</td><td data-tip="${esc(x.t)} 近 6 個月不良率\n${win.map((m, i) => `${MLABEL(m)}:${x.trend[i] === null ? '無生產' : fmtPct(x.trend[i], 2)}`).join('\n')}">${spark(x.trend)}</td></tr>`).join('')
  }</tbody></table>` : '<div class="empty-note">本月沒有資料</div>';

  // 重工量
  const rw = MONTHS.map(m => {
    const r = WO.filter(w => w.month === m && w.type === '重工' && inCat(w));
    return { m, n: r.length, out: r.reduce((s, w) => s + w.completed + w.bad, 0), bad: r.reduce((s, w) => s + w.bad, 0), rows: r };
  });
  const i = MONTHS.indexOf(state.month);
  const cur = rw[i];
  const prev = rw.slice(Math.max(0, i - 6), i).map(x => x.out).sort((a, b) => a - b);
  const med = prev.length ? (prev.length % 2 ? prev[(prev.length - 1) / 2] : (prev[prev.length / 2 - 1] + prev[prev.length / 2]) / 2) : 0;
  let note;
  if (!rw.some(x => x.out > 0)) note = '這個範圍沒有重工紀錄。';
  else if (!cur.out) note = `${esc(ml)}沒有重工。`;
  else {
    note = `${esc(ml)}重工 <b>${fmtInt(cur.out)}</b> 件(${cur.n} 張工單)`;
    if (med > 0 && cur.out >= med * 2) note += `,是前 ${prev.length} 個月中位數(${fmtInt(med)} 件)的 <b style="color:var(--critical)">${(cur.out / med).toFixed(1)} 倍</b>,明顯偏高。`;
    else if (med > 0) note += `,前 ${prev.length} 個月中位數為 ${fmtInt(med)} 件。`;
    else note += '。';
  }
  document.getElementById('reworkNote').innerHTML = note;
  const W = 520, H = MULTI_YEAR ? 184 : 170, L = 8, R = 8, T = 20, B = MULTI_YEAR ? 38 : 24;
  const iw = W - L - R, bw = iw / rw.length, maxO = Math.max(...rw.map(x => x.out), 1);
  let g = `<line x1="${L}" x2="${W - R}" y1="${H - B}" y2="${H - B}" stroke="var(--baseline)"/>`;
  rw.forEach((x, k) => {
    const bx = L + k * bw + bw * 0.18, w = bw * 0.64;
    const h = x.out ? Math.max(2, x.out / maxO * (H - T - B)) : 0, y = H - B - h;
    const fill = x.m === state.month ? 'var(--series-1)' : 'var(--baseline)';
    g += `<g data-tip="${esc(MLABEL(x.m))}:重工 ${fmtInt(x.out)} 件\n${x.n} 張工單 · 不良 ${fmtInt(x.bad)} 件"><rect class="hit" x="${L + k * bw}" y="0" width="${bw}" height="${H}"/>`;
    if (h) g += `<path d="M${bx},${H - B}V${y + 3}Q${bx},${y} ${bx + 3},${y}H${bx + w - 3}Q${bx + w},${y} ${bx + w},${y + 3}V${H - B}Z" fill="${fill}"/>`;
    if (x.out && (x.m === state.month || x.out === maxO)) g += `<text class="ax-label" x="${bx + w / 2}" y="${y - 5}" text-anchor="middle" style="fill:var(--text-secondary);font-weight:600">${fmtInt(x.out)}</text>`;
    const yr = YEAR_ROW(x.m, k);
    g += `</g><text class="ax-label" x="${bx + w / 2}" y="${H - (MULTI_YEAR ? 21 : 7)}" text-anchor="middle" ${x.m === state.month ? 'style="fill:var(--text-primary);font-weight:700"' : ''}>${esc(MSHORT(x.m))}</text>`
      + (yr ? `<text x="${bx + w / 2}" y="${H - 5}" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--text-secondary)">${yr}</text>` : '');
  });
  document.getElementById('reworkChart').innerHTML = `<svg class="chart-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="每月重工產出件數">${g}</svg>`;
  document.getElementById('reworkListTitle').textContent = `${ml} 重工工單(${cur ? cur.n : 0} 張)`;
  const list = cur ? cur.rows.slice().sort((a, b) => (b.completed + b.bad) - (a.completed + a.bad)) : [];
  document.getElementById('reworkList').innerHTML = list.length ? `<table class="data-table"><thead><tr><th>工單</th><th>料號</th><th>大類</th><th class="num">重工產出</th><th class="num">不良數</th><th class="num">不良率</th></tr></thead><tbody>${
    list.slice(0, 10).map(w => `<tr><td class="mono">${esc(w.pd)}</td><td>${esc(w.product)}</td><td class="muted">${esc(w.category)}</td><td class="num">${fmtInt(w.completed + w.bad)}</td><td class="num">${fmtInt(w.bad)}</td><td class="num">${fmtPct(rateOf(w.bad, w.completed))}</td></tr>`).join('')
  }</tbody></table>${list.length > 10 ? `<div class="card-caption" style="margin-top:6px">依重工產出列出前 10 張</div>` : ''}` : '<div class="empty-note">本月沒有重工工單</div>';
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
  let html = '', months = MONTHS;
  if (MULTI_YEAR) {
    const fy = state.month.slice(0, 4);
    months = MONTHS.filter(m => m.startsWith(fy));
    html = YEARS.map(y => `<button class="year-btn ${y === fy ? 'year-active' : ''}" data-year="${y}">${y}年</button>`).join('');
  }
  html += months.map(m =>
    `<button class="${m === state.month ? 'active' : ''}" data-month="${esc(m)}">${esc(MULTI_YEAR ? MSHORT(m) : MLABEL(m))}</button>`).join('');
  document.getElementById('monthSeg').innerHTML = html;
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
  renderSPC();
  renderConcentration(conc);
  renderProductRank(rank, conc.total, chronicSet);
  renderChronic(chronic);
  renderChange(change);
  renderDrill();
  renderPairs();
  renderStages();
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
  {  // 重工量異常偏高時提醒(不受上方分頁影響,依大類篩選)
    const mi = MONTHS.indexOf(state.month);
    const rwOut = m => WO.filter(w => w.month === m && w.type === '重工' && (state.cat === 'all' || w.category === state.cat)).reduce((s2, w) => s2 + w.completed + w.bad, 0);
    const curRw = rwOut(state.month);
    const prevRw = MONTHS.slice(Math.max(0, mi - 6), mi).map(rwOut).sort((x, y) => x - y);
    const medRw = prevRw.length ? (prevRw.length % 2 ? prevRw[(prevRw.length - 1) / 2] : (prevRw[prevRw.length / 2 - 1] + prevRw[prevRw.length / 2]) / 2) : 0;
    if (curRw && medRw > 0 && curRw >= medRw * 2) {
      items.push(['重工', `本月重工 <b>${fmtInt(curRw)}</b> 件,是前 ${prevRw.length} 個月中位數的 <b style="color:var(--critical)">${(curRw / medRw).toFixed(1)} 倍</b>,詳見下方「製程階段與重工」。`]);
    }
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
        <div><h4>近 6 個月不良率(%)${MULTI_YEAR ? `<span class="muted" style="font-weight:400"> · ${esc(MLABEL(win[0]))}–${esc(MLABEL(win[win.length - 1]))}</span>` : ''}</h4><div class="strip">${cells}</div><div class="strip-labels">${win.map(m => `<span>${esc(MSHORT(m))}</span>`).join('')}</div></div>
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
    chronic.win.map((m, i) => `<th class="mh">${esc(MAXIS(m, i))}</th>`).join('')}<th class="num">超標月數</th><th class="num">期間不良數</th></tr></thead><tbody>${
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
  const y = e.target.closest('[data-year]');
  if (y) {  // 切換年份:優先停在同一個月份,沒有的話停在該年最後一個月
    const same = `${y.dataset.year}-${state.month.slice(5)}`;
    const inYear = MONTHS.filter(m => m.startsWith(y.dataset.year));
    state.month = MONTHS.includes(same) ? same : inYear[inYear.length - 1];
    state.openProduct = null; renderAll(); return;
  }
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
const pairEl = document.getElementById('pairBody');
function togglePair(e) {
  const r = e.target.closest('.pair-row'); if (!r) return;
  state.openPair = state.openPair === r.dataset.pair ? null : r.dataset.pair; renderAll();
}
pairEl.addEventListener('click', togglePair);
pairEl.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); togglePair(e); } });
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
