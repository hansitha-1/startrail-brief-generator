"""Tests for the in-memory brief store (app/storage.py)."""

from app.storage import BriefStore


def test_new_store_is_empty():
    assert BriefStore().last() == []


def test_returns_briefs_newest_first():
    store = BriefStore()
    store.add("first")
    store.add("second")
    assert store.last() == ["second", "first"]


def test_keeps_only_the_last_5_briefs():
    store = BriefStore()
    for i in range(1, 8):  # adds brief 1 to brief 7
        store.add(f"brief {i}")
    assert store.last() == ["brief 7", "brief 6", "brief 5", "brief 4", "brief 3"]


def test_clear_empties_the_store():
    store = BriefStore()
    store.add("something")
    store.clear()
    assert store.last() == []