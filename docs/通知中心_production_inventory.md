# 通知中心 Production Truth Inventory

> **來源**：`aicard_app/src/features/notify` 實際 production code
> **用途**：E2E 測試 selector 與斷言依據；highlight 與 PRD (`aicard-lineoa-doc/06_通知中心.md`) 衝突
> **產出時間**：2026-05-08

---

## 1. 路由與 Tab

| 項目 | 值 |
|---|---|
| Route path (`ROUTE_PATHS.NOTIFY`) | `/notify` |
| 別名路徑 (Rich Menu 入口，共用同一個 NotifyPage) | `/friend-requests` (`ROUTE_PATHS.FRIEND_REQUESTS`) |
| URL search param | `?tab=<id>` |
| Tab IDs (按順序) | `apply` / `pending` / `share` |
| Tab 顯示文字 | `邀請` / `推薦` / `分享` |
| Default tab | `apply` (當 `?tab` 缺失或為非合法值時) |
| 切換 tab 行為 | 呼叫 `navigate(`/notify?tab=<id>`)` 同步更新網址 |
| `document.title` | `通知中心` (進入 page 時設定，離開時還原為 `AiCard`) |
| 頁面 root className | `min-h-[100dvh] w-full max-w-full mx-auto flex flex-col bg-[#FFFFFF]` |

來源：
- `aicard_app/src/routes/paths.ts:35-37`
- `aicard_app/src/features/notify/pages/NotifyPage.tsx:30-60`
- `aicard_app/src/features/notify/constants/index.ts:5-11`

---

## 2. 三個 Tab 的內容差異

| Tab | data 來源 | 列表組件 | 主按鈕 (label) | 次按鈕 (label) | EmptyState 標題 | EmptyState 描述 | ContentHeader 描述 |
|---|---|---|---|---|---|---|---|
| `apply` (邀請) | `applyNotifications` (types: `CARD_COLLECT_REQUEST` + `SECOND_COLLECT_REQUEST`, accept=`PENDING`) | `FriendRequestItem` (`type='request'`) | `同意` (handler: `onApprove → handleAccept`) | `忽略` (handler: `onReject → handleIgnore`) | `尚無邀請` | `未開啟「自動同意申請」時\n可在此審核所有想收入你名片的申請` | `未開啟「自動同意申請」時，需手動審核所有名片申請` |
| `pending` (推薦) | `pendingNotifications` (types: `CARD_RECEIVED`, accept=`PENDING`) | `FriendRequestItem` (`type='pending'`) | `收入` (handler: `onProcess → handlePendingProcess`) | `忽略` (handler: `onReject → handleIgnore`) | `尚無推薦` | `你還未擁有對方名片\n推薦您收入，讓連結更完整` | `你還未擁有對方名片，推薦您收入` |
| `share` (分享) | `recommendNotifications` (types: `CARD_RECOMMEND_SEND`, accept=`PENDING`) | `ShareItem` | `分享` (handler: `onShare → acceptRequest`) | `忽略` (handler: `onIgnore → ignoreRequest`) | `尚無分享` | `對方還未擁有你的名片\n立即分享，建立雙向聯繫！` | `對方還未擁有你的名片，立即分享，建立雙向聯繫！` |

> **重要**：`apply` tab 在 `FriendRequestItem` 中傳入 `myCompany={notification.receiverCompany}`（接收者的公司），`pending` 則傳 `myCompany={notification.senderCompany}`（發送者的公司）。
>
> 時間欄位：`apply` 顯示 `formatTime(updateTime)`，`pending` 與 `share` 顯示 `formatTime(createTime)`。

每個 tab 旁的 badge 數字依序對應：`applyTotalCount` / `pendingTotalCount` / `recommendTotalCount`。

---

## 3. FriendRequestItem 視覺斷言點 (apply / pending 共用)

### 容器與佈局
- 最外層 wrapper: `flex flex-col w-full`
- 內容容器 (點擊跳轉至名片詳情): `flex gap-[9px] px-4 py-5 bg-[#EFF6FF] cursor-pointer`
- 點擊容器跳轉路徑: `/card/detail/${cardId}`（透過 `react-router-dom navigate`）

### 大頭貼
- Wrapper: `w-12 h-12 bg-gray-200 rounded-full flex-shrink-0`
- 有 `avatarUrl`：`<img>` className `object-cover w-full h-full rounded-full`
- 無 `avatarUrl` (fallback)：div className `flex items-center justify-center w-full h-full text-gray-500 bg-gray-300 rounded-full`，內容為 `props.userName.charAt(0)`

### 標題行 (兩種變體)

**type = 'request' (邀請):**
- Wrapper: `mb-3 font-bold text-[16px] w-full min-w-0` 內為 `flex flex-col`
- 第一行: `<div class="flex items-center gap-2">`
  - `<span class="text-[14px] text-black">同意</span>`
  - `<span class="text-[14px] text-[#2263EB]">{userName}</span>`
- 第二行: `<div class="flex items-center gap-1">`
  - `<span class="text-[14px] text-black">收入你的名片</span>`
  - 若有 `myCompany`：`<span style="font-family:Inter; font-weight:500; font-size:12px; line-height:100%;" class="text-[#878D96]">· {myCompany}</span>`

**type = 'pending' (推薦):**
- Wrapper 同上，內為 `flex items-center gap-[4px] flex-wrap`
- `<span class="text-[14px] text-black whitespace-nowrap">推薦你收入</span>`
- `<span class="text-[14px] text-[#2263EB] whitespace-nowrap">{userName}</span>`
- `<span class="text-[14px] text-black whitespace-nowrap">的名片</span>`
- **注意**：pending 標題在 production 完全 **沒有** 顯示公司名稱（`myCompany` prop 雖傳入但僅 request 變體用到）。

### 訊息氣泡 (Speech Bubble)
- 容器: `relative flex flex-row items-end gap-2 min-w-[232px] w-full p-3 mb-1 bg-white rounded-2xl cursor-pointer transition-all duration-300`
- 點擊行為：`stopPropagation` + toggle `isExpanded` 狀態
- 小尾巴 SVG：`absolute top-[-3px] left-[9px] z-[2] -translate-x-[9px]`，`fill="white"`
- 文字 `<p>` className：
  - 收合 (`isExpanded === false`)：`text-[14px] text-[#747474] break-words line-clamp-1 h-[26px] leading-[26px]`
  - 展開：`text-[14px] text-[#747474] break-words leading-relaxed`
- ChevronDownIcon：`w-5 h-5`，展開時加 `rotate-180`

### 時間
- `<div class="mb-3 text-[13px] text-gray-400">{time}</div>`

### 動作按鈕區
- 容器: `flex justify-end gap-2 text-[14px] font-medium text-white` (內含 `e.stopPropagation()` 包覆)

**主 CTA (request='同意' / pending='收入'):**
- className: `flex items-center justify-center gap-1 px-6 py-2 bg-[#0EA5E9] rounded-[24px]`

**次 CTA (`忽略`):**
- className: `flex items-center justify-center px-6 py-2 bg-[#BCBCBC] rounded-[24px]`
  - (request 多了 `gap-1`，pending 與兩個忽略都沒有 gap)

### 列表收尾
- 若 `isLast=true`：渲染 `<NotifyListFooter />` (預設 `variant='friendRequest'`)
- Footer className：`w-full h-20`
- Friend request gradient: `linear-gradient(180deg,#EFF6FF 0%, rgba(239, 246, 255, 0) 50%)`

來源：`aicard_app/src/features/notify/components/FriendRequestItem.tsx`

---

## 4. ShareItem (share tab 專用)

### 容器
- className：`flex flex-row justify-center items-center p-[20px_16px] w-full h-[161px] bg-[#EFF6FF] overflow-hidden cursor-pointer`
- 非最後一筆：附加 `border-b border-[#C7C7CC]`
- 點擊行為：跳轉到 `/cardholder/card?id=${cardId}` (與 FriendRequestItem 跳轉路徑 `/card/detail/${cardId}` **不同**)

### 圖示 (取代大頭貼)
- 外圈：`w-[55px] h-[50px]` flex-col 容器
- 內部圓：`w-[50px] h-[50px] bg-white rounded-full flex justify-center items-center p-[16px]`
- Icon: `<InsertCardIcon className="w-[24px] h-[24px] text-[#2263EB] flex-shrink-0" />`

### 標題（**雙行**結構，無訊息氣泡）

第一行容器：`flex items-center gap-[4px] overflow-hidden w-full`
- `<span class="font-inter font-bold text-[16px] text-black ... whitespace-nowrap flex-shrink-0">分享我的名片</span>`
- 若有 `myCompany`：`<span class="font-medium text-[12px] text-[#878D96] truncate min-w-0 leading-normal">·&nbsp;{myCompany}</span>`

第二行容器：`flex flex-col items-start`
- `<span class="font-inter font-bold text-[16px] text-[#17191F] pt-[4px]">給 <span class="text-[14px] text-[#2263EB]">{recommenderName}</span> {recommenderTitle}</span>`
- 時間：`<span class="font-inter font-normal text-[12px] text-[#AFB3B9] pt-[4px] leading-none">{time}</span>`
  - 注意 ShareItem 時間色 `#AFB3B9`，FriendRequestItem 時間色 `text-gray-400` (#9CA3AF)，兩者不同。

### 動作按鈕
- 容器: `flex justify-end gap-[8px]` (含 stopPropagation)
- 主 CTA `分享`：
  - button className: `flex justify-center items-center px-[24px] h-[40px] gap-[8px] bg-[#11A1E9] rounded-full`
  - 內 `<span>` className: `font-inter font-medium text-[14px] text-white`
  - **注意顏色 `#11A1E9` 與 FriendRequestItem 主按鈕 `#0EA5E9` 不同**
- 次 CTA `忽略`：
  - button className: `flex justify-center items-center px-[24px] w-[76px] h-[40px] bg-[#D2D2D2] rounded-full`
  - 內 `<span>` className: `font-inter font-normal text-[14px] text-[#FFFFFF]`
  - **注意顏色 `#D2D2D2` 與 FriendRequestItem 次按鈕 `#BCBCBC` 不同**

### 列表收尾
- 若 `isLast=true`：`<NotifyListFooter variant="recommend" />`
- Recommend gradient: `linear-gradient(180deg, #EFF6FF 0%, rgba(239, 246, 255, 0) 100%)`

> **Bug-smell**：ShareItem import 了 `ShareButtonIcon` 但檔案中未實際使用 (僅 `InsertCardIcon` 渲染)。

來源：`aicard_app/src/features/notify/components/ShareItem.tsx`

---

## 5. SegmentedControl (Tab Bar)

### 群組容器 (`SegmentedControlGroup`)
- 外層: `w-full`
- 內層: `flex gap-2 w-full`
- 在 NotifyPage 中包覆於 `<div class="flex flex-row items-center justify-center w-full px-4 pt-6 h-[64px]">`
- 整個 header (含 SegmentedControl + NotifyContentHeader) 在有資料時 `position: fixed; top:0; left:0; w-full; z-10; bg-[#FFFFFF]`，並透過 `useRef` 動態量測高度設為 `<main>` 的 `paddingTop` 撐版面

### 單一 Tab 按鈕 (`SegmentedControl`)
- HTML: `<button type="button">`
- Base className: `flex flex-1 justify-center items-center gap-2 h-[40px] px-[16px] py-[8px] rounded-[1000px] transition-colors duration-200`
- Active：`bg-[#2263EB] text-white`
- Inactive：`bg-[#F2F2F2] text-[#747474]`

### Tab 文字
- `<span class="text-[14px] font-medium leading-[1.5] whitespace-nowrap">{text}</span>`

### Tab 數量徽章 (badge)
- Base: `flex items-center justify-center size-[20px] rounded-[12px] text-[10px] font-bold`
- Active：`bg-white text-[#2263EB]`
- Inactive：`bg-[#C8CBCF] text-white`
- 內容：`{count}` (數字直接 render，**不會 +99 截斷**)

來源：`aicard_app/src/features/notify/components/SegmentedControl.tsx`

---

## 6. NotifyContentHeader / EmptyState 文案表

### NotifyContentHeader（頂部說明條，僅在 hasActiveContent=true 時顯示）

| `type` | 觸發條件 | 描述文字 |
|---|---|---|
| `invite` | `activeId === 'apply'` 且該 tab 有資料 | `未開啟「自動同意申請」時，需手動審核所有名片申請` |
| `recommend` | `activeId === 'pending'` 且該 tab 有資料 | `你還未擁有對方名片，推薦您收入` |
| `share` | `activeId === 'share'` 且該 tab 有資料 | `對方還未擁有你的名片，立即分享，建立雙向聯繫！` |

容器 className: `w-full border-b border-[#E5E5E5] bg-[linear-gradient(180deg,rgba(239,246,255,0)_50%,#EFF6FF_100%)]`
內部: `flex flex-col items-center gap-1 px-4 pt-4 pb-4 text-center`
文字: `font-inter text-[12px] font-medium leading-normal text-[#878D96]`

### EmptyState (僅在該 tab 無資料時顯示，且此時 NotifyContentHeader 不渲染)

| Tab | title | description (含 `\n` 換行) |
|---|---|---|
| apply | `尚無邀請` | `未開啟「自動同意申請」時\n可在此審核所有想收入你名片的申請` |
| pending | `尚無推薦` | `你還未擁有對方名片\n推薦您收入，讓連結更完整` |
| share | `尚無分享` | `對方還未擁有你的名片\n立即分享，建立雙向聯繫！` |

EmptyState 組件結構：
- 外層: `flex items-center gap-4 px-4 pt-8`
- 圖示框: `flex shrink-0 justify-center items-center w-[56px] h-[56px] bg-[#2263EB]/10 rounded-[33.6px]`
- WalletIcon: `text-[#2263EB] w-[22px] h-[22px]`
- 文字 wrapper: `flex flex-col gap-1`
- title: `text-[14px] font-bold leading-normal text-black`
- description: `text-[14px] font-normal leading-[1.5] text-[#747474] whitespace-pre-line w-[270px]`

來源：
- `aicard_app/src/features/notify/components/NotifyContentHeader.tsx`
- `aicard_app/src/features/notify/components/EmptyState.tsx`
- `aicard_app/src/features/notify/pages/NotifyPage.tsx:158-261`

---

## 7. NotifyResultAlert (Toast)

### 觸發場景與文案表

| 操作 | API | 接收的 result | 顯示文案 |
|---|---|---|---|
| 邀請 tab：點「同意」 | `acceptRequest(id)` | `DELETED` | `你已刪除這張名片` |
| 邀請 tab：點「同意」 | `acceptRequest(id)` | 其他 | (不顯示 toast，僅 refetch) |
| 邀請 tab：點「忽略」 | `ignoreRequest(id)` | `DELETED` | `你已刪除這張名片` |
| 邀請 tab：點「忽略」 | `ignoreRequest(id)` | `ALREADYCOLLECT` | `已收入過該名片` |
| 邀請 tab：點「忽略」 | `ignoreRequest(id)` | 其他 | (不顯示 toast，僅 refetch) |
| 推薦 tab：點「收入」 | `acceptRequest(id)` | `ALREADYCOLLECT` | `已收入過該名片` |
| 推薦 tab：點「收入」 | `acceptRequest(id)` | `REQUEST` | `已送出申請` |
| 推薦 tab：點「收入」 | `acceptRequest(id)` | 其他 (含 `OK` / 預設) | `已收入名片` |
| 分享 tab：點「分享」 | `acceptRequest(id)` | `ALREADYCOLLECT` | `已收入過該名片` |
| 分享 tab：點「分享」 | `acceptRequest(id)` | `DELETED` | `你已刪除這張名片` |
| 分享 tab：點「分享」 | `acceptRequest(id)` | 其他 | (不顯示 toast — `getShareResultMessage` 回空字串，被 `if (message)` 過濾) |
| 分享 tab：點「忽略」 | `ignoreRequest(id)` | `DELETED` | `你已刪除這張名片` |
| 分享 tab：點「忽略」 | `ignoreRequest(id)` | 其他 | (不顯示 toast，僅 refetch) |

### Toast 容器 (固定在頂部)

- className：`fixed top-0 left-0 right-0 z-[99999] w-full bg-[rgba(222,233,254,0.9)] backdrop-blur-[10px]`
- 進入動畫：`animate-favorite-toast-fade-in`
- 退出動畫：`animate-favorite-toast-fade-out`，FADE_OUT_DURATION = `150ms`
- `data-testid="notify-result-alert"` ✅ (本 feature 唯一一個 testid)
- ARIA: `role="alert"`, `aria-live="polite"`, `aria-atomic="true"`

### 內容區
- 外層: `flex flex-col justify-center px-6 py-4`
- 內層: `flex flex-row items-center gap-2`
- 圖示框: `flex justify-center items-center w-6 h-6`
  - 當 `result === 'REQUEST'` 或 `result === 'SENT'`：渲染 `<RequestSentIcon class="w-6 h-6 block shrink-0">` (藍色 `#2263EB` 紙飛機)
  - 其他 result：渲染 `<img src={CardFolderIcon}>` (`@/assets/icons/card-folder.svg`)
- 訊息文字: `flex-1 font-medium text-sm leading-[1.7142857em] text-left text-black`

### Duration
- `NotifyResultAlert` 預設 `DEFAULT_DURATION = 1000ms`
- **NotifyPage 呼叫時明確傳入 `duration={2000}`，所以實際顯示 2 秒**
- 鍵盤 `Escape` 或定時器到時都會觸發 `triggerClose` → 設 `isClosing=true` → 等 150ms 動畫 → `onClose()`

來源：`aicard_app/src/features/notify/components/NotifyResultAlert.tsx`、`aicard_app/src/features/notify/pages/NotifyPage.tsx:288-296`

---

## 8. State Machine (action → backend result → UI)

`AcceptRequestResult` (定義於 `aicard_app/src/services/graphql/mutations/acceptRequest.ts`):

```
'REQUEST' | 'SENT' | 'COLLECTED' | 'COLLECTEDANDSEND' | 'NOTCOLLECTED'
| 'ALREADYCOLLECT' | 'ALREADY_ACCEPTED' | 'ALREADY_IGNORED' | 'DELETED'
```

> NotifyPage 程式碼裡也有出現 `'OK'` 的 fallback 比對，但此值並未列入 `AcceptRequestResult` 型別定義（潛在型別漂移）。

| 動作來源 | API | 處理 result 分支 | 對應 UI 行為 |
|---|---|---|---|
| 邀請 tab → 同意 (`handleAccept`) | `acceptRequest(id)` | `DELETED` → toast `你已刪除這張名片`；其他 → 不顯示 toast | 一律呼叫 `refetch()` |
| 邀請 tab → 忽略 (`handleIgnore`) | `ignoreRequest(id)` | `DELETED` → toast `你已刪除這張名片`；`ALREADYCOLLECT` → toast `已收入過該名片`；其他 → 無 toast | 一律呼叫 `refetch()` |
| 推薦 tab → 收入 (`handlePendingProcess`) | `acceptRequest(id)` | `ALREADYCOLLECT` → toast `已收入過該名片`；`REQUEST` → toast `已送出申請`；其他 (含 unknown) → toast `已收入名片` | 一律呼叫 `refetch()` |
| 推薦 tab → 忽略 (共用 `handleIgnore`) | `ignoreRequest(id)` | 同邀請的忽略邏輯 | 一律呼叫 `refetch()` |
| 分享 tab → 分享 (inline `onShare`) | `acceptRequest(String(id))` | `getShareResultMessage`：`ALREADYCOLLECT` → `已收入過該名片`；`DELETED` → `你已刪除這張名片`；其他 → 空字串 (不顯示 toast) | 一律呼叫 `refetch()` |
| 分享 tab → 忽略 (inline `onIgnore`) | `ignoreRequest(String(id))` | `DELETED` → toast `你已刪除這張名片`；其他 → 不顯示 toast | 一律呼叫 `refetch()` |

> 所有 catch 分支都呼叫 `logService.error(...)` 並 **不顯示 UI 錯誤提示**（無 error toast）。
> Console 也保留多個 `console.log` 偵錯字串（例如 `[handleAccept] 呼叫 acceptRequest, id:`），可作為 E2E debugging 線索。

---

## 9. Icons in production

### `aicard_app/src/features/notify/assets/icon/*.tsx`

| 檔名 | export 名稱 | 用途 (從哪 import) | 視覺描述 |
|---|---|---|---|
| `BackArrowIcon.tsx` | `BackArrowIcon` | 目前 grep 不到任何 import (孤兒檔) | 24×24 灰色 (`stroke="#747474"`) 左指箭頭 |
| `BellIcon.tsx` | `BellIcon` | grep 不到 notify 內部使用 (僅匯出，可能由其他 feature 使用) | 鈴鐺，支援 `isActive` 與 `hasUnread` props (有未讀時右上 `#2263EB` 藍點) |
| `ChevronDownIcon.tsx` | `ChevronDownIcon` | `FriendRequestItem.tsx`：訊息氣泡展開/收合箭頭 | 簡單向下 chevron (`stroke="currentColor"`) |
| `InsertCard.tsx` | `InsertCardIcon` | `ShareItem.tsx`：分享 item 左側圓圈內 icon | 信封 / 插入卡片造型 (口袋形)，藍色 `#2263EB` 描邊 |
| `RequestSentIcon.tsx` | `RequestSentIcon` | `NotifyResultAlert.tsx`：當 `result === 'REQUEST' \| 'SENT'` 時的 toast 圖示 | 藍色 (`fill="#2263EB"`) 紙飛機 |
| `ShareButtonIcon.tsx` | `ShareButtonIcon` | `ShareItem.tsx` `import` 但**未實際渲染**（潛在死碼） | 24×24 白色描邊轉發箭頭 |
| `WalletIcon.tsx` | `WalletIcon` | `EmptyState.tsx`：空狀態左側錢包圖示 | 36×36 錢包 (含右上小卡片)，使用 `currentColor`，被外層套 `text-[#2263EB]` |

### 用到的外部 icon assets

從 `aicard_app/src/features/notify/components/NotifyResultAlert.tsx` import：
- `@/assets/icons/card-folder.svg` — 用於 toast 預設 (非 REQUEST/SENT) 的左側圖示

> 全 notify feature 範圍內僅一個 `@/assets/icons/*` import (上述 card-folder.svg)，沒有其他對 `src/assets/icons/*` 的依賴。

---

## 10. data-testid 現況

Grep `data-testid` 結果：
- **僅 1 處**：`aicard_app/src/features/notify/components/NotifyResultAlert.tsx:63` → `data-testid="notify-result-alert"`

→ **整個 notify feature 的列表項、按鈕、Tab、EmptyState、Header 都沒有 testid**。

### 建議補上 testid 的元素清單 (按優先序)

| 元素 | 建議 testid |
|---|---|
| 三個 Tab 按鈕 | `notify-tab-apply` / `notify-tab-pending` / `notify-tab-share` |
| Tab badge (未讀數) | `notify-tab-badge-{apply\|pending\|share}` |
| Tab 內容區（main） | `notify-content-{apply\|pending\|share}` |
| EmptyState 容器 | `notify-empty-state` (再加 `data-tab` 區分) |
| ContentHeader 描述 | `notify-content-header` |
| 邀請列表 item | `notify-item-request-{notification.id}` |
| 推薦列表 item | `notify-item-pending-{notification.id}` |
| 分享列表 item | `notify-item-share-{notification.id}` |
| 各 item 主 CTA / 次 CTA | `notify-item-action-primary` / `notify-item-action-secondary` (建議加 data-action 區分 approve/process/ignore/share) |
| 訊息氣泡與展開箭頭 | `notify-item-message-bubble` / `notify-item-message-toggle` |

---

## 11. ⚠️ PRD vs Production 衝突表

| # | 主題 | PRD (`06_通知中心.md`) 寫法 | Production 實際 | 影響 / 行動 |
|---|---|---|---|---|
| 1 | 邀請 tab 主按鈕文字 | (隱含「同意」) | `同意` | **一致** |
| 2 | 推薦 tab 主按鈕文字 | `收入名片夾` | `收入` (僅 2 字) | E2E 測試以 `收入` 為準。PRD 偏差需在測試 note 註明，可能要回頭跟 PM 對齊。 |
| 3 | 邀請通知標題格式 | 一行：`「對方姓名 想收入你的名片 · 公司」` | **兩行**：第一行 `同意 {userName}`、第二行 `收入你的名片 · {myCompany}` | E2E 測試以 production 兩行為準。**疑似 production bug：第一行的「同意」是動作詞，混入標題列易誤導使用者**。建議 PR 提出。 |
| 4 | 推薦通知標題格式 | `「對方姓名 傳送了名片給你」` | `推薦你收入 {userName} 的名片` (動詞與主詞順序完全反轉) | 文案語意不一致 — production 是「**主動推薦語氣**」，PRD 是「**被動傳送陳述**」。E2E 以 production 為準，標記為 PM 需確認。 |
| 5 | 推薦標題顯示公司 | PRD 未明列推薦標題含公司 | Production 推薦標題完全 **不顯示** `myCompany`（只 request 變體用） | 預期行為，但與 ShareItem 與 邀請變體 都顯示公司 不對稱，建議 PM 確認。 |
| 6 | 分享標題格式 | `「分享我的名片 · 公司名稱 給 對方姓名 對方職稱」` | 兩行：第一行 `分享我的名片 · {myCompany}`、第二行 `給 {recommenderName} {recommenderTitle}` | 文字內容一致，但呈現為兩行；E2E 斷言時要分行查找。 |
| 7 | 邀請點同意後 toast | PRD 描述發送 Flex Message 推播；無 in-page toast 規格 | Production：僅當 result=`DELETED` 顯示 `你已刪除這張名片`，其他無 toast | E2E 以 production 為準。預設成功路徑無 toast 是 expected。 |
| 8 | 推薦點收入後 toast | PRD 未指定 in-page toast | Production：`已收入名片` / `已收入過該名片` / `已送出申請` 三種 | E2E 需斷言這三種文案；注意 PRD 寫「收入名片夾」與 toast「已收入名片」也不一致。 |
| 9 | 分享點分享的 toast | README 寫 `SENT → 不顯示 toast，重新整理列表`；PRD 無此說明 | Production `getShareResultMessage` 對 `SENT` 回空字串 (不顯示)，符合 README，但 PRD 沒寫這條 | E2E 應驗證「SENT 路徑下無 toast，但列表 refetch」。 |
| 10 | 推薦/邀請 訊息氣泡 | PRD 完全未提「訊息氣泡」「greeting」展開行為 | Production 將 `notification.greeting` 顯示在白底 rounded-2xl 氣泡，預設 line-clamp-1，可點擊展開 (ChevronDown 旋轉) | E2E 應有展開/收合互動測試；PRD 缺漏，建議補。 |
| 11 | EmptyState 文案 | PRD 完全未提空狀態 | Production 三組 title/description 各不同 | E2E 以 production 為準；PRD 缺漏。 |
| 12 | NotifyContentHeader 文案 | PRD 完全未提 tab 頂部說明條 | Production 在 tab 有資料時顯示三組文字 | E2E 以 production 為準；PRD 缺漏。 |
| 13 | 分享按鈕主色 | PRD 未指定 | Production 分享按鈕 `#11A1E9`，邀請/推薦同意按鈕 `#0EA5E9` (兩處藍色不一致) | 設計疑似不一致，建議 UI 統一。 |
| 14 | 分享次按鈕 disabled 灰 | PRD 未指定 | Production 分享忽略按鈕 `#D2D2D2`，邀請/推薦忽略按鈕 `#BCBCBC` (兩處灰色不一致) | 同上，建議統一。 |
| 15 | ShareItem 跳轉路徑 | PRD 未指定點擊行為 | 跳 `/cardholder/card?id={cardId}`；FriendRequestItem 跳 `/card/detail/{cardId}` | E2E 需依 tab 不同路徑斷言。 |

---

## 12. 可能的 production bug 標記 (建議提 PR)

1. **邀請通知標題第一行「同意」是動作詞混入標題列**（FriendRequestItem L65）—— 視覺上會誤導為 prefix 標籤，建議拿掉或改為標題敘述句。
2. **推薦通知標題與 PRD 完全相反**：PRD 寫 `對方姓名 傳送了名片給你`，production 卻寫 `推薦你收入 {對方} 的名片`。需 PM 確認哪個是正確規格。
3. **`ShareItem` 中 import 了 `ShareButtonIcon` 但實際未使用** (L3) — 死碼，建議清除，避免日後 confusion。
4. **`ShareItem` 與 `FriendRequestItem` 主/次 CTA 顏色不一致** (`#11A1E9` vs `#0EA5E9`、`#D2D2D2` vs `#BCBCBC`) — design system 偏差。
5. **NotifyPage `handlePendingProcess` 中對 `result` 比對 `'OK'` 等隱含值**，但 `AcceptRequestResult` 型別並未包含 `'OK'`，是 dead/loose check，且 default case 一律回 `已收入名片`，可能掩蓋真實錯誤。
6. **`useNotifications` 的 `error` state 雖被設定但 NotifyPage 完全沒消費**（無錯誤 UI），列表載入失敗使用者完全無感。
7. **NotifyContentHeader 有資料時固定 `position:fixed` 並透過 `useRef` 動態量測高度設成 `<main>` paddingTop**，當視窗 resize 時不會重算（沒有 ResizeObserver），可能在 mobile 鍵盤彈出/旋轉時造成版面抖動。
8. **Toast `getShareResultMessage` default 為空字串 → 用 `if (message)` 過濾**，這意味著任何未列名的新 result 都會被靜默吞掉（無 fallback 提示）。

---

## 13. E2E selector 建議

> 由於 notify feature **僅一個 `data-testid`**，以下表格給出 fallback selector 策略。
> Playwright 範例語法 (Cypress 等價自行轉換)。

| 元素 | 主要 selector 建議 | 備援 selector |
|---|---|---|
| Tab `邀請` | `page.getByRole('button', { name: /^邀請/ })` | `page.locator('button:has-text("邀請")').first()` 或 `page.locator('.bg-[#2263EB], .bg-[#F2F2F2]').nth(0)` |
| Tab `推薦` | `page.getByRole('button', { name: /^推薦/ })` | `nth(1)` |
| Tab `分享` | `page.getByRole('button', { name: /^分享/ })` | `nth(2)` |
| Tab badge 數字 | tab button 內最後一個 `<span>`：`page.locator('button:has-text("邀請") span').last()` | `page.locator('span.size-\\[20px\\]').nth(0)` |
| 同意按鈕 | `page.getByRole('button', { name: '同意' })` | `page.locator('button.bg-\\[\\#0EA5E9\\]:has-text("同意")')` |
| 收入按鈕 (推薦) | `page.getByRole('button', { name: '收入' }).first()` | `page.locator('button.bg-\\[\\#0EA5E9\\]:has-text("收入")')` |
| 忽略按鈕 (邀請/推薦) | `page.getByRole('button', { name: '忽略' })` | `page.locator('button.bg-\\[\\#BCBCBC\\]')` |
| 忽略按鈕 (分享) | `page.locator('button.bg-\\[\\#D2D2D2\\]:has-text("忽略")')` | 用 parent ShareItem 範圍縮小：`page.locator(':has-text("分享我的名片") >> button:has-text("忽略")')` |
| 分享按鈕 | `page.getByRole('button', { name: '分享' })` | `page.locator('button.bg-\\[\\#11A1E9\\]')` |
| EmptyState 標題 | `page.getByText('尚無邀請')` / `尚無推薦` / `尚無分享` | `page.locator('span.font-bold:has-text("尚無")')` |
| EmptyState 描述 | `page.getByText(/可在此審核所有想收入你名片的申請/)` | `page.locator('span.whitespace-pre-line')` |
| ContentHeader 描述 | `page.getByText('未開啟「自動同意申請」時，需手動審核所有名片申請')` | `page.locator('p.text-\\[\\#878D96\\]')` |
| Toast 容器 | `page.getByTestId('notify-result-alert')` ✅ (唯一 testid) | `page.locator('div[role="alert"][aria-live="polite"]')` |
| Toast 訊息文字 | `page.getByTestId('notify-result-alert').locator('div.flex-1')` | `page.locator('[data-testid="notify-result-alert"] >> text=/.+/')` |
| 邀請 item 容器 | `page.locator('div.bg-\\[\\#EFF6FF\\]:has-text("同意")')` | 結構查詢 — 內含 `text=收入你的名片` 的 div |
| 推薦 item 容器 | `page.locator('div.bg-\\[\\#EFF6FF\\]:has-text("推薦你收入")')` | 包含 `text=的名片` 的列表項 |
| 分享 item 容器 | `page.locator('div.bg-\\[\\#EFF6FF\\]:has-text("分享我的名片")')` | h-[161px] 的容器 |
| 訊息氣泡 | `<item>.locator('p.line-clamp-1, p.leading-relaxed')` | `.locator('div.rounded-2xl.bg-white p')` |
| 訊息氣泡 toggle 箭頭 | `<item>.locator('div.rounded-2xl >> svg').last()` | rotate-180 偵測展開狀態：`.locator('svg.rotate-180')` |
| 大頭貼 fallback 字 | `<item>.locator('div.bg-gray-300')` | `.locator(':has-text("' + nameInitial + '")')` |
| 時間文字 (item) | `<item>.locator('div.text-\\[13px\\].text-gray-400')` | `.locator('text=/^\\d/')` |

> **強烈建議**：在 production code 補上前述 testid（成本極低、收益巨大）。在補完前，E2E 應以「`getByRole` + 文案」為主，className 為輔，並把所有 className/文字常數抽到 `e2e/fixtures/notify.constants.ts` 集中管理，未來文案變動只改一處。

---

## 附錄 A：路由與導航行為摘要

- 進入 `/notify` 或 `/notify?tab=apply` → default tab `apply`
- 進入 `/notify?tab=pending` → 推薦 tab
- 進入 `/notify?tab=share` → 分享 tab
- 任何非 `apply|pending|share` 的 `?tab=` 值會 fallback 為 `apply`
- 切換 tab 會 `navigate` 更新 url (push 一筆新 history)
- 點 FriendRequestItem 容器 → `/card/detail/{cardId}`
- 點 ShareItem 容器 → `/cardholder/card?id={cardId}`
- 點按鈕 / 訊息氣泡 / 按鈕區外層皆有 `e.stopPropagation()` 避免冒泡到容器跳轉

## 附錄 B：與 i18n 政策的關係

依 `aicard_app/CLAUDE.md`，notify 模組已於 2026-04-23 完成 i18n 下架，所有文案應集中於 `src/texts/zh-TW.json`（或等效單一來源）。但本次掃描：
- `aicard_app/src/texts/*.json` 不存在
- `aicard_app/src/locales/zh-TW.json` 存在但 `notify` 相關 key 僅有 `"notifications": "通知中心"` (位於 settings 區塊，與本 feature 無直接綁定)
- notify 元件中所有按鈕、標題、空狀態、toast 文案皆為 **硬編碼 string literal**（未集中管理）

→ 建議 i18n 遷移後續 follow-up：將 NOTIFY_TABS 的 `label`、按鈕字串、EmptyState/Header/Toast 文案改為從文案字典讀取。E2E 測試常數可共用同一個來源以維持一致性。

## 附錄 C：相關檔案清單 (絕對路徑)

- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\pages\NotifyPage.tsx`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\components\FriendRequestItem.tsx`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\components\ShareItem.tsx`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\components\SegmentedControl.tsx`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\components\NotifyContentHeader.tsx`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\components\NotifyResultAlert.tsx`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\components\EmptyState.tsx`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\components\NotifyListFooter.tsx`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\hooks\useNotifications.ts`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\constants\index.ts`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\types\index.ts`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\README.md`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\features\notify\assets\icon\*.tsx` (BackArrow / Bell / ChevronDown / InsertCard / RequestSent / ShareButton / Wallet)
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\services\graphql\mutations\acceptRequest.ts`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard_app\src\routes\paths.ts`
- `c:\Users\Han.Li\claude_workspace\aicard_e2e\aicard-lineoa-doc\06_通知中心.md` (PRD)
