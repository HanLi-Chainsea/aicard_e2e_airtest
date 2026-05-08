# AiCard 通知中心 E2E (Airtest)

> AiCard LINE OA 通知中心的端到端測試工程：使用者視角測試案例（xlsx）+ Airtest pytest harness + 視覺比對 baseline 圖庫 + production 對齊文件。
>
> 對應 PRD：`aile_cloud/aicard/aicard-lineoa-doc` 之 `06_通知中心.md`
> 對應 source code：`aile_cloud/aicard/aicard_app` 之 `src/features/notify`

## 為何獨立成 repo

不污染上述兩個既有 repo（一個是 PM 文件、一個是 production source）。本 repo 專責「測試工程資產」：

- 43 條 E2E 測試案例（已對齊 production code 真實行為）
- pytest + Airtest harness（裝備中立）
- 視覺 baseline 圖庫（spec baseline，非 regression baseline）
- PRD vs Production 衝突清單（10 條，附 case-level 標記）
- 重生成／自檢／修復／合併工具腳本

## 目錄

```
aicard_e2e_airtest/
├── README.md                          # 本檔
├── .gitignore
│
├── testcases/                         # 測試案例
│   ├── 06_通知中心_測試案例.xlsx       # ★ 給 QA 的主交付物（43 cases × 13 cols）
│   ├── testcases_invite.csv           # 邀請 14 cases
│   ├── testcases_recomm.csv           # 推薦 16 cases
│   └── testcases_share.csv            # 分享 13 cases
│
├── docs/                              # 對齊文件
│   ├── 通知中心_production_inventory.md   # ★ Production code truth + 10 條 PRD 衝突
│   ├── 通知中心_ui_inventory.md           # Figma swimlane UI tree（95 leaf 元素）
│   ├── 通知中心_figma_dossier.md          # Figma 節點清單 + 主流程
│   └── 06_通知中心_狀態矩陣.md            # 邏輯狀態表
│
├── assets/
│   ├── airtest/                       # ★ 26 張 Airtest 視覺 baseline (button/tab/toast/empty/icon)
│   │   ├── README.md                  # spec vs regression baseline 使用時機
│   │   └── *.png
│   ├── production/notify-icons/       # 8 個真 production icon（TSX + 純 SVG + preview.html）
│   └── figma/notification/            # 14 張 Figma 全頁設計稿 PNG
│
├── airtest_e2e/                       # ★ pytest + Airtest harness
│   ├── README.md                      # harness 使用文件
│   ├── conftest.py                    # 裝備中立 device 解析
│   ├── pytest.ini
│   ├── requirements.txt
│   ├── utils/
│   │   ├── matchers.py               # tpl("name") -> Template
│   │   └── flows.py                  # go_to_notify_tab / assert_toast / ...
│   └── tests/
│       ├── conftest.py
│       └── test_notif_invite_001.py  # PoC
│
└── scripts/                           # 工具腳本
    ├── merge_to_xlsx.py              # 合併 3 份 CSV → xlsx
    ├── selfcheck.py                  # 結構與禁用 token 自檢
    ├── repair_csv.py                 # 修復 agent 寫出 CSV 的常見錯
    ├── generate_baselines.py         # 從 HTML 重生成 baseline PNG
    ├── retry_baselines.py            # 補生成失敗的 baseline
    ├── filter_safe_cases.py          # 列出可立即寫腳本的 case 優先序
    ├── count_conflicts.py            # 統計 PRD 衝突分佈
    └── extract_svg.py                # 從 TSX 抽出純 SVG
```

## 快速上手

### A. 給 QA：拿 xlsx 評審
直接打開 [testcases/06_通知中心_測試案例.xlsx](testcases/06_通知中心_測試案例.xlsx)。
重要：先看 [docs/通知中心_production_inventory.md](docs/通知中心_production_inventory.md) §11「PRD vs Production 衝突表」確認立場。

### B. 給 SDET：跑 PoC
```powershell
cd airtest_e2e
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# 設備（裝備中立，三層 fallback）
$env:AIRTEST_DEVICE = "Android:///emulator-5554"  # 或不設 → 自動抓第一台
$env:AIRTEST_THRESHOLD = "0.7"                    # spec baseline 與 emulator 差時放寬到 0.65

pytest tests/test_notif_invite_001.py -v
```
詳見 [airtest_e2e/README.md](airtest_e2e/README.md)。

### C. 重生成 xlsx 或 baseline（CSV/腳本變動後）
```powershell
python scripts/selfcheck.py        # 自檢結構
python scripts/merge_to_xlsx.py    # CSV → xlsx
python scripts/generate_baselines.py  # 重新渲染 baseline PNG
```

## 設計原則

1. **使用者視角**：Test Steps / Expected Result 不含 hex / className / data-testid / API 名 / route 字串。視覺項用視覺描述（藍色／灰色／圓角／淡藍底）。實作細節與 selector 提示集中於 Note(註記) 欄。
2. **Production-truth 為準**：43 case 全以 production 真實行為斷言（按鈕文字「收入」而非 PRD「收入名片夾」、推薦標題實際格式等）。PRD 偏差用 ⚠️ 標記在 Note(註記)，建議 PM/Lead 仲裁。
3. **裝備中立 harness**：device serial 不寫死，env 覆蓋；Template 閾值 env 覆蓋；可在 emulator / 實機 / 任何 ADB 連線環境執行。
4. **Spec baseline，非 regression baseline**：baseline PNG 由 production className 在 HTML 渲染後截圖。test 失敗代表 app 偏離設計，不會把已知 bug 凍結成預期值。詳見 [assets/airtest/README.md](assets/airtest/README.md)。

## 衝突狀態（待 PM/Lead 仲裁）

10 條 PRD vs Production 衝突，case 中以 ⚠️ 標記：

| 衝突 | 影響 | 案件數 | 處理 |
|---|---|---|---|
| 推薦主按鈕「收入名片夾」→「收入」 | 推薦 tab 全部 case | 14 | PM 拍板：以 production 為準，更新 PRD |
| 推薦標題語意反轉 | 推薦 tab 全部 case | 14 | 同上 |
| 邀請標題「同意」前綴疑似 bug | invite-005 | 1 | 疑 production bug，建議修 code |
| 訊息氣泡展開 PRD 未提 | invite/recomm | 2 | 補 PRD |
| 點擊容器跳轉 PRD 未提 | 三 tab | 3 | 補 PRD |
| EmptyState PRD 未提 | 三 tab | 3 | 補 PRD |
| Toast 文案 PRD 未提 | invite/share | 2 | 補 PRD |
| ShareItem 顏色不一致 | share | 標 🐛 | design system 修齊 |
| 分享項時間色不一致 | share-001 | 1 | 同上 |
| 自動傳送 ON 行為 PRD 未定義 | share-012 | 1 | 後端確認 |

3 條 P3 case 真正阻擋（需 PM/後端確認預期）：INVITE-009、SHARE-007、SHARE-012。

## Tier 1 (15 條 P1 主流程) — 第一批寫腳本目標

執行 `python scripts/filter_safe_cases.py` 看完整優先序；對應 xlsx 的 P1 Positive case 即 Tier 1。

## 相依

- Python 3.10+
- Airtest >= 1.3.0 + pocoui >= 1.0.94
- pytest >= 7.4
- Microsoft Edge（用於 generate_baselines.py 的 headless 渲染）
- Android SDK platform-tools (adb)（測試執行時）

## License

待補
