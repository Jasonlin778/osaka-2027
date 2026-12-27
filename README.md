# Osaka 2027 🏯

大阪・關西旅行 App，2027/1/15–1/21，子庭和彥文兩個人一起用。

手機用 Safari 打開後按「分享 → 加入主畫面」，就能像 App 一樣用，離線也看得到行程。

## 功能

- **行程**：每天的時間表，現在進行到哪一項會標出來
  - 每個行程都有照片，點開看細節、Google 地圖；餐廳會列出菜單
  - 備註一行一個重點，`**粗體**`、¥ 價格、時間、公休會自動上色；一行只寫店名（可加「（說明）」）會變成一張有照片的小卡
  - 最上面有當天的路線小地圖，照時間順序把各站連起來，點編號會跳到那一項
  - 要先訂位、買票的項目有勾選框，任一人勾了兩個人都會看到
  - 「☂ 下雨替代」打開後，每天行程底下會出現下雨備案，畫面會下點小雨
- **名單**：想去的地方、投票、排進行程
- **地圖**：大阪關西的口袋地圖，可以把地點加進名單
- **記帳**：誰付了什麼、自動分帳、日圓和台幣換算
- **資訊**：行前待辦（還沒訂、還沒買的）、航班、住宿、打包清單、緊急聯絡電話；待辦和打包清單點一下才展開
- **私人資料**（在資訊分頁）：入境 QR code、訂位確認截圖只存在自己的手機，不會上傳；點圖全螢幕給人掃

## 技術

- 單一靜態頁 `index.html`，放在 GitHub Pages
- 資料存在 Firebase Firestore，不用登入，兩個人即時同步。大阪的資料放在 `trips/<trip>/osaka/2027/` 底下，和峇里島那趟的資料分開
- `index.html` 有 Content-Security-Policy，只執行自己的程式；改到內嵌程式要重算雜湊（`tools/release.py` 會做）
- `sw.js` 做離線快取，`manifest.webmanifest` 讓它能加到主畫面
- 地圖用 Leaflet，底圖是 OpenStreetMap 海岸線、琵琶湖和主要道路自己做的向量圖層（`basemap.json`）
- 天氣來自 Open-Meteo，出發前 16 天內才會顯示

## 檔案

| 路徑 | 內容 |
| --- | --- |
| `index.html` | 整個 App |
| `seed.json` | 第一次開啟時寫進資料庫的備忘和打包清單 |
| `firestore.rules` | 資料庫權限 |
| `places.json` | 每個地點的地圖連結、座標、照片、營業時間和菜單（2026/12/21 查，12/24 補），還有照片來源 |
| `img/` | 每天的封面照片（Wikimedia Commons，CC 授權） |
| `img/p/` | 行程和店家的照片（Wikimedia Commons，CC 授權，裁切縮小過） |
| `tools/` | 改行程、備份、部署用的 Python 腳本 |
| `AGENTS.md` | 給 AI 助手（Codex 等）的交接說明：資料格式、部署步驟、隱私規則、目前狀態 |

## 維護

改東西前先讀 [`AGENTS.md`](AGENTS.md)。常用：

```
python tools/dump_day.py 3            # 看 1/18 的線上行程
python tools/patch_plan.py spec.json  # 預覽行程修改，加 --write 寫入
python tools/release.py               # 改了 index.html 後：升版本、重算 CSP、檢查
python tools/backup.py                # 備份資料庫到 backup/（不會推上 GitHub）
```
