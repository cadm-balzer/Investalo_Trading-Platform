"""The profile adapter only changes confirmed flat USDT-M settings."""
from dataclasses import replace
from decimal import Decimal
import json

import pytest

from investalo_bitget.futures_live_profile import (
    LEVERAGE_PATH, MARGIN_PATH, POSITION_PATH, change_live_profile,
)
from investalo_bitget.signing import Credentials, ORIGIN

from test_futures_live_account import BINDING, Broker, position
from test_futures_live_outbox import SCOPE


@pytest.mark.parametrize(("action", "path", "term", "expected"), [
    ("position", POSITION_PATH, "posMode", "one_way_mode"),
    ("margin", MARGIN_PATH, "marginMode", "isolated"),
    ("leverage", LEVERAGE_PATH, "leverage", "2"),
])
def test_setting_post_follows_durable_attempt_and_native_readback(action, path, term, expected):
    broker = Broker()
    if action == "position":
        broker.config["posMode"] = "hedge_mode"
    elif action == "margin":
        broker.config["marginMode"] = "crossed"
    else:
        broker.config["isolatedLongLever"] = 10
    cohort = broker.capture()
    new = replace(cohort.contract, position_mode="one_way_mode", margin_mode="isolated", long_leverage=Decimal(2))
    events = []

    def submit(request):
        assert events == ["attempt"]
        assert request.full_url == ORIGIN + path and request.get_method() == "POST"
        body = json.loads(request.data)
        assert body[term] == expected and body["productType"] == "USDT-FUTURES"
        assert ("symbol" in body) == (action != "position")
        events.append("post")
        raise TimeoutError()

    assert change_live_profile(action=action, symbol="BTCUSDT", scope=SCOPE, binding=BINDING,
        credentials=Credentials("test", "fixture", "fixture"), capture=lambda _: cohort, read_profile=lambda _: new,
        guard=lambda: None, commit_attempt=lambda *terms: events.append("attempt"), clock=lambda: broker.clock,
        send=submit)
    assert events == ["attempt", "post"]


def test_open_position_prevents_profile_change_before_any_attempt():
    broker = Broker()
    broker.config["posMode"] = "hedge_mode"
    broker.positions = [position("ETHUSDT", "1")]
    cohort = broker.capture()
    with pytest.raises(ValueError, match="positions and orders must be empty"):
        change_live_profile(action="position", symbol="BTCUSDT", scope=SCOPE, binding=BINDING,
            credentials=Credentials("test", "fixture", "fixture"), capture=lambda _: cohort,
            read_profile=lambda _: pytest.fail("unexpected read-back"),
            guard=lambda: None, commit_attempt=lambda *terms: pytest.fail("unexpected attempt"),
            clock=lambda: broker.clock, send=lambda _: pytest.fail("unexpected settings POST"))
