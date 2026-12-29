# AGENTS.md：給接手的 AI 助手

這份是交接說明。開始任何工作前先讀完，尤其是「安全與隱私」和「部署」兩節：漏掉一步，網站可能整個空白，或把個資放上公開網路。

## 1. 這是什麼

- 子庭和彥文兩人的大阪・關西旅行 App，2027/1/15（五）– 1/21（四）。
- 網址：https://jasonlin778.github.io/osaka-2027/ ，兩人都把它加到 iPhone 主畫面當 App 用。
- Repo：https://github.com/Jasonlin778/osaka-2027 。**這是公開 repo**，推上來的東西任何人都看得到。
- 一律用**繁體中文**回覆。使用者常在手機上看回覆：重點先講，最後如果需要他們決定，就用一個問題加上幾個選項收尾。

### 行程大要（網站上已公開）

| 天 | day | 日期 | 區域 |
| --- | --- | --- | --- |
| 1 | 0 | 1/15 五 | 21:45 抵達關西機場（GK 54），回 Villa Fontaine |
| 2 | 1 | 1/16 六 | 天王寺、日本橋、難波 |
| 3 | 2 | 1/17 日 | 奈良公園、東大寺、阿倍野夜景 |
| 4 | 3 | 1/18 一 | 中崎町、梅田、換飯店 |
| 5 | 4 | 1/19 二 | 京都站、錦市場、寺町 |
| 6 | 5 | 1/20 三 | 新神戶、北野、元町、港邊 |
| 7 | 6 | 1/21 四 | 梅田，20:55 關西機場起飛（AK 177） |

- 住宿：1/15–1/18 Hotel Villa Fontaine Grand 大阪梅田；1/18–1/21 Hotel Hankyu GRAN RESPIRE OSAKA（うめきた温泉 蓮 自費去，不加購戶外泳池）。
- 兩人喜歡：文具、動漫和遊戲、古著、咖啡甜點、燒肉。推薦店家或排路線時以這些為主，同一區塊的店要排成順路的順序。

## 2. 安全與隱私（最重要）

**絕對不能放進 repo、網站或 Firestore 的東西**
- 訂位代號、預約番號、確認碼
- 護照英文姓名、護照號碼
- 訂位人的電話、Email、信用卡資訊
- Visit Japan Web 的 QR code（含護照資料）

這些只能放在使用者自己手機上的「資訊 › 私人資料」（見 §6），或留在確認信裡。行程裡可以寫「已訂 2 位、19:30–19:40、到店在受付機按『予約あり』」這類資訊，但不寫代號。

**照片**
- 只用可自由使用的照片，例如 Wikimedia Commons 的 CC 或公有領域，並在 `places.json` 的 `photos` 記下作者、授權和來源頁。
- 店家官方照、商品官方圖（例如ごろねこサミット）有版權，不能複製。
- 找不到真實照片就用示意圖，設 `mock: true`，網站會標「示意圖」。

**網頁安全**
- Firestore 不用登入：知道路徑的人都能讀寫，而路徑就寫在公開的 `index.html` 裡。所以資料庫裡的內容一律當作不可信。
- 從資料庫來的文字放進 HTML 前一定要經過 `esc()`，它會跳脫 `& < > " '`。
- 資料庫來的網址一律用 `safeUrl()`，只允許 http/https。
- 文件 id 不符 `/^[\w-]{1,80}$/` 的資料會被忽略（在 `sub()` 裡）。
- 不要寫 `onclick="..."` 這類內嵌事件，要用 `addEventListener`：CSP 會擋掉內嵌事件。
- `index.html` 的 CSP 只允許自己這個網站、`www.gstatic.com`（Firebase）、`cdnjs.cloudflare.com`（Leaflet），以及列了 sha256 的內嵌 `<script>`。新增外部程式要同時改 `tools/csp.py` 的 POLICY。
- 這個資料庫還沒鎖。真正的修法是開 Firebase Authentication，再把 `firestore.rules` 限制成只有兩人的帳號能讀寫。這要使用者自己登入 Firebase Console 開設定（見 §9 待辦）。

**代操作的界線**（使用者同意的做法）
- 訂位、買票：查好空位，給官方連結，由使用者自己送出。
- 不要替他們輸入信用卡、驗證碼、密碼，也不要用他們的資料建帳號。
- 測試線上網站時，「我是誰」視窗一律按「取消」，不要替他們選名字。

## 3. 檔案

| 路徑 | 內容 |
| --- | --- |
| `index.html` | 整個 App（HTML、CSS、三段內嵌 JS）。最上面有 CSP meta |
| `sw.js` | 離線快取。`const V = 'osaka-YYYYMMDD-N'` 是版本，改了手機才會抓新檔 |
| `places.json` | 159 個地點、照片來源、標題配圖規則 |
| `img/`、`img/p/` | 封面照和店家照（800×450 JPEG） |
| `basemap.json` | 地圖底圖（OSM 海岸線、道路） |
| `seed.json` | 某個 collection 是空的時候，第一次開啟才會寫進資料庫 |
| `firestore.rules`、`firebase.json`、`.firebaserc` | 資料庫權限（部署要用 firebase CLI 和使用者的登入） |
| `tools/` | 維護用的 Python 腳本，見 §5 |
| `backup/` | `tools/backup.py` 的輸出，已列入 .gitignore，不會推上 GitHub |

## 4. 資料模型

### Firestore

位置：專案 `balitrip-76a21`，路徑 `trips/cGl2p9kEOPclhXLuosuXEFb5/osaka/2027/<collection>`。

Collection 有 `plan`（行程）、`ideas`（名單）、`notes`（備忘）、`expenses`（記帳）、`packing`（打包），另外還有 `settings/fx`（匯率）。

`plan` 每份文件就是一格行程：

| 欄位 | 意思 |
| --- | --- |
| `day` | 0–6，0 = 1/15。REST API 讀出來是字串 |
| `time` | `HH:MM`，排序用 |
| `title` | 標題 |
| `note` | 備註，寫法見下面 |
| `todo` | 行前待辦，格式為「動詞」或「動詞 · 說明」，例：`訂位`、`買票`、`填寫 · Visit Japan Web`。顯示「要先訂位」，勾完顯示「已訂位」（`TODO_DONE` 對照表） |
| `done`、`doneBy` | 勾了沒、誰勾的（`子庭` 或 `彥文`，空字串代表沒記名） |
| `wait` | 還沒勾時改顯示這句，例：`訂位等待店家確認`。勾選時清掉 |
| `doneAs` | 勾完時改顯示這句，例：`已用周遊券`。取消勾選時清掉 |
| `rain: true` | 下雨備案。第一行寫「取代：12:00 中崎町小店」，說明它取代哪一格 |
| `alt`、`ord` | 1/15 抵達後的交通選項卡（`p0a*`），`alt` 是標籤，`ord` 是排序 |

id 慣例：一般格是 `p<day><兩位數>`，例如 `p304` 是 1/18 的第 4 格；雨天備案是 `r<day>..`；1/15 的交通選項是 `p0a0`–`p0a6`。新增時先用 `tools/dump_day.py` 看已有的 id。

### 備註 `note` 的寫法（`index.html` 的 `rich()` 會這樣顯示）

- 一行一個重點，可以用 `**粗體**`；¥ 價格和時間會自動上色。
- `標籤：內容` 會把標籤顯示成粗體。這種行不要再另外加 `**`。
- 一行開頭是 `places.json` 裡的店名（`k` 裡的關鍵字，最長的先比對），就會變成一張有照片的小卡。
  - 可以寫成 `店名（說明）`。
  - 店名部分如果含有 `，。→；：`、`約 5`、`5 分` 這類字，就視為一般文字，不會變成卡片。
- 一行用「、」分隔，而且每段都是店名，就會變成好幾張卡片。
- `標籤：A、B` 會變成有標籤的一組卡片：
  - 標籤含「跳過」，例如「可跳過」，會變淡、不編號。
  - 標籤含「含」也不編號，例如「蓮」的設施。
- 卡片左上角的 ①②③ 代表順路順序：
  - 同一行的店共用一個號碼。
  - 標題或備註裡有「選」的格不編號，例如「三選一」。
  - 只有一站時不編號。

### places.json

```
{ "checked": "2026-12-24",
  "places": [{ "id": "x0", "n": "名稱", "t": "food|cafe|shop|paper|anime|vintage|sight|move",
               "k": ["備註裡比對的關鍵字"], "u": "Google 地圖連結", "ll": [lat, lng], "img": "照片 slug",
               "ja": "日文名", "what": "一句介紹", "hours": "營業時間", "closed": "公休", "visit": "要注意的事",
               "menu": [{ "n": "品名", "ja": "日文", "p": "¥1,200", "star": true }], "menu_url": "...", "price_note": "..." }],
  "pics":   [[["標題關鍵字"], "照片 slug", "選填：地圖連結"]],
  "photos": { "slug": { "cap": "說明", "by": "作者", "lic": "CC BY-SA 4.0", "pg": "來源頁", "mock": true } } }
```

- 寫回時用 `json.dumps(P, ensure_ascii=False, indent=1)`。
- 新照片放 `img/p/<slug>.jpg`，用 `tools/crop.py` 裁成 800×450。

## 5. 工具（`tools/`，只用 Python 標準函式庫；`crop.py` 另外要 Pillow）

| 指令 | 用途 |
| --- | --- |
| `python tools/dump_day.py 3` / `all` | 印出線上的某天行程（含待辦狀態） |
| `python tools/patch_plan.py spec.json` | 先預覽修改；確認後加 `--write` 寫入（格式見 `tools/example-spec.json`） |
| `python tools/blocks.py` | 列出每個有多家店的區塊和座標，用來檢查順路 |
| `python tools/backup.py` | 把所有資料備份到 `backup/` |
| `python tools/release.py` | 部署前：升版本、重算 CSP、檢查語法 |
| `python tools/wait_live.py <版本>` | 等 GitHub Pages 上線 |
| `python tools/csp.py --check` | 檢查 CSP 雜湊是否過期 |
| `python tools/crop.py 原圖 img/p/slug.jpg` | 做店家照片 |

`patch_plan.py` 有防覆蓋機制：讀了之後如果有人在手機上改過同一格，寫入會失敗。這時重讀再改。

## 6. 私人資料（資訊分頁）

- 截圖只存在那支手機瀏覽器的 IndexedDB（`osaka-vault`），不上傳、不同步，兩支手機要各自加。
- 從 2026-12-28 起不用手勢，點一下就打開，存的是未加密的原圖。舊版用手勢加密過的資料，第一次打開時要畫一次原本的手勢轉換。
- 同一區有「Visit Japan Web 官網登入」和「Gmail 找訂位確認信」兩個快速連結。
- iPhone 的 Safari 和「加入主畫面」的 App 儲存空間是分開的。Safari 網頁 7 天沒開，資料可能被清掉。請使用者在主畫面 App 裡加截圖，相簿原圖留著備份。

## 7. 部署

**只改 Firestore 行程**（`patch_plan.py`）不用部署，兩支手機會即時更新。

**改到 `index.html`、`sw.js`、`places.json`、`img/`** 要照這個順序：

1. 修改。
2. `python tools/release.py`：升版本、重算 CSP、檢查。沒有出現 `checks passed` 就不要推。
3. `git add …`、`git commit`、`git push origin main`（只有 main，沒有其他分支）。
4. `python tools/wait_live.py <版本>`。
5. 打開線上網站檢查：
   - 頁面正常顯示，console 沒有 CSP violation
   - 改到的地方真的變了
   - 「我是誰」按取消

**CSP 雜湊**：內嵌 `<script>` 只要改了一個字（包括 `?v=` 版本號），雜湊就會變。沒重算的話，那段程式會被瀏覽器擋掉，整個 App 變空白。`release.py` 會處理；如果手動改版本號，一定要跑 `python tools/csp.py`。

本機預覽：在 repo 根目錄執行 `python -m http.server 8765`，打開 http://localhost:8765 。注意它連的是**線上的資料庫**，不要在本機寫測試資料。

## 8. Firestore 用量

- 免費方案每天 50,000 次讀取，整個 App 共用。每讀一次整個 `plan` 約 110 次讀取，每次打開 App 也會把所有 collection 讀一遍。
- 不要寫輪詢資料庫的迴圈，測試時也少重整頁面。
- 額度在太平洋時間午夜重置，冬天是台灣時間 16:00。2026-12-28 曾經用完過，那時讀取都回 429 `Quota exceeded`，但寫入還能用。2026-12-29 16:00 重置後，到 23:30 又用完了，還沒查是什麼在讀。
- 讀取額度用完時：已開著網站的瀏覽器分頁還有本機快取，可以在那個分頁的 console 用 `firebase.firestore().collection(...).get({source:'cache'})` 讀現在的內容；寫入用只 PATCH、不先讀的腳本。

## 9. 目前狀態（2026-12-29）

- **1/18 午餐 純（p304）**：確認信是 13:00，但行程因為早上重排改成 13:30，畫面顯示「訂位要改成 13:30」。還沒決定要改回 13:00，還是去改訂位。
- **1/17 午餐 Rasa Bojun（p207）**：Gurunavi 已送出，顯示「訂位等待店家確認」，收到確認信再勾。
- **1/21 是照使用者給的順序排的**：gardens umekita → LUCUA → 午餐 Papa Milano（p605，12:30）→ 阪急 B1 → 大丸 13F → KITTE Blue Trick → 16:30 拿行李，Haruka 45 之後不動。
- **要買的東西**：使用者指定的購物清單寫成備註裡的粗體 `**買…**`，放在該店那一行的括號裡，或該格備註的第一行（1/16 Bread, Espresso、1/17 唐吉訶德（藥妝清單從しまむら搬過來）、1/18 扭蛋之森、HEP FIVE、LINKS、Grand Front、1/19 京都水族館、1/21 LUCUA LOFT、Haruka 45 那格）。改這些格子時保留粗體那行。
- **1/19 中村藤吉本店 京都站店（p418，18:50）**：東洋亭晚餐後、AEON 前，AEON 改成 19:45 到 21:00。
- **已訂好**：
  - 1/16 Bread, Espresso 8:00
  - 1/21 Papa Milano 12:30
  - 1/16 藏壽司難波 19:00
  - 1/18 純 13:00（時間待定，見上）
  - 1/18 藏壽司梅田 19:30
  - 1/19 敘敘苑 11:00
- **已用周遊券**：Harukas 300、布引香草園纜車。
- **無法訂位，現場排**：BUNGO 天王寺午餐、客美多、東洋亭。
- **待提議**：用 Firebase Authentication 把資料庫鎖起來（要使用者到 Console 開設定、用 firebase CLI 部署 rules）。
- 其他還沒完成的行前待辦，用 `python tools/dump_day.py all` 看 `todo=` 沒有 `done` 的項目。
