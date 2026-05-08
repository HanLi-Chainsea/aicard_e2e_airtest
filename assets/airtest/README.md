# Airtest Spec-Baseline 圖庫

> 用途：Airtest 視覺比對自動化腳本的**規格 baseline**（spec template）。
> 來源：依 `aicard_app/src/features/notify` 的 Tailwind className 在 HTML 渲染後 msedge 截圖，與 production code 1:1。

---

## 重要：Spec Baseline ≠ Regression Baseline

| 類型 | 來源 | 驗證什麼 | 通過代表 | 失敗代表 |
|---|---|---|---|---|
| **Spec baseline（這個資料夾）** | HTML 規格渲染 | app 是否符合設計 | 實作正確 | 實作有 bug／缺漏／drift |
| Regression baseline | 真實 app 截圖 | app 是否維持原狀 | 沒退化 | 上次提交破壞了畫面 |

> ⚠️ 若使用者已知 production 有 8 個 bug + 15 條 PRD 衝突（見 `通知中心_production_inventory.md`），**用真實 app 截圖會把 bug 凍結成測試標準**，反而讓 bug 永遠抓不到。所以這裡刻意採 spec baseline。

---

## 檔案清單（26 張）

### Buttons (5)
- `btn_approve.png` — 邀請項主 CTA「同意」（藍色圓角）
- `btn_collect.png` — 推薦項主 CTA「收入」（藍色圓角，**注意 production 是「收入」非 PRD 的「收入名片夾」**）
- `btn_ignore_request.png` — 邀請/推薦項次 CTA「忽略」（中灰圓角）
- `btn_share.png` — 分享項主 CTA「分享」（淡藍圓角，🐛 與 btn_approve 色調略不同）
- `btn_ignore_share.png` — 分享項次 CTA「忽略」（淺灰圓角，🐛 與 btn_ignore_request 色調略不同）

### Tabs (6)
- `tab_invite_active.png` / `tab_invite_inactive.png`
- `tab_recomm_active.png` / `tab_recomm_inactive.png`
- `tab_share_active.png` / `tab_share_inactive.png`
- Active = 深藍底白字 + 白徽章；Inactive = 淺灰底深字 + 深灰徽章

### Toasts (4)
- `toast_collected.png` — 「已收入名片」（含 CardFolder icon，2 秒後消失）
- `toast_request_sent.png` — 「已送出申請」（含 RequestSent icon）
- `toast_already_collected.png` — 「已收入過該名片」（無 icon）
- `toast_card_deleted.png` — 「你已刪除這張名片」（無 icon）

### Empty States (3)
- `empty_invite.png` — Wallet icon + 「尚無邀請」+ 雙行描述
- `empty_recomm.png` — Wallet icon + 「尚無推薦」+ 雙行描述
- `empty_share.png` — Wallet icon + 「尚無分享」+ 雙行描述

### Standalone Icons (8)
- `icon_chevron_down.png` — 訊息氣泡展開箭頭
- `icon_wallet.png` — EmptyState 圖示
- `icon_card_folder.png` — Toast「已收入名片」icon
- `icon_request_sent.png` — Toast「已送出申請」icon
- `icon_insert_card.png` — ShareItem 左側圓白底名片 icon
- `icon_share_button.png` — ShareItem ShareButton（含 #11A1E9 圓底）
- `icon_back_arrow.png` — ⚠️ production 中無人 import（dead code 候選）
- `icon_bell.png` — ⚠️ production 中無人 import（dead code 候選）

---

## 使用方式（Airtest 範例）

```python
from airtest.core.api import touch, exists, wait, assert_exists

# 點擊邀請分頁
touch("airtest/tab_invite_inactive.png")  # 從 inactive 狀態切換
wait("airtest/tab_invite_active.png", timeout=2)  # 等待 active 狀態

# 點擊「同意」
touch("airtest/btn_approve.png")

# 驗證 Toast
assert_exists("airtest/toast_collected.png", "預期收入成功 Toast")
```

## 容差設定建議

由於 spec baseline 由 HTML 渲染產出，與真實 app 可能有：
- 字型 hinting 差異（Inter vs 系統字）
- Antialiasing 設定差異
- Subpixel 位置差異

建議 Airtest `THRESHOLD = 0.7~0.8`（預設 0.6 太鬆）；若仍誤判，再考慮替換為從穩定版 app 重抓的 regression baseline。

---

## 何時改用 regression baseline

- production 已知 bug 全部修完且 stable
- 設計凍結，後續只關心「有沒有退化」而不關心「符不符合 spec」
- AI 已經會自行從 app 截圖

到那時把 `assets/airtest/` 整批換成 live-app 截圖即可，腳本不用改（檔名不變）。

---

## 重生成

```powershell
python generate_baselines.py    # 全部重新生成
python retry_baselines.py        # 只補 timeout 失敗的
```
