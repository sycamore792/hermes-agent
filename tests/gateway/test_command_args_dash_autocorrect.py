"""Command args undo iOS dash auto-correct outside double-quoted spans only (#169569)."""

from __future__ import annotations

import json

import pytest

from gateway.config import Platform
from gateway.platforms.event import MessageEvent
from gateway.session import SessionSource


def _args(text: str) -> str:
    source = SessionSource(platform=Platform.TELEGRAM, user_id="1", chat_id="2", user_name="u")
    return MessageEvent(text=text, source=source).get_command_args()


@pytest.mark.parametrize("label", ["A—B", "A — B", "2020–2024", "——x"])
def test_json_string_values_keep_their_dashes(label):
    args = _args("/json-echo " + json.dumps({"label": label}, ensure_ascii=False))
    assert json.loads(args)["label"] == label


def test_flags_outside_quotes_are_still_restored():
    assert _args("/cmd —force –v ——x") == "--force -v --x"


def test_quoted_value_is_kept_and_flag_beside_it_restored():
    assert _args('/cmd —title "Q1–Q2 plan"') == '--title "Q1–Q2 plan"'


def test_unbalanced_quote_normalizes_like_before():
    assert _args('/cmd "—force') == '"--force'
