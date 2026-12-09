from datetime import datetime, timedelta, timezone

from backend.db import CredentialProvider

T0 = datetime(2026, 12, 9, 18, 0, tzinfo=timezone.utc)


class Clock:
    def __init__(self, now):
        self.now = now

    def __call__(self):
        return self.now


def test_credentials_cached_until_near_expiry():
    calls = []

    def fetch():
        calls.append(1)
        return f"tok{len(calls)}", T0 + timedelta(hours=1)

    clock = Clock(T0)
    creds = CredentialProvider(fetch, clock=clock)
    assert creds.password() == "tok1"
    clock.now = T0 + timedelta(minutes=30)
    assert creds.password() == "tok1"
    assert len(calls) == 1


def test_credentials_refresh_before_expiry():
    tokens = iter([("tok1", T0 + timedelta(hours=1)), ("tok2", T0 + timedelta(hours=2))])
    clock = Clock(T0)
    creds = CredentialProvider(lambda: next(tokens), clock=clock, margin=timedelta(minutes=5))
    assert creds.password() == "tok1"
    clock.now = T0 + timedelta(minutes=56)  # inside the 5-minute margin
    assert creds.password() == "tok2"
