import pytest
from fastapi import HTTPException

from backend.app import main


def test_clean_tags_dedup_and_normalize():
    tags = [" Work ", "work", "Personal", "", "  PERSONAL "]
    assert main.clean_tags(tags) == ["work", "personal"]


def test_build_id_query_empty_raises_400():
    with pytest.raises(HTTPException) as exc:
        main.build_id_query("   ")
    assert exc.value.status_code == 400


def test_build_id_query_string_id():
    query = main.build_id_query("my-note-id")
    assert query == {"_id": "my-note-id"}


@pytest.mark.asyncio
async def test_create_note_custom_id_conflict(monkeypatch):
    class DummyCollection:
        async def insert_one(self, document):
            raise main.DuplicateKeyError("duplicate")

    monkeypatch.setattr(main, "collection", DummyCollection())

    with pytest.raises(HTTPException) as exc:
        await main.create_note(main.NoteCreate(id="n1", title="T", content="C"))

    assert exc.value.status_code == 409
