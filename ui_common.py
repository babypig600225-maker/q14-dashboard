"""Q14 網站共用外觀:頁面最上方的品牌列 + 頁面切換按鈕。

主頁(app.py)與各分頁都呼叫 render_chrome(),讓每一頁最上方長得一模一樣。
頁面切換放在主畫面上方;左側側邊欄只留給管理員上傳使用(預設收合)。
預設的自動選單會顯示檔名(例如「app」),已在 .streamlit/config.toml 用
showSidebarNavigation = false 關掉。
"""
import streamlit as st

APP_NAME = "Q14 品質管理"
APP_TAGLINE = "產品良率 · 每月自動更新"
ABOUT_TEXT = (
    "**Q14 品質管理**\n\n"
    "品質儀表板:每月不良率、趨勢與大類健康狀態。\n\n"
    "不良根因分析:不良集中在哪些工單與料號、慢性問題料號、不良項目變化。\n\n"
    "不良率 = 不良數 ÷(完工量 + 不良數),與公司 Excel 報表一致。"
)

_CSS = """
<style>
  /* 主畫面上方留白縮小 */
  [data-testid="stMainBlockContainer"], .block-container { padding-top: 1.6rem; padding-bottom: 1.5rem; }
  [data-testid="stHeader"] { background: transparent; }

  /* ---- 品牌列(與下方儀表板內容同寬、置中) ---- */
  .st-key-q14_topbar {
    max-width: 1140px; margin: 0 auto 4px; padding: 16px 22px;
    border-radius: 18px; border: 1px solid rgba(42,120,214,0.16);
    background:
      radial-gradient(circle at 92% -40%, rgba(24,163,163,0.20), transparent 55%),
      linear-gradient(100deg, rgba(42,120,214,0.11), rgba(24,163,163,0.07));
  }
  .q14-brand { display: flex; align-items: center; gap: 14px; }
  .q14-mark {
    width: 46px; height: 46px; border-radius: 14px; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    background: linear-gradient(135deg, #2a78d6, #18a3a3); color: #fff;
    font-weight: 800; font-size: 15px; letter-spacing: .02em;
    box-shadow: 0 6px 16px rgba(42,120,214,0.28);
  }
  .q14-name { font-size: 1.15rem; font-weight: 750; color: #0b0b0b; line-height: 1.25; }
  .q14-sub { font-size: .8rem; color: #52514e; margin-top: 2px; }
  .q14-dot { display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: #18a3a3; margin-right: 6px; vertical-align: 1px; box-shadow: 0 0 0 3px rgba(24,163,163,0.18); }

  /* ---- 頁面切換按鈕(膠囊造型) ---- */
  .st-key-q14_topbar [data-testid="stPageLink"] a {
    justify-content: center; border-radius: 999px; padding: .5rem 1.1rem;
    background: rgba(255,255,255,0.85); border: 1px solid rgba(11,11,11,0.10);
    transition: transform .15s ease, box-shadow .15s ease, background .15s ease;
  }
  .st-key-q14_topbar [data-testid="stPageLink"] a:hover {
    transform: translateY(-1px); box-shadow: 0 6px 14px rgba(42,120,214,0.18); background: #fff;
  }
  .st-key-q14_topbar [data-testid="stPageLink"] a p { font-weight: 650; font-size: .95rem; }
  .st-key-q14_nav_active [data-testid="stPageLink"] a {
    background: linear-gradient(135deg, #2a78d6, #2f8be6); border-color: #2a78d6;
    box-shadow: 0 6px 16px rgba(42,120,214,0.30);
  }
  .st-key-q14_nav_active [data-testid="stPageLink"] a p,
  .st-key-q14_nav_active [data-testid="stPageLink"] a span { color: #fff !important; }
  .st-key-q14_nav_active [data-testid="stPageLink"] a:hover { background: linear-gradient(135deg, #2a78d6, #2f8be6); }
</style>
"""

_BRAND_HTML = f"""
<div class="q14-brand">
  <div class="q14-mark">Q14</div>
  <div>
    <div class="q14-name">{APP_NAME}</div>
    <div class="q14-sub"><span class="q14-dot"></span>{APP_TAGLINE}</div>
  </div>
</div>
"""


PAGES = [
    ("dashboard", "app.py", "品質儀表板", ":material/monitoring:"),
    ("analysis", "pages/1_不良根因分析.py", "不良根因分析", ":material/troubleshoot:"),
]


def render_chrome(active):
    """注入共用樣式,並在主畫面最上方畫出品牌列與頁面切換按鈕。

    active:目前所在頁面("dashboard" 或 "analysis"),該頁的按鈕會以藍色實心顯示。
    """
    if hasattr(st, "html"):
        st.html(_CSS)
    else:
        st.markdown(_CSS, unsafe_allow_html=True)
    with st.container(key="q14_topbar"):
        brand_col, nav_col = st.columns([3, 2], vertical_alignment="center")
        with brand_col:
            st.markdown(_BRAND_HTML, unsafe_allow_html=True)
        with nav_col:
            for col, (key, path, label, icon) in zip(st.columns(len(PAGES)), PAGES):
                with col:
                    with st.container(key="q14_nav_active" if key == active else f"q14_nav_{key}"):
                        st.page_link(path, label=label, icon=icon, width="stretch")
