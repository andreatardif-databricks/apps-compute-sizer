from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum


class Action(str, Enum):
    STOP = "STOP"
    WAIT = "WAIT"
    EXIT = "EXIT"


@dataclass(frozen=True)
class Decision:
    action: Action
    idle_for: timedelta
    reason: str


def to_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


def decide(*, app_state: str, last_activity: datetime | None, run_started: datetime,
           now: datetime, idle_minutes: int) -> Decision:
    if app_state != "ACTIVE":
        return Decision(Action.EXIT, timedelta(0), f"app compute state is {app_state}; nothing to do")
    # Baseline is never earlier than this run's start, so a fresh start/deploy gets a full window.
    baseline = max(t for t in (last_activity, run_started) if t is not None)
    idle_for = max(now - baseline, timedelta(0))
    if idle_for >= timedelta(minutes=idle_minutes):
        return Decision(Action.STOP, idle_for, f"idle {idle_for} >= {idle_minutes} min (baseline {baseline.isoformat()})")
    return Decision(Action.WAIT, idle_for, f"idle {idle_for} < {idle_minutes} min (baseline {baseline.isoformat()})")
