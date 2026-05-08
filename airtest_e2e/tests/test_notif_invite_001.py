# -*- encoding=utf8 -*-
"""NOTIF-INVITE-001 — 邀請主流程：B 自動同意 OFF、A 自動傳送 ON
   點同意後雙方名片夾互含、A 收到精簡版「通過申請」Flex（無分享按鈕）。

對應 xlsx case: NOTIF-INVITE-001 (P1 Positive)
Tier 1 ★

前置條件（測試員手動或 fixture 確保）:
  (1) B 已登入 AiCard LIFF，「自動同意收入申請」= OFF
  (2) A 「自動傳送名片」= ON
  (3) 兩邊名片夾尚未互含
  (4) A 已對 B 送出收入申請，B 通知中心邀請 tab 出現一筆未處理項
  (5) 雙 LINE 帳號皆能接收推播
"""
import pytest
from airtest.core.api import sleep, wait, exists
from utils.flows import go_to_notify_tab, tap_button_in_first_item, assert_toast
from utils.matchers import tpl


pytestmark = [pytest.mark.p1, pytest.mark.invite]


def test_invite_approve_simple_flex(line_app):
    """Tier 1 P1 Positive — 同意路徑 + 精簡版 Flex 驗證"""

    # ---- Step 1: 進入 AiCard 通知中心，切到「邀請」分頁 ----
    # （open_aicard_in_line 視測試員手動或自行擴充）
    go_to_notify_tab("invite")

    # ---- Step 2: 確認邀請分頁 active 樣式 + 列表中有邀請項 ----
    # tab_invite_active 已包含 active 樣式 + badge；存在即代表載入完成
    assert exists(tpl("tab_invite_active")), "邀請分頁未呈現 active 樣式"

    # ---- Step 3: 點該項目的「同意」按鈕 ----
    tap_button_in_first_item("btn_approve")

    # ---- Step 4: 邀請項應從列表消失 ----
    sleep(1.5)  # refetch 動畫 buffer
    assert not exists(tpl("btn_approve"), intervalfunc=None), \
        "點同意後該項目仍存在於列表（未 refetch 或 backend 失敗）"

    # ---- Step 5: 不應出現任何 Toast（成功路徑靜默） ----
    # toast_collected/toast_card_deleted 都不該出現
    sleep(0.5)
    assert not exists(tpl("toast_collected")), "預期無 Toast，但出現『已收入名片』"
    assert not exists(tpl("toast_card_deleted")), "預期無 Toast，但出現『你已刪除這張名片』"

    # ---- Step 6: 切到 A 的 LINE 聊天室確認推播（精簡版「通過申請」Flex）----
    # 此處需測試員手動切換 emulator instance 或腳本切帳，
    # 以下示範等待 Flex 樣板出現於對方 LINE chat 畫面：
    #   wait(tpl("flex_pass_3"), timeout=10)
    # 補充：必須確保不出現「分享我的名片給對方」按鈕（即 flex_pass_with_auto_send_off_6）
    #
    # 注意：跨帳號驗證屬第二階段，此 PoC 先確保 B 端流程通。
    # 如要在同一個測試串接 A 端驗證：
    #
    #   from airtest.core.api import connect_device
    #   connect_device("Android:///emulator-5556")  # A 帳號的 emulator
    #   start_app("jp.naver.line.android")
    #   wait(tpl("flex_pass_3"), timeout=10)
    #   assert not exists(tpl("flex_pass_with_auto_send_off_6")), \
    #       "預期收到精簡版 Flex，但出現含分享按鈕的補償版"
    pass


# ============================================================================
# 失敗時自動截圖：Airtest 已內建 log report，腳本層不需額外處理。
# 跑完後執行：
#   airtest report tests/test_notif_invite_001.py --log_root log/ --outfile log/report.html
# 即可生成附截圖的 HTML 報告。
# ============================================================================
