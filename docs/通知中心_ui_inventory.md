# 通知中心 UI Inventory（icon 層級）

> 用途：E2E 測試案例的視覺斷言參考。
> 來源：Figma `AiCard 智慧名片 LINE OA` / section `06_通知中心` (15491:16875)
> 視覺 reference：`assets/figma/notification/*.png`
>
> ⚠️ **MCP 限制說明**：經 `get_metadata` 與 `get_design_context` 驗證，本 section 內所有目標 frame（如 `15491:17127`）在 Figma 檔案中都被 **flatten 為單一 PNG bitmap**（type = `rounded-rectangle`，無 child node 暴露）。這代表：
> - 個別 icon／button／text 沒有獨立的 Figma node ID。
> - Selector mapping 須在前端實作時自行賦予 `data-testid` 或語意 selector，**不能仰賴 Figma node ID**。
> - 以下 inventory 以 frame 視覺切版為單位，每個 leaf element 給出**建議 testid 名稱**＋父 frame node ID 作 mapping。

---

## 通用元件（跨頁複用）

### StatusBar（系統列，所有 List 頁通用）
- `statusBar.time` — text「9:41」（左上）
- `statusBar.signal` — 訊號 icon
- `statusBar.wifi` — Wi-Fi icon
- `statusBar.battery` — 電池 icon

### AppHeader（List 頁通用，三個 List 頁完全一致）
- `header.title` — text「通知中心」（粗體置中）
- `header.subtitle` — text「https://www.web」（小字，灰色）
- `header.shareIcon` — 分享 icon（右上方框內向上箭頭，可點擊）
- `header.closeIcon` — 「✕」icon（右上最右側，可點擊）
- header 無左側 back 鍵（為 LIFF 全頁開啟模式）

### TabBar（List 頁通用，三 tab 互斥 active 狀態）
位置：header 下方 horizontal pill chips，三顆並排。
- `tab.invite` — 「邀請」chip
  - active 樣式：藍底白字 + badge 內白底藍字
  - inactive 樣式：灰底深字 + badge 灰圓黑字
  - 內含 `tab.invite.badge` — 數字 badge（範例「24」）
- `tab.recomm` — 「推薦」chip
  - 內含 `tab.recomm.badge` — 數字 badge（範例「10」）
- `tab.share` — 「分享」chip
  - 內含 `tab.share.badge` — 數字 badge（範例「8」）

### InfoBanner（List 頁通用，TabBar 下方提示列）
- 灰色置中小字提示，文案隨 tab 切換：
  - 邀請 tab：「未開『自動同意申請』時，需手動審核所有人申請」（PRD 推測；視覺上首頁有此提示）
  - 推薦 tab：「你還未擁有對方名片，推薦您收入」
  - 分享 tab：「對方還未擁有你的名片，立即分享給他」
- testid：`infoBanner.text`

### NotificationItem（List item base，三 list 共用骨架）
- `item.avatar` — 圓形頭像（左側）
  - fallback：未提供頭像時顯示對方姓名首字／預設 icon（細節需 PRD 補充）
- `item.title` — 標題行（粗體）：含對方姓名（彩色 highlight）+ 動詞描述
- `item.company` — 公司資訊行（灰色小字，可截斷成「Global Integrated Digital S...」）
- `item.message` — 訊息預覽（多行，灰色，會截斷）
- `item.time` — 時間（灰色小字「30 分鐘前」）
- `item.primaryBtn` — 主 CTA（藍底白字 pill）
- `item.secondaryBtn` — 次 CTA（灰底深字 pill「忽略」）

> 三個 list 的差異在 `item.title` 動詞、`item.message` 是否顯示、`item.primaryBtn` 文案。詳見最下方差異總表。

---

## 邀請列表頁 (15491:17127)

> 視覺：`assets/figma/notification/flow_invite_off__notification_invite_1.png`（390×2078）

**Frame 結構**
- StatusBar
- AppHeader
  - title「通知中心」
  - subtitle「https://www.web」
  - shareIcon、closeIcon
- TabBar
  - tab.invite（**active 藍底**）+ badge「24」
  - tab.recomm（inactive）+ badge
  - tab.share（inactive）+ badge
- InfoBanner — 「未開『自動同意申請』時，需手動審核所有人申請」（提示文案）
- NotificationItem（重複，可滾動，列表項約 7 筆/螢幕）
  - `item.avatar` — 圓形頭像
  - `item.title` — 「**同子瑜** 想收入你的名片」（姓名彩色，動詞為「想收入你的名片」）
  - `item.companyInline` — 對方公司名（同行右側，灰色，可截斷）
  - `item.message` — 訊息預覽（白底圓角框）「您好，我是李大同…」
  - `item.time` — 「30 分鐘前」
  - `item.acceptBtn` — **「同意」**（藍底白字 pill，藍 #2698EB 系）
  - `item.ignoreBtn` — **「忽略」**（灰底深字 pill）

---

## 推薦列表頁 (15491:17126)

> 視覺：`assets/figma/notification/flow_recomm_off__notification_recomm_1.png`

**Frame 結構**
- StatusBar
- AppHeader（同通用）
- TabBar
  - tab.invite（inactive）
  - tab.recomm（**active 藍底**）+ badge「10」
  - tab.share（inactive）
- InfoBanner — 「你還未擁有對方名片，推薦您收入」
- NotificationItem（重複）
  - `item.avatar` — 圓形頭像（人像照片）
  - `item.title` — 「推薦你收入 **Rach Chen** 的名片」（動詞「推薦你收入」、姓名藍色）
  - `item.message` — 「您好，我是 Rach，很高興有機會與您交流合作。」（白底圓角框）
  - `item.time` — 「30 分鐘前」
  - `item.acceptBtn` — **「收入」**（藍底白字 pill）
  - `item.ignoreBtn` — **「忽略」**（灰底深字 pill）

> ⚠️ 注意：dossier 列出此按鈕為「收入名片夾」，實機 Figma 視覺實為「**收入**」二字（簡化版）。建議測試以視覺為準。

---

## 分享列表頁 (15491:17125)

> 視覺：`assets/figma/notification/flow_share_off__notification_share_1.png`

**Frame 結構**
- StatusBar
- AppHeader（同通用）
- TabBar
  - tab.invite、tab.recomm（inactive）
  - tab.share（**active 藍底**）+ badge「8」
- InfoBanner — 「對方還未擁有你的名片，立即分享給他」
- NotificationItem（重複，**布局與 邀請／推薦 略不同**：無 message 預覽框）
  - `item.iconBox` — 左側為**藍色名片 icon**（不是頭像）
  - `item.title` — 「**分享我的名片**　·　Global Integrated Digital Solu...」（標題 + 公司行）
    - 第二行「給 **黃士軍 董事長**」（給對方姓名，彩色 highlight）
  - `item.time` — 「30 分鐘前」
  - `item.shareBtn` — **「分享」**（藍底白字 pill）
  - `item.ignoreBtn` — **「忽略」**（灰底深字 pill）

> ⚠️ 與邀請／推薦差異：分享 tab 使用 **名片 icon** 而非頭像，且**無訊息預覽框**。

---

## 點擊後狀態

### 已收入至名片夾 (16671:47597)
> 視覺：`assets/figma/notification/recomm_already_received.png`

點擊推薦列表的「收入」按鈕成功後，**列表頁上方 InfoBanner 區塊**被取代為一條結果 banner：

- `result.banner` — 灰色 pill banner 置於 TabBar 下方
  - `result.banner.icon` — 藍色資料夾／名片夾 icon（左）
  - `result.banner.text` — 「**已收入名片**」（粗體深字）
- 列表項（其他項）保持原貌
- ⚠️ 此狀態為**對方有自動同意 ON** 的回饋

### 已送出申請 (16671:47598)
> 視覺：`assets/figma/notification/recomm_request_sent.png`

點擊推薦列表的「收入」按鈕，但**對方自動同意 OFF**時的 banner：

- `result.banner` — 同樣位於 TabBar 下方
  - `result.banner.icon` — 藍色紙飛機／傳送 icon（左）
  - `result.banner.text` — 「**已送出申請**」（粗體深字）
- 列表項保持原貌

> ⚠️ 兩種「已收入／已送出」皆為**列表頁的 inline banner 變化**，不是獨立全頁。實作上是在同一頁面切換 `result.banner` 內容。

---

## Flex Messages（LINE 對話內泡泡）

所有 Flex Message 都顯示在 LINE OA 對話視窗內，外層共用：

### 共用對話框 chrome（每張 Flex 上方都有）
- `lineChat.statusBar` — 系統列（同上）
- `lineChat.header.back` — 「<」返回 icon
- `lineChat.header.shieldIcon` — 綠色官方帳號盾牌 icon
- `lineChat.header.title` — 「AiCard 智慧名片」
- `lineChat.header.searchIcon` — 放大鏡 icon
- `lineChat.header.menuIcon` — 三條線目錄 icon
- `lineChat.header.hamburgerIcon` — 三橫線 icon
- `lineChat.dateChip` — 「Today」灰色 pill
- `lineChat.botAvatar` — 圓形小機器人 icon（每則訊息左側）
- `lineChat.timestamp` — 「12:00」（訊息右側時間）
- `lineChat.footer.keyboardIcon` — 鍵盤 icon（左下）
- `lineChat.footer.menuLabel` — 「Menu ▴」（中下）

---

### 邀請 Flex (15491:17123)
> 視覺：`assets/figma/notification/flex_invite_2.png`、`flow_invite_off__flex_invite_1.png`

**結構（自上而下）**
1. `flex.header.bubble` — 灰色文字泡泡：「同意 使用者 收入你的名片　·　Global Integrated Digital Solutions & Advanced Technology Holdings」
2. `flex.card`（白底圓角卡）
   - `flex.card.message` — 上方訊息預覽：「您好，我是 Jason，很高興與您認識。期待未來交流合作，分享想法與經驗，謝謝！」
   - `flex.card.avatar` — 大圓角方形頭像（人像照片）
   - `flex.card.name` — 「使用者」（粗體大字）
   - `flex.card.role` — 「Product Manager」（藍色職稱）
   - `flex.card.company` — 「Global Integrated Digital Solutions & Advanced Technology Holdings」（藍色公司名，可換行）
   - 分隔線
   - `flex.card.acceptBtn` — **「同意」**（藍底白字 pill，主按鈕）
   - `flex.card.ignoreBtn` — **「忽略」**（灰底深字 pill）
   - `flex.card.viewCardBtn` — **「查看名片 ↗」**（灰底深字 pill，含外連箭頭）

---

### 推薦 Flex (16671:48693)
> 視覺：`assets/figma/notification/flex_recomm_3.png`

**結構**
1. `flex.header.bubble` — 灰色文字泡泡：「推薦你收入 對方 的名片」
2. `flex.card`
   - `flex.card.message` — 「您好，我是 Jason，很高興與您認識。期待未來交流合作，分享想法與經驗，謝謝！」
   - `flex.card.avatar` — 大頭像
   - `flex.card.name` — 「對方」
   - `flex.card.role` — 「Product Manager」
   - `flex.card.company` — 「Global Integrated Digital Solutions & Advanced Technology Holdings」
   - 分隔線
   - `flex.card.collectBtn` — **「收入名片夾」**（藍底白字 pill，主按鈕）
   - `flex.card.ignoreBtn` — **「忽略」**（灰底深字 pill）
   - `flex.card.viewCardBtn` — **「查看名片 ↗」**

---

### 通過申請+自動傳送 OFF Flex (16996:35514)
> 視覺：`assets/figma/notification/flex_pass_with_auto_send_off_6.png`

**結構**
1. `flex.header.bubble` — 灰色文字泡泡：「使用者 已通過你的申請」（**無公司名後綴**）
2. `flex.card`（**精簡版，無 message preview、無 ignore 按鈕**）
   - `flex.card.avatar` — 大頭像
   - `flex.card.name` — 「使用者」
   - `flex.card.role` — 「Product Manager」
   - `flex.card.company` — 公司名
   - 分隔線
   - `flex.card.shareMyCardBtn` — **「分享我的名片給對方」**（藍底白字 pill，**此 Flex 獨有的條件按鈕**）
   - `flex.card.viewCardBtn` — **「前往他的名片 ↗」**（灰底深字 pill，文案不同於上面兩張的「查看名片」）

> 比較版 `flex_pass_3.png`（自動傳送 ON 精簡版）：
> - **無** `shareMyCardBtn`
> - 只有 `flex.card.viewCardBtn` 一顆「前往他的名片 ↗」

---

### 已收入 Flex (16671:80489)
> 視覺：`assets/figma/notification/flex_received_8.png`

**結構**（最精簡版）
1. `flex.header.bubble` — 灰色文字泡泡：「使用者 已收入你的名片　·　Global Integrated Digital Solutions & Advanced Technology Holdings」
2. `flex.card`
   - `flex.card.avatar` — 大頭像
   - `flex.card.name` — 「使用者」
   - `flex.card.role` — 「Product Manager」
   - `flex.card.company` — 公司名
   - 分隔線
   - `flex.card.viewCardBtn` — **「查看名片 ↗」**（**唯一一顆按鈕**，灰底深字 pill）
   - **無**任何 accept／ignore／share 按鈕

---

## 三個列表頁的差異總表

| 元素 | 邀請 (15491:17127) | 推薦 (15491:17126) | 分享 (15491:17125) |
|---|---|---|---|
| Tab badge 範例值 | 24 | 10 | 8 |
| InfoBanner 文案 | 未開『自動同意申請』時，需手動審核所有人申請 | 你還未擁有對方名片，推薦您收入 | 對方還未擁有你的名片，立即分享給他 |
| Item 左側視覺 | 圓形頭像 | 圓形頭像 | **藍色名片 icon**（非頭像） |
| Item 標題動詞 | **想收入**你的名片 | **推薦你收入** {對方} 的名片 | 分享我的名片　給 {對方} |
| 公司資訊位置 | 標題行右側 inline | 無 inline | 標題行右側 inline |
| 訊息預覽框 | 有（白底圓角） | 有（白底圓角） | **無** |
| 主動作按鈕 | **同意**（藍底白字） | **收入**（藍底白字） | **分享**（藍底白字） |
| 次動作按鈕 | 忽略（灰底） | 忽略（灰底） | 忽略（灰底） |
| 點擊後狀態 banner | （PRD 預期：類似銀色 banner，待確認） | 已收入名片 ／ 已送出申請（兩種） | （未在 Figma 提供，PRD 待確認） |

---

## 四個 Flex Message 差異總表

| 元素 | 邀請 (15491:17123) | 推薦 (16671:48693) | 通過申請+自動傳送off (16996:35514) | 已收入 (16671:80489) |
|---|---|---|---|---|
| header bubble 文案 | 同意 {使用者} 收入你的名片　·　{公司} | 推薦你收入 {對方} 的名片 | {使用者} 已通過你的申請 | {使用者} 已收入你的名片　·　{公司} |
| 卡片內 message preview | 有 | 有 | **無** | **無** |
| 主 CTA | 同意（藍） | 收入名片夾（藍） | 分享我的名片給對方（藍） | （無主 CTA） |
| 次 CTA | 忽略（灰） | 忽略（灰） | （無 ignore） | （無 ignore） |
| 第三按鈕 | 查看名片 ↗（灰） | 查看名片 ↗（灰） | 前往他的名片 ↗（灰） | 查看名片 ↗（灰） |
| 條件按鈕 | — | — | **「分享我的名片給對方」**（自動傳送 OFF 才出現，與 `flex_pass_3` 自動傳送 ON 版相比多此鍵） | — |

---

## 已知 Ambiguity（單靠 metadata／visual 無法確定，需 PRD／後端補充）

1. **Avatar fallback 規則** — 無頭像時顯示什麼？姓名首字？預設灰色 icon？Figma 上每筆都顯示真實照片，無 fallback 範例。
2. **訊息預覽截斷字數** — 視覺上看起來會在 2 行截斷，但精確字數未標示。
3. **Tab badge 上限顯示** — badge 數量超過 99 時是否顯示「99+」？視覺只有 ≤24 範例。
4. **公司名截斷規則** — 「Global Integrated Digital S...」截斷處可能依寬度而非字數。
5. **「忽略」按鈕點擊後 UX** — 是 list 項立即移除？還是淡出？視覺無 transition。
6. **點擊「同意」與「收入」後的列表變化** — 該 list item 是否消失？或變灰？dossier 顯示推薦 list 是切換 banner，但「邀請-同意」後 list 行為未在 Figma 看到。
7. **空列表狀態（empty state）** — 三個 tab 在 0 筆通知時顯示什麼？Figma 未提供 empty state frame。
8. **分享 tab 的點擊後狀態** — 推薦 tab 有「已收入／已送出申請」兩種 banner，但分享 tab 點擊後是否也有對應 banner？dossier 與 Figma 都未列出。
9. **InfoBanner 文案在邀請 tab** — 邀請 list 第一張視覺有提示文字但在縮圖中模糊難辨；以上文案為 PRD 推測，需 cross-check。
10. **「同子瑜」「李大同」「Rach Chen」「黃士軍」等名字** — 都是 Figma 內 placeholder 文案，實際資料來自後端。
