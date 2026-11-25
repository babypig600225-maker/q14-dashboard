"""Q14 不良根因分析 — 多頁 App 的第二頁(只讀)。

放在 pages/ 資料夾裡,Streamlit 會自動在左側選單加上這一頁。
本頁只「讀取」GitHub 上的 data.json(與主頁同一份),沒有任何上傳或寫入功能;
主頁(app.py)完全不需要修改。
"""
import json
import os
import sys
import time

import requests
import streamlit as st
import streamlit.components.v1 as components

# 讓本頁可以讀到放在專案根目錄的 analysis_template.py
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from analysis_template import render_analysis_html  # noqa: E402
from ui_common import ABOUT_TEXT, render_chrome  # noqa: E402

# 與主頁共用同一組 Streamlit Secrets 設定
GITHUB_REPO = st.secrets.get("GITHUB_REPO", "your-org/q14-dashboard")
GITHUB_BRANCH = st.secrets.get("GITHUB_BRANCH", "main")
DATA_PATH = st.secrets.get("DATA_PATH", "data.json")
GITHUB_TOKEN = st.secrets.get("GITHUB_TOKEN")
API_BASE = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{DATA_PATH}"


def _read_data_once():
    """讀取 data.json 的原始內容(檔案超過 1MB 也能讀)。檔案不存在時回傳 None。"""
    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.raw+json",
    }
    resp = requests.get(API_BASE, headers=headers, params={"ref": GITHUB_BRANCH}, timeout=30)
    if resp.status_code == 404:
        return None
    resp.raise_for_status()
    if not resp.text.strip():
        raise ValueError("GitHub API 回傳了空內容(通常是短時間內請求太頻繁造成的暫時性問題)")
    return json.loads(resp.text)


@st.cache_data(ttl=120, show_spinner=False)
def load_data_cached(retries=3, backoff=1.5):
    last_err = None
    for attempt in range(retries):
        try:
            return _read_data_once()
        except (ValueError, json.JSONDecodeError, requests.exceptions.RequestException) as e:
            last_err = e
            if attempt < retries - 1:
                time.sleep(backoff * (attempt + 1))
    raise last_err


st.set_page_config(page_title="Q14 不良根因分析", page_icon=":material/troubleshoot:",
                   layout="wide", initial_sidebar_state="collapsed", menu_items={"About": ABOUT_TEXT})
render_chrome("analysis")

if not GITHUB_TOKEN or GITHUB_REPO == "your-org/q14-dashboard":
    st.warning("尚未設定 GitHub 連線(GITHUB_TOKEN / GITHUB_REPO),請確認 Streamlit Secrets 設定。")

try:
    data = load_data_cached()
except Exception as e:
    st.error(f"讀取 GitHub 上的資料時發生錯誤(已自動重試過仍失敗),請稍後再試。錯誤訊息:{e}")
    if st.button("重新嘗試"):
        load_data_cached.clear()
        st.rerun()
    st.stop()

if not data or not data.get("work_orders"):
    st.info("目前還沒有資料。請先到主頁的管理員專區上傳月資料。")
    st.stop()

page_html = render_analysis_html(data)
if hasattr(st, "iframe"):
    # 新版 Streamlit 建議的寫法(舊的 components.html 已列入淘汰)
    st.iframe(page_html, height="content")  # 高度自動貼合內容
else:
    components.html(page_html, height=4800, scrolling=True)
