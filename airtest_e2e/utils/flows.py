"""Reusable user flows shared across test cases.
Keep one-liner helpers here so each test focuses on its own assertions.
"""
from __future__ import annotations

import time
from airtest.core.api import touch, wait, exists, sleep, swipe, snapshot
from .matchers import tpl


def open_aicard_in_line(line_app: str) -> None:
    """Pre-condition assumed: LINE is logged in and AiCard OA already added.
    Caller's responsibility to navigate from LINE chat list to the AiCard chat
    and tap the rich menu / link to open AiCard LIFF.
    Subclass / customize per real test data setup.
    """
    # Placeholder — real impl depends on LINE chat layout & rich menu trigger.
    # Tests should either implement this with concrete templates or use
    # a manual setup before kicking off pytest.
    raise NotImplementedError(
        "Implement open_aicard_in_line() with templates capturing your LINE "
        "chat list + rich menu, OR use manual setup before running tests."
    )


def go_to_notify_tab(tab: str) -> None:
    """Switch to one of the 3 notify tabs.

    tab ∈ {"invite", "recomm", "share"}
    """
    if tab not in {"invite", "recomm", "share"}:
        raise ValueError(f"unknown tab: {tab}")
    # Tab might be currently active (no need to click) or inactive (click to switch).
    inactive_tpl = tpl(f"tab_{tab}_inactive")
    active_tpl = tpl(f"tab_{tab}_active")
    if exists(active_tpl):
        return  # already on this tab
    touch(inactive_tpl)
    wait(active_tpl, timeout=5)


def assert_toast(name: str, timeout: int = 3, persist_ms: int = 2000) -> None:
    """Assert a toast template appears, optionally verify it disappears."""
    template = tpl(name)
    wait(template, timeout=timeout)
    # Optional: verify it auto-dismisses
    if persist_ms:
        sleep(persist_ms / 1000.0)
        # After persist, toast should be gone (some tolerance — 1 retry)
        if exists(template):
            sleep(0.5)
            assert not exists(template), f"toast {name} did not auto-dismiss"


def tap_button_in_first_item(button_name: str) -> None:
    """Tap a CTA button in the FIRST list item.
    Assumes the list shows at least one item and the matching template uniquely
    identifies the button across the visible viewport.
    """
    btn = tpl(button_name)
    wait(btn, timeout=5)
    touch(btn)
