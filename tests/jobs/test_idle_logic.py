from datetime import datetime, timedelta, timezone

import pytest

from idle_logic import Action, decide, to_utc

T0 = datetime(2026, 12, 9, 18, 0, tzinfo=timezone.utc)


def d(**kw):
    base = dict(app_state="ACTIVE", last_activity=None, run_started=T0, now=T0, idle_minutes=10)
    base.update(kw)
    return decide(**base)


def test_recent_activity_waits():
    r = d(last_activity=T0 + timedelta(minutes=5), now=T0 + timedelta(minutes=9))
    assert r.action is Action.WAIT


def test_idle_past_threshold_stops():
    r = d(last_activity=T0 + timedelta(minutes=1), now=T0 + timedelta(minutes=11))
    assert r.action is Action.STOP
    assert r.idle_for == timedelta(minutes=10)


def test_no_activity_uses_run_start_as_baseline():
    assert d(now=T0 + timedelta(minutes=9, seconds=59)).action is Action.WAIT
    assert d(now=T0 + timedelta(minutes=10)).action is Action.STOP


def test_activity_before_run_start_does_not_cause_instant_stop():
    r = d(last_activity=T0 - timedelta(hours=3), now=T0 + timedelta(minutes=1))
    assert r.action is Action.WAIT


@pytest.mark.parametrize("state", ["STOPPED", "STOPPING", "STARTING", "UPDATING", "ERROR", "DELETING"])
def test_non_active_state_exits(state):
    assert d(app_state=state, now=T0 + timedelta(hours=5)).action is Action.EXIT


def test_future_activity_timestamp_waits():
    r = d(last_activity=T0 + timedelta(minutes=2), now=T0 + timedelta(minutes=1))
    assert r.action is Action.WAIT
    assert r.idle_for == timedelta(0)


def test_to_utc_naive_is_treated_as_utc():
    assert to_utc(datetime(2026, 12, 9, 18, 0)) == T0


def test_to_utc_converts_aware_offsets():
    est = timezone(timedelta(hours=-5))
    assert to_utc(datetime(2026, 12, 9, 13, 0, tzinfo=est)) == T0
    assert to_utc(None) is None
