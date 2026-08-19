# Q14 產品品質儀表板 — 部署說明

這份文件是給要把儀表板正式上線的人(您自己或 IT)看的操作步驟。整體架構:

```
使用者瀏覽器
     ↕
Streamlit Cloud(免費雲端主機)
  └── app.py(Python 程式)
        ├── 解析 Excel
        ├── 讀取 GitHub data.json(顯示資料)
        └── 寫入 GitHub data.json(更新資料)
     ↕
GitHub Repository(免費儲存空間)
  ├── app.py / pipeline_common.py / dashboard_template.py(程式碼)
  ├── requirements.txt(套件清單)
  └── data.json(共用資料,含目前已有的 2026 年 5–7 月資料)
```

一次設定好之後,日常使用只需要:管理員開網頁、輸入密碼、選月份、上傳 Excel;其他人直接開網址看儀表板,不需要登入。

---

## 第一步:建立 GitHub Repository

1. 用**公司的 GitHub 帳號或組織**(不建議用個人帳號,方便之後交接)登入 GitHub,新增一個 Repository。可以設定為 Private(僅供有權限的人透過 Token 存取,不影響 Streamlit App 運作)。
2. 把以下檔案上傳進這個 repo 的根目錄:
   - `app.py`
   - `pipeline_common.py`
   - `dashboard_template.py`
   - `requirements.txt`
   - `data.json`(已經內建目前的 2026 年 5–7 月資料,上線當天就能直接看到真實趨勢)
   - `subcategory_mapping.xlsx`(次類代碼對照表原始檔,備份保留用,目前對照名稱已經內含在 data.json 裡)
3. 記下這個 repo 的完整名稱,格式是 `帳號或組織名稱/repo名稱`,例如 `fuqiang-medical/q14-dashboard`。之後設定 Secrets 會用到。

## 第二步:建立 GitHub Token(讓程式有權限寫回資料)

1. 在 GitHub 右上角頭像 →「Settings」→ 左側選單最下面「Developer settings」→「Personal access tokens」→「Fine-grained tokens」→「Generate new token」。
2. Repository access 選「Only select repositories」,只勾選剛剛建立的那個 repo(範圍越小越安全)。
3. Permissions 裡找到「Contents」,設為「Read and write」。其他權限不用開。
4. 建立後會顯示一長串權杖字串,**只會顯示一次**,先複製起來存好(下一步會用到),之後直接關掉這個頁面即可,不用再回來看。
5. 建議設定一個到期日(例如一年),到期前系統會提醒,屆時重新產生一組換上即可,不是永久有效反而更安全。

## 第三步:註冊 Streamlit Cloud 並連接這個 Repo

1. 前往 [streamlit.io/cloud](https://streamlit.io/cloud),用 GitHub 帳號登入(建議用同一個公司帳號,才能直接看到剛建立的 repo)。
2. 點選「New app」,選擇剛剛的 repo、分支(通常是 `main`)、以及主程式檔案 `app.py`。
3. 先不要急著按 Deploy,點進「Advanced settings」設定 Secrets(下一步)。

## 第四步:設定 Secrets(密碼與權杖,不會出現在程式碼裡)

在 Streamlit Cloud 的 App 設定裡找到「Secrets」欄位,貼上以下內容,並把 3 個值換成您自己的:

```toml
ADMIN_PASSWORD = "請換成您自訂的管理員密碼"
GITHUB_TOKEN = "貼上第二步產生的 GitHub Token"
GITHUB_REPO = "帳號或組織名稱/repo名稱"
```

存檔後點選 Deploy(或如果已經部署過,選 Reboot app 讓新的 Secrets 生效)。

## 第五步:確認上線

1. 部署完成後,Streamlit 會給一個網址,格式類似 `https://xxxx.streamlit.app`。
2. 打開這個網址,應該會直接看到儀表板畫面(跟現在您收到的 dashboard.html 視覺一模一樣)。
3. 在左側「管理員專區」輸入您剛剛設定的密碼、點解鎖,確認可以看到「上傳新月份 Excel」的區塊,且「目前已有月份」顯示 5月、6月、7月。
4. 這個網址就是之後要登記進公司「外部連結管理」入口網站的連結,分享對象依資料敏感度自行選擇部門或指定人員。

---

## 之後每個月怎麼更新資料

1. 開啟儀表板網址 → 左側「管理員專區」輸入密碼解鎖。
2. 選擇這份 Excel 對應的西元年、月份。
3. 上傳 Excel 檔(.xlsx 或早期那種 .xls 格式都可以直接傳,不用轉檔)。
4. 如果選的月份已經有資料,畫面會提示即將覆蓋,勾選確認後才能送出;如果是新月份,直接送出即可。
5. 送出後幾秒內畫面會自動整理,所有人重新整理頁面就會看到最新資料。

補資料(例如現在才要補 1–4 月)操作方式完全一樣,系統會自動依年月排序,不會排錯位置。

## 疑難排解

- **畫面出現「尚未設定 GitHub 連線」或紅色錯誤訊息**:通常是 Secrets 裡的 `GITHUB_TOKEN`、`GITHUB_REPO` 打錯,或 Token 權限沒開對 repo。回到第二、四步檢查。
- **忘記管理員密碼**:回 Streamlit Cloud 的 App 設定 → Secrets,直接把 `ADMIN_PASSWORD` 改成新的密碼,存檔後 Reboot app。
- **想換掉次類對照表**:目前的對照名稱已經寫入 data.json,如果對照表未來有更新,需要重新產生對照內容並更新 data.json 中的 `subcategory_names`(這部分需要請人協助處理,不是單純上傳 Excel 就能完成,可以再回來找我)。
- **上傳後頁面沒有更新**:先確認上傳當下有沒有出現綠色「已更新」的提示;如果有,重新整理頁面即可;如果沒有出現,畫面通常會顯示紅色錯誤訊息,依訊息內容排查(常見是 Token 過期)。
