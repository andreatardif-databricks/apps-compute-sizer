from datetime import datetime
from typing import Callable

from idle_logic import Action, Decision, decide


def run_idle_loop(*, get_state: Callable[[], str], get_last_activity: Callable[[], datetime | None],
                  stop_app: Callable[[], None], now: Callable[[], datetime],
                  sleep: Callable[[float], None], idle_minutes: int, poll_seconds: int,
                  log: Callable[..., None] = print) -> Decision:
    run_started = now()
    while True:
        decision = decide(app_state=get_state(), last_activity=get_last_activity(),
                          run_started=run_started, now=now(), idle_minutes=idle_minutes)
        log(f"[idle-stop] {decision.action.value}: {decision.reason}")
        if decision.action is Action.STOP:
            stop_app()
            return decision
        if decision.action is Action.EXIT:
            return decision
        sleep(poll_seconds)
