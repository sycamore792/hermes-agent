"""A capped body or comment in the worker context says where the full text is (#169242)."""

from __future__ import annotations

from pathlib import Path

import pytest

from hermes_cli import kanban_db as kb
from hermes_cli import kanban_db_connect as kbc
from hermes_cli.kanban_db_context import _CTX_MAX_BODY_BYTES, _CTX_MAX_COMMENT_BYTES


@pytest.fixture
def conn(tmp_path, monkeypatch):
    home = tmp_path / ".hermes"
    home.mkdir()
    monkeypatch.setenv("HERMES_HOME", str(home))
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    kb.init_db()
    c = kbc.connect()
    try:
        yield c
    finally:
        c.close()


def test_long_body_points_to_kanban_show(conn):
    task_id = kb.create_task(conn, title="long card", body="x" * (_CTX_MAX_BODY_BYTES + 500))
    ctx = kb.build_worker_context(conn, task_id)
    assert "[truncated, 500 chars omitted" in ctx
    assert f"kanban_show(task_id='{task_id}')" in ctx


def test_long_comment_points_to_kanban_show(conn):
    task_id = kb.create_task(conn, title="t")
    kb.add_comment(conn, task_id, "worker", "y" * (_CTX_MAX_COMMENT_BYTES + 10))
    ctx = kb.build_worker_context(conn, task_id)
    assert "[truncated, 10 chars omitted" in ctx
    assert f"kanban_show(task_id='{task_id}')" in ctx


def test_short_body_has_no_marker(conn):
    task_id = kb.create_task(conn, title="t", body="do the thing")
    ctx = kb.build_worker_context(conn, task_id)
    assert "do the thing" in ctx
    assert "truncated" not in ctx
    assert "kanban_show" not in ctx
