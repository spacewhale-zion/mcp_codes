import pytest

from models.note import Note, NoteCreate, NoteUpdate


def make_note(title="Repository test note", content="Repository test content", tags=None):
    return NoteCreate(title=title, content=content, tags=tags or [])


def test_create_and_get_by_id(repository):
    created = repository.create(make_note(tags=["MCP", "Python"]))

    assert isinstance(created, Note)
    assert created.id > 0
    assert created.tags == ["MCP", "Python"]
    assert created.created_at is not None
    assert created.updated_at is not None
    assert repository.get_by_id(created.id) == created
    assert repository.get_by_id(-1) is None


def test_create_with_empty_tags(repository):
    created = repository.create(make_note())

    assert created.tags == []


def test_get_all_count_order_and_pagination(repository):
    created = [repository.create(make_note(title=f"Note {i}")) for i in range(5)]

    assert repository.count() == 5
    all_notes = repository.get_all(limit=4)
    first_page = repository.get_all(limit=2, offset=0)
    second_page = repository.get_all(limit=2, offset=2)

    assert len(repository.get_all(limit=2)) == 2
    assert first_page == all_notes[:2]
    assert second_page == all_notes[2:4]
    assert set(note.id for note in first_page).isdisjoint(
        note.id for note in second_page
    )
    assert [note.id for note in repository.get_all()] == sorted(
        (note.id for note in created), reverse=True
    )
    assert repository.get_all(offset=100) == []


@pytest.mark.parametrize("limit", [0, -1, 101])
def test_get_all_rejects_invalid_limit(repository, limit):
    with pytest.raises(ValueError):
        repository.get_all(limit=limit)


def test_get_all_rejects_negative_offset(repository):
    with pytest.raises(ValueError):
        repository.get_all(offset=-1)


def test_update_fields_and_empty_update(repository):
    created = repository.create(
        make_note(title="Original", content="Original content", tags=["MCP"])
    )

    title_updated = repository.update(created.id, NoteUpdate(title="Updated"))
    assert title_updated is not None
    assert title_updated.title == "Updated"
    assert title_updated.content == created.content
    assert title_updated.tags == created.tags

    all_updated = repository.update(
        created.id,
        NoteUpdate(title="Final", content="Final content", tags=["AI"]),
    )
    assert all_updated is not None
    assert all_updated.title == "Final"
    assert all_updated.content == "Final content"
    assert all_updated.tags == ["AI"]

    tags_cleared = repository.update(created.id, NoteUpdate(tags=[]))
    assert tags_cleared is not None
    assert tags_cleared.tags == []

    unchanged = repository.update(created.id, NoteUpdate())
    assert unchanged == tags_cleared
    assert repository.update(-1, NoteUpdate(title="Missing")) is None


def test_delete(repository):
    note = repository.create(make_note())
    other_note = repository.create(make_note(title="Keep this note"))

    assert repository.delete(note.id) is True
    assert repository.get_by_id(note.id) is None
    assert repository.get_by_id(other_note.id) == other_note
    assert repository.delete(note.id) is False
    assert repository.delete(-1) is False


def test_filter_by_tag_exact_match_and_pagination(repository):
    mcp_note = repository.create(make_note(title="MCP", tags=["MCP", "Python"]))
    python_note = repository.create(make_note(title="Python", tags=["Python"]))
    similar_note = repository.create(make_note(title="MCP Server", tags=["MCP Server"]))
    repository.create(make_note(title="No tags"))

    results = repository.filter_by_tag("  MCP  ", limit=100)
    assert results == [mcp_note]
    assert similar_note not in results
    assert python_note not in results
    assert repository.filter_by_tag("Python", limit=100) == [python_note, mcp_note]

    all_results = repository.filter_by_tag("Python", limit=4)
    assert repository.filter_by_tag("Python", limit=1, offset=0) == all_results[:1]
    assert repository.filter_by_tag("Python", limit=1, offset=1) == all_results[1:2]
    assert repository.filter_by_tag("unknown") == []


@pytest.mark.parametrize("tag", ["", "   "])
def test_filter_by_tag_rejects_empty_tag(repository, tag):
    with pytest.raises(ValueError):
        repository.filter_by_tag(tag)


@pytest.mark.parametrize("limit", [0, -1, 101])
def test_filter_by_tag_rejects_invalid_limit(repository, limit):
    with pytest.raises(ValueError):
        repository.filter_by_tag("MCP", limit=limit)


def test_filter_by_tag_rejects_negative_offset(repository):
    with pytest.raises(ValueError):
        repository.filter_by_tag("MCP", offset=-1)


def test_search_title_content_escaping_and_pagination(repository):
    title_note = repository.create(
        make_note(title="UniqueSearchTitleXYZ", tags=["Search"])
    )
    content_note = repository.create(
        make_note(title="Regular title", content="Contains UniqueSearchContentXYZ", tags=["Search"])
    )
    percent_note = repository.create(
        make_note(title="100% coverage", tags=["Search"])
    )
    underscore_note = repository.create(
        make_note(title="snake_case_note", tags=["Search"])
    )
    wildcard_matches = repository.create(
        make_note(title="snakeXcaseXnote", content="1000 coverage", tags=["Search"])
    )

    assert repository.search("UniqueSearchTitleXYZ", limit=100) == [title_note]
    assert repository.search("UniqueSearchContentXYZ", limit=100) == [content_note]
    assert repository.search("  UniqueSearchTitleXYZ  ", limit=100) == [title_note]

    percent_results = repository.search("100%", limit=100)
    assert percent_note in percent_results
    assert wildcard_matches not in percent_results

    underscore_results = repository.search("snake_case", limit=100)
    assert underscore_note in underscore_results
    assert wildcard_matches not in underscore_results
    assert repository.search("unknown query") == []

    all_results = repository.search("Search", limit=4)
    first_page = repository.search("Search", limit=2, offset=0)
    second_page = repository.search("Search", limit=2, offset=2)
    assert first_page == all_results[:2]
    assert second_page == all_results[2:4]
    assert [note.id for note in all_results] == sorted(
        (note.id for note in all_results), reverse=True
    )


@pytest.mark.parametrize("query", ["", "   "])
def test_search_rejects_empty_query(repository, query):
    with pytest.raises(ValueError):
        repository.search(query)


@pytest.mark.parametrize("limit", [0, -1, 101])
def test_search_rejects_invalid_limit(repository, limit):
    with pytest.raises(ValueError):
        repository.search("MCP", limit=limit)


def test_search_rejects_negative_offset(repository):
    with pytest.raises(ValueError):
        repository.search("MCP", offset=-1)
