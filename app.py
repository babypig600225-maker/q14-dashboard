"""Q14 產品品質儀表板 — Streamlit app.

一支程式同時提供:
  - 檢視者畫面(免登入):讀取 GitHub repo 裡的 data.json,渲染既有的儀表板(與
    generate_html.py 產出的靜態版本視覺/互動邏輯完全一致)。
  - 管理員上傳(密碼保護):上傳新月份 Excel,解析後併入 data.json,寫回 GitHub。

資料的唯一來源是 GitHub repo 裡的 data.json;每次上傳都會讀最新版本、合併、
寫回,並清除快取讓所有使用者立即看到最新資料。
"""
import base64
import datetime
import json
import time

import requests
import streamlit as st
import streamlit.components.v1 as components

from dashboard_template import render_dashboard_html
from pipeline_common import df_to_records, load_any, upsert_month
from ui_common import ABOUT_TEXT, render_chrome

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
# repo/branch/path 可以直接改這幾個常數,或改在 Streamlit Secrets 裡覆寫
# (st.secrets 裡若有同名設定,優先採用 secrets 的值)。
GITHUB_REPO = st.secrets.get("GITHUB_REPO", "your-org/q14-dashboard")  # 例如 "fuqiang/q14-dashboard"
GITHUB_BRANCH = st.secrets.get("GITHUB_BRANCH", "main")
DATA_PATH = st.secrets.get("DATA_PATH", "data.json")

ADMIN_PASSWORD = st.secrets.get("ADMIN_PASSWORD")
GITHUB_TOKEN = st.secrets.get("GITHUB_TOKEN")

API_BASE = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{DATA_PATH}"

MONTH_NAMES_ZH = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月']


# ---------------------------------------------------------------------------
# GitHub read/write helpers
# ---------------------------------------------------------------------------
def _gh_headers():
    return {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
    }


def _gh_get_data_once():
    """回傳 (data_dict, sha)。若檔案不存在,回傳 (None, None)。

    GitHub 的 Contents API 對於超過 1MB 的檔案,預設的 JSON 回應不會包含
    base64 content(content 欄位會是空字串),所以要分兩步:先用一般請求拿
    sha(不管檔案多大都會有 sha),再用 raw media type 直接拿檔案的原始內容
    (這種方式最大支援到 100MB,足夠應付這份資料未來持續累積的成長)。
    """
    meta_resp = requests.get(API_BASE, headers=_gh_headers(), params={"ref": GITHUB_BRANCH}, timeout=20)
    if meta_resp.status_code == 404:
        return None, None
    meta_resp.raise_for_status()
    sha = meta_resp.json()["sha"]

    raw_headers = dict(_gh_headers())
    raw_headers["Accept"] = "application/vnd.github.raw+json"
    raw_resp = requests.get(API_BASE, headers=raw_headers, params={"ref": GITHUB_BRANCH}, timeout=30)
    raw_resp.raise_for_status()
    if not raw_resp.text.strip():
        # 極少數情況下 GitHub 短時間內連續呼叫仍可能回傳空內容,交給外層重試。
        raise ValueError("GitHub API 回傳了空內容(通常是短時間內請求太頻繁造成的暫時性問題)")
    return json.loads(raw_resp.text), sha


def gh_get_data(retries=3, backoff=1.5):
    """帶重試的讀取:GitHub API 偶爾會因為短時間內連續呼叫而回傳空內容或
    暫時性錯誤,重試幾次通常就能成功,不需要讓使用者看到整頁錯誤。
    """
    last_err = None
    for attempt in range(retries):
        try:
            return _gh_get_data_once()
        except (ValueError, json.JSONDecodeError, requests.exceptions.RequestException) as e:
            last_err = e
            if attempt < retries - 1:
                time.sleep(backoff * (attempt + 1))
    raise last_err


def gh_put_data(data, sha, message, retries=2, backoff=1.5):
    body = {
        "message": message,
        "content": base64.b64encode(json.dumps(data, ensure_ascii=False).encode("utf-8")).decode("ascii"),
        "branch": GITHUB_BRANCH,
    }
    if sha:
        body["sha"] = sha
    last_err = None
    for attempt in range(retries):
        try:
            resp = requests.put(API_BASE, headers=_gh_headers(), json=body, timeout=30)
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.RequestException as e:
            last_err = e
            if attempt < retries - 1:
                time.sleep(backoff * (attempt + 1))
    raise last_err


@st.cache_data(ttl=300, show_spinner=False)
def load_data_cached():
    return gh_get_data()


# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Q14 產品品質儀表板", page_icon=":material/monitoring:",
                   layout="wide", initial_sidebar_state="collapsed",  # 側邊欄只給管理員用,預設收合
                   menu_items={"About": ABOUT_TEXT})
render_chrome("dashboard")

if not GITHUB_TOKEN or GITHUB_REPO == "your-org/q14-dashboard":
    st.warning(
        "尚未設定 GitHub 連線(GITHUB_TOKEN / GITHUB_REPO)。請參考部署說明文件,"
        "在 Streamlit Secrets 裡設定好之後,才能正常讀取/寫入資料。"
    )

try:
    data, data_sha = load_data_cached()
except Exception as e:
    st.error(
        "讀取 GitHub 上的資料時發生錯誤(已自動重試過仍失敗)。多半是短時間內請求太"
        f"頻繁造成的暫時性問題,點下方按鈕再試一次通常就會恢復;如果重試多次仍持續"
        f"出現,才需要檢查 GITHUB_TOKEN / GITHUB_REPO 設定。錯誤訊息:{e}"
    )
    if st.button("重新嘗試"):
        load_data_cached.clear()
        st.rerun()
    st.stop()

if data is None:
    st.info("目前 GitHub repo 裡還沒有 data.json,請先用下方管理員區塊上傳第一份月資料,或手動把初始 data.json 放進 repo。")
    data = {
        "months": [], "month_display": {}, "monthly_summary": [], "category_summary": [],
        "defect_summary": [], "work_orders": [], "subcategory_names": {}, "generated_note": "尚無資料",
    }

# ---------------------------------------------------------------------------
# 檢視者畫面:嵌入既有的儀表板 HTML(與獨立版 dashboard.html 完全同一套樣板)
# ---------------------------------------------------------------------------
html = render_dashboard_html(data)
if hasattr(st, "iframe"):
    st.iframe(html, height="content")  # 高度自動貼合內容,不會留一大片空白
else:
    components.html(html, height=4000, scrolling=True)

# ---------------------------------------------------------------------------
# 管理員區塊(側邊欄,密碼保護)
# ---------------------------------------------------------------------------
with st.sidebar:
    if "admin_ok" not in st.session_state:
        st.session_state.admin_ok = False

    st.markdown("**管理員專區**")
    with st.expander("管理員登入", icon=":material/lock:", expanded=True):
        if not st.session_state.admin_ok:
            pw = st.text_input("管理員密碼", type="password")
            if st.button("解鎖"):
                if ADMIN_PASSWORD and pw == ADMIN_PASSWORD:
                    st.session_state.admin_ok = True
                    st.rerun()
                else:
                    st.error("密碼不正確。")
        else:
            st.success("已解鎖管理員功能")
            if st.button("鎖回一般檢視"):
                st.session_state.admin_ok = False
                st.rerun()

            with st.popover("上傳說明", icon=":material/help:"):
                st.markdown(
                    "**上傳新月份資料**:輸入管理員密碼解鎖後,選擇該份 Excel 對應的年、月,"
                    "再選擇檔案上傳。支援正常的 .xlsx 檔,也支援像早期匯出那種「副檔名是 .xls "
                    "但實際是 HTML 格式」的檔案,不用另外轉檔。\n\n"
                    "**重複上傳同一個月份**:如果選的年月在現有資料裡已經存在(例如要更正資料),"
                    "系統會先提示「即將覆蓋既有資料」,確認後才會真正覆蓋,不會誤觸。\n\n"
                    "**補上更早的月份**:資料是依年月自動排序的,不是只能往後接,所以之後要回頭"
                    "補更早的月份(例如現在才補 1 月),一樣直接上傳即可,趨勢圖會自動排在正確位置。\n\n"
                    "**次類代碼對照名稱**:這份對照表是固定放在 repo 裡的參考資料,不需要每月重傳,"
                    "除非對照表本身有異動,才需要更新 repo 裡的 `subcategory_mapping.xlsx` 並重新產生對照內容。"
                )
            st.divider()
            st.markdown("**上傳新月份 Excel**")

            existing_months = sorted(data.get("months", []))
            # 預設帶出「下一個要上傳的月份」:現有資料最後一個月的下個月(12 月之後跳到隔年 1 月);
            # 還沒有任何資料時,預設為上個月
            if existing_months:
                _ly, _lm = (int(x) for x in existing_months[-1].split("-"))
                next_year, next_month = (_ly + 1, 1) if _lm == 12 else (_ly, _lm + 1)
            else:
                _today = datetime.date.today()
                next_year, next_month = (_today.year - 1, 12) if _today.month == 1 else (_today.year, _today.month - 1)
            if existing_months:
                st.caption("目前已有月份:" + "、".join(data["month_display"].get(m, m) for m in existing_months))
            else:
                st.caption("目前尚無任何月份資料。")

            col1, col2 = st.columns(2)
            with col1:
                year = st.number_input("年(西元)", min_value=2020, max_value=2100, value=next_year, step=1)
            with col2:
                month_idx = st.selectbox("月", options=list(range(1, 13)), format_func=lambda m: MONTH_NAMES_ZH[m - 1], index=next_month - 1)
            month_key = f"{int(year):04d}-{int(month_idx):02d}"
            month_label = MONTH_NAMES_ZH[int(month_idx) - 1]

            uploaded = st.file_uploader("選擇 Excel 檔(.xlsx 或 .xls)", type=["xlsx", "xls", "xlsm"])

            will_overwrite = month_key in existing_months
            if will_overwrite:
                st.warning(f"{month_label}({month_key})已經有資料,上傳後會覆蓋既有資料。")

            confirm_ready = True
            if will_overwrite:
                confirm_ready = st.checkbox(f"我確定要覆蓋 {month_label} 的既有資料")

            if uploaded is not None and st.button("送出並更新儀表板", disabled=not confirm_ready):
                try:
                    with st.spinner("解析檔案並更新資料中..."):
                        df = load_any(uploaded.name, uploaded.getvalue())
                        new_records = df_to_records(df, month_key)
                        if not new_records:
                            st.error("這份檔案解析後沒有任何有效資料列(PD 欄位皆為空),請確認檔案內容是否正確。")
                            st.stop()

                        latest_data, latest_sha = gh_get_data()
                        if latest_data is None:
                            latest_data = data
                            latest_sha = data_sha

                        updated = upsert_month(latest_data, month_key, new_records)
                        updated["month_display"][month_key] = month_label

                        gh_put_data(
                            updated, latest_sha,
                            message=f"更新 {month_key} 資料(透過儀表板管理員上傳)",
                        )
                        load_data_cached.clear()

                    st.success(f"{month_label} 的資料已更新,頁面即將重新整理。")
                    st.rerun()
                except Exception as e:
                    st.error(f"上傳處理失敗:{e}")