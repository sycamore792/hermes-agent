"""A known secret that is a short digit run, or one repeated character, is not an exact-value scrub.

The sudo password is published under the lowered ``MIN_KNOWN_SECRET_CHARS`` floor. An all-digit
4-7 character value then masked that digit run inside every later amount, timestamp and reference
number in the profile's output (#169177).
"""

from __future__ import annotations

from contextlib import contextmanager

import pytest

from agent import redact_secret_sources
from agent.redact_secret_sources import (MIN_KNOWN_SECRET_CHARS, REDACTED_SECRET_SOURCE_VALUE,
                                         publish_secret_source_values, redact_secret_source_values)
from hermes_constants import reset_hermes_home_override, set_hermes_home_override


@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    monkeypatch.setattr(redact_secret_sources, "_VALUES_BY_HOME", {})


@contextmanager
def _profile(home):
    token = set_hermes_home_override(str(home))
    try:
        yield
    finally:
        reset_hermes_home_override(token)


@pytest.mark.parametrize("pin", ["1234", "987654", "0000000"])
def test_short_digit_password_leaves_numbers_alone(tmp_path, pin):
    publish_secret_source_values(tmp_path, {"SUDO_PASSWORD": pin}, min_chars=MIN_KNOWN_SECRET_CHARS)
    with _profile(tmp_path):
        text = f"Rs.1{pin}.00 ref 5{pin}0"
        assert redact_secret_source_values(text) == text


@pytest.mark.parametrize("value", ["xxxx", "--------", "0" * 12])
def test_one_repeated_character_is_not_registered(tmp_path, value):
    publish_secret_source_values(tmp_path, {"SUDO_PASSWORD": value}, min_chars=MIN_KNOWN_SECRET_CHARS)
    with _profile(tmp_path):
        assert redact_secret_source_values(f"a {value} b") == f"a {value} b"


@pytest.mark.parametrize("value", ["t00r!", "hunter2", "12341234"])
def test_short_passwords_and_long_digit_runs_still_mask(tmp_path, value):
    publish_secret_source_values(tmp_path, {"SUDO_PASSWORD": value}, min_chars=MIN_KNOWN_SECRET_CHARS)
    with _profile(tmp_path):
        assert redact_secret_source_values(f"leftover: {value}") == f"leftover: {REDACTED_SECRET_SOURCE_VALUE}"
