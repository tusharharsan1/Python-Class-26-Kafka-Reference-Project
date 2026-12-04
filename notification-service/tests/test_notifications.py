"""No Kafka, no Redis and no mail server: each one has a small stand-in here."""
import smtplib
from types import SimpleNamespace

import pytest
from fakeredis import FakeAsyncRedis

from app import main

GOOD = b'{"event_id":"b8df81ae-c336-43dc-97f0-d3fb469443a3","occurred_at":"2026-12-04T06:49:13Z","user_id":7,"email":"priya@example.com"}'
BAD = b"this is not json"


def message(value: bytes):
    return SimpleNamespace(topic="user.registered", partition=2, offset=5, key=b"7", value=value)


class DeadLetters:
    """Stands in for the Kafka producer, and keeps what was sent."""

    def __init__(self):
        self.sent = []

    async def send_and_wait(self, topic, **record):
        self.sent.append((topic, record))


class MailServer:
    def __init__(self):
        self.tries, self.emails, self.down_for = 0, [], 0

    def send(self, to, subject, text):
        self.tries += 1
        if self.tries <= self.down_for:
            raise smtplib.SMTPServerDisconnected("the mail server is down")
        self.emails.append(to)


@pytest.fixture
def redis(monkeypatch):
    redis = FakeAsyncRedis()
    monkeypatch.setattr(main, "redis", redis)
    return redis


@pytest.fixture
def mail(monkeypatch):
    server = MailServer()
    monkeypatch.setattr(main, "send_mail", server.send)
    return server


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    async def sleep(seconds):
        pass
    monkeypatch.setattr(main.asyncio, "sleep", sleep)


async def test_a_new_user_gets_one_email(redis, mail):
    dead = DeadLetters()
    await main.handle_or_move(message(GOOD), dead)
    assert mail.emails == ["priya@example.com"] and dead.sent == []


async def test_the_same_event_twice_is_one_email(redis, mail):
    for _ in range(2):
        await main.handle_or_move(message(GOOD), DeadLetters())
    assert mail.emails == ["priya@example.com"]


async def test_we_remember_an_event_for_a_week(redis, mail):
    await main.handle(message(GOOD))
    assert 0 < await redis.ttl("welcome:b8df81ae-c336-43dc-97f0-d3fb469443a3") <= 7 * 24 * 60 * 60


async def test_a_bad_message_moves_away_at_once_and_is_not_changed(redis, mail):
    dead = DeadLetters()
    await main.handle_or_move(message(BAD), dead)
    [(topic, record)] = dead.sent
    assert topic == "user.registered-dlt" and record["value"] == BAD and record["partition"] == 2
    assert ("error", b"ValidationError") in record["headers"] and mail.tries == 0


async def test_a_mail_server_that_comes_back_gets_another_try(redis, mail):
    mail.down_for, dead = 2, DeadLetters()
    await main.handle_or_move(message(GOOD), dead)
    assert mail.tries == 3 and mail.emails == ["priya@example.com"] and dead.sent == []


async def test_after_three_tries_the_message_moves_away_and_the_claim_is_given_back(redis, mail):
    mail.down_for, dead = 99, DeadLetters()
    await main.handle_or_move(message(GOOD), dead)
    assert mail.tries == 3 and dead.sent[0][1]["value"] == GOOD
    assert await redis.keys("welcome:*") == []  # so the email can still go when somebody sends the message back
