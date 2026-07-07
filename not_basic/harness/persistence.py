"""Persistence — local sqlite checkpointer: every step saved, any thread resumable."""

import pathlib
import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver

DB = pathlib.Path("workspace") / "harness.db"


def sqlite_checkpointer() -> SqliteSaver:
    DB.parent.mkdir(parents=True, exist_ok=True)
    return SqliteSaver(sqlite3.connect(DB, check_same_thread=False))
