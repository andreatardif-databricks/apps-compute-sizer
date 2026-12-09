from datetime import datetime, timedelta, timezone

from idle_logic import Action
from runner import run_idle_loop

T0 = datetime(2026, 12, 9, 18, 0, tzinfo=timezone.utc)


class Clock:
    def __init__(self):
        self.t = T0

    def now(self):
        return self.t

    def sleep(self, seconds):
        self.t += timedelta(seconds=seconds)


def test_runner_stops_after_idle_window():
    clock, stopped = Clock(), []
    last = T0 + timedelta(minutes=2)
    result = run_idle_loop(
        get_state=lambda: "ACTIVE", get_last_activity=lambda: last, stop_app=lambda: stopped.append(clock.t),
        now=clock.now, sleep=clock.sleep, idle_minutes=10, poll_seconds=60, log=lambda *_: None,
    )
    assert result.action is Action.STOP
    assert stopped == [T0 + timedelta(minutes=12)]


def test_runner_keeps_waiting_while_activity_continues():
    clock, stopped = Clock(), []
    states = iter(["ACTIVE"] * 30 + ["STOPPED"])
    result = run_idle_loop(
        get_state=lambda: next(states), get_last_activity=clock.now, stop_app=lambda: stopped.append(1),
        now=clock.now, sleep=clock.sleep, idle_minutes=10, poll_seconds=60, log=lambda *_: None,
    )
    assert stopped == []
    assert result.action is Action.EXIT


def test_runner_exits_when_app_stopped_externally():
    clock, stopped = Clock(), []
    states = iter(["ACTIVE", "ACTIVE", "STOPPED"])
    result = run_idle_loop(
        get_state=lambda: next(states), get_last_activity=lambda: None, stop_app=lambda: stopped.append(1),
        now=clock.now, sleep=clock.sleep, idle_minutes=10, poll_seconds=60, log=lambda *_: None,
    )
    assert result.action is Action.EXIT and stopped == []
