# Notify Production Icons 索引

> 來源：`aicard_app/src/features/notify/assets/icon/*.tsx` + `aicard_app/src/assets/icons/card-folder.svg`
> 用途：E2E 測試案例 icon 層級視覺斷言／snapshot 比對
>
> ✅ **預覽**：開啟 [preview.html](preview.html) 一頁看完所有 icon / button / tab / toast / EmptyState / color token。
> ✅ **SVG 狀態**：所有 8 個 .svg 已手寫清理（移除 JSX 殘留 `{...props}`/`{className}`、補 width/height、`currentColor` 已替換為 production 實際父層色），均通過 XML parse 驗證。

## 檔案清單（8 個 unique icon）

| Component (export 名) | TSX 檔 | SVG 檔（純 SVG） | 用於哪個組件 | E2E 場景 |
|---|---|---|---|---|
| `BellIcon` | BellIcon.tsx | BellIcon.svg | （unused — dead code）| ⚠️ notify 內無人使用 |
| `WalletIcon` | WalletIcon.tsx | WalletIcon.svg | `EmptyState` | 三 tab 空狀態圖示 |
| `ChevronDownIcon` | ChevronDownIcon.tsx | ChevronDownIcon.svg | `FriendRequestItem` | 訊息氣泡展開／收起箭頭，展開時 `rotate-180` |
| `BackArrowIcon` | BackArrowIcon.tsx | BackArrowIcon.svg | （unused — dead code）| ⚠️ notify 內無人使用 |
| `ShareButtonIcon` | ShareButtonIcon.tsx | ShareButtonIcon.svg | `ShareItem`（imported 但 render 中未使用 — 待確認）| ⚠️ 可能 dead import |
| `InsertCardIcon` | **InsertCard.tsx** | **InsertCard.svg** | `ShareItem` | 分享項左側白底圓形內藍色名片 icon (`text-[#2263EB]`, 24×24) |
| `RequestSentIcon` | RequestSentIcon.tsx | RequestSentIcon.svg | `NotifyResultAlert` | Toast「已送出申請」icon |
| `CardFolderIcon` | （無，原為 svg）| **CardFolderIcon.svg** | `NotifyResultAlert` | Toast「已收入名片」icon |

## 注意事項

1. **檔名與 export 名不同**：`InsertCard.tsx` 內的 export 是 `InsertCardIcon`（`Icon` 後綴），但檔名沒有 `Icon`。SVG 檔同步以檔名為準（`InsertCard.svg`）。
2. **Dead code**：`BellIcon`、`BackArrowIcon` 在整個 `aicard_app/src` 下沒有被 import 使用（只有 export）— 可向開發確認是否刪除或仍預留。
3. **可能的 dead import**：`ShareButtonIcon` 被 `ShareItem.tsx` import，但 render JSX 中找不到 `<ShareButtonIcon>` 標籤；需 lint 確認是否真的未渲染。
4. **TSX 中的 SVG `currentColor`**：多數 icon 用 `stroke="currentColor"` 或 `fill="currentColor"`，顏色由父層 `text-*` className 決定（例：`InsertCardIcon` 以 `text-[#2263EB]` 著色）。E2E 視覺斷言要連同父層 className 一起驗證。

## 與 Figma 的對應

Figma section `06_通知中心` 為 flatten bitmap，**無法**逐 icon 抽 SVG；以本資料夾為 selector / 視覺 baseline 的權威來源。
