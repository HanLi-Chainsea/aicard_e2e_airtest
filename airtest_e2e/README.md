# Notify E2E (Airtest, 裝備中立)

> AiCard LINE OA 通知中心 E2E 測試 harness。
> 測試案例對應 `../06_通知中心_測試案例.xlsx`。
> 視覺樣板（baseline PNG）位於 `../assets/airtest/`，由 `utils/matchers.py:tpl()` 解析。

## 為何選 pytest + 純 .py 而非 .air

- pytest 是 SDET 標準，新接手者學一次到處能用；不綁 Airtest IDE。
- 純 `.py` 也能被 Airtest IDE 打開直接重錄／替換樣板。
- 樣板集中於 `../assets/airtest/`，不複製、不重複；換 baseline 全專案同步。
- 共用 fixtures、自定 markers、可接 CI（pytest --junitxml）。

## 目錄

```
airtest_e2e/
  conftest.py            # device 連線 + Template threshold + LINE app fixture
  pytest.ini             # markers (p1/p2/p3, invite/recomm/share, blocked)
  requirements.txt
  README.md              # 本檔
  utils/
    matchers.py          # tpl("btn_approve") -> Template object
    flows.py             # 共用 user flow (go_to_notify_tab, assert_toast, ...)
  tests/
    test_notif_invite_001.py
    test_notif_invite_002.py
    ...
  templates/             # 空殼（baseline 實際在 ../assets/airtest/）
```

## 安裝

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 設備連線（裝備中立）

腳本不寫死 device serial。執行前用環境變數指定：

```powershell
# 用 emulator
$env:AIRTEST_DEVICE = "Android:///emulator-5554"

# 用實機
$env:ANDROID_SERIAL = "RZ8N123ABCD"

# 不設 → Airtest 抓第一台連線的 ADB 設備
```

可選：覆寫 Template 比對閾值（預設 0.7）：

```powershell
$env:AIRTEST_THRESHOLD = "0.65"   # baseline 是 HTML mock，emulator 渲染若有微差可放寬
```

## 跑測試

```powershell
# 全部
pytest

# 單一 tab
pytest -m invite
pytest -m recomm
pytest -m share

# 指定優先級
pytest -m p1
pytest -m "p1 and not blocked"

# 單一檔
pytest tests/test_notif_invite_001.py
```

也可用 Airtest 原生 runner（單檔）：

```powershell
airtest run tests/test_notif_invite_001.py --device "Android:///" --log log/
```

## 前置：手動設好登入與 OA

第一次跑前，請先在 emulator/實機上：
1. 登入 LINE 兩個測試帳號（A、B），各用一個 emulator instance 或交替切帳
2. 加入 AiCard 官方帳號為好友
3. 把 AiCard 鏈接到「我的最愛」聊天，方便每次快速進入 LIFF

`conftest.py` 的 `line_app` fixture 只負責把 LINE app 帶到前景；登入態與好友狀態由你維護。

如果你想完全自動化登入，可以擴充 `utils/flows.py:open_aicard_in_line()`（目前是 NotImplementedError 佔位，留給之後補）。

## 加新 case

1. 複製 `tests/test_notif_invite_001.py` 改名
2. 改 docstring 對應 xlsx 的 Test Case ID
3. 用 `tpl("xxx")` 取樣板，`go_to_notify_tab(...)` / `assert_toast(...)` 共用流程
4. 加上 markers（`@pytest.mark.p1`、`@pytest.mark.invite` 等）

## 樣板更新

baseline PNG 來源見 `../assets/airtest/README.md`。當前是 HTML mock 渲染（spec baseline）。若 emulator 上相符率太低，可：

1. 從 emulator 截真實 app 重抓某張樣板（用 Airtest IDE 點選元素截圖→存到 `assets/airtest/<name>.png` 覆寫）
2. 或調整 `AIRTEST_THRESHOLD` 環境變數放寬

## 已知限制

- 跨使用者鏡像鏈路 case (SHARE-002, SHARE-003) 需要兩個 LINE 帳號，建議用兩台 emulator 並行
- 部分 P3 case 預期未定（見 xlsx 中標 `[BLOCKED]` 者），加 `@pytest.mark.blocked + @pytest.mark.skip` 直到 PM 確認

## 對應 xlsx

| Test Case ID | 腳本檔名 | Tier |
|---|---|---|
| NOTIF-INVITE-001 | tests/test_notif_invite_001.py | P1 ★ |
| NOTIF-INVITE-002 | tests/test_notif_invite_002.py | P1 ★ |
| ... | ... | ... |

Tier 1 (15 P1 主流程) 為第一批寫腳本目標，詳見 `../filter_safe_cases.py` 輸出。
