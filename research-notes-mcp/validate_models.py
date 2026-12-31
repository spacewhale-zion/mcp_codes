from datetime import datetime

from pydantic import ValidationError
from models.note import NoteCreate, NoteUpdate, Note


# Test 1 — Valid note

print("\nTest 1 — Valid note")

note = NoteCreate(
    title="MCP Architecture",
    content="MCP follows a host-client-server architecture.",
    tags=["MCP", "AI"]
)

print(note.model_dump())

assert note.title == "MCP Architecture"
assert note.tags == ["MCP", "AI"]


# Test 2 — Invalid title

print("\nTest 2 — Invalid title")

try:
    NoteCreate(
        title="   ",
        content="Learning MCP"
    )

except ValidationError as e:
    print(e)

else:
    raise AssertionError("Invalid title was accepted")


# Test 3 — Duplicate tags

print("\nTest 3 — Duplicate tags")

note = NoteCreate(
    title="MCP Tools",
    content="Understanding tool registration.",
    tags=["MCP", "AI", "MCP", "Python"]
)

print(note.tags)

assert note.tags == ["MCP", "AI", "Python"]


# Test 4 — Partial update

print("\nTest 4 — Partial update")

update = NoteUpdate(
    title="Advanced MCP Architecture"
)

result = update.model_dump(exclude_unset=True)

print(result)

assert result == {
    "title": "Advanced MCP Architecture"
}


# Test 5 — Timestamp conversion

print("\nTest 5 — Timestamp conversion")

note = Note(
    id=1,
    title="MCP",
    content="Learning MCP",
    tags=["AI"],
    created_at="2026-12-25 10:00:00",
    updated_at="2026-12-25 10:00:00"
)

print(type(note.created_at))

assert isinstance(note.created_at, datetime)
assert isinstance(note.updated_at, datetime)

print("\nAll model tests passed successfully.")


# Test 6 — Whitespace removal

note = NoteCreate(
    title="   MCP   ",
    content="   Learning MCP   ",
    tags=[" AI "]
)

assert note.title == "MCP"
assert note.content == "Learning MCP"
assert note.tags == ["AI"]


# Test 7 — Clear existing tags

update = NoteUpdate(tags=[])

assert update.model_dump(exclude_unset=True) == {
    "tags": []
}


# Test 8 — Empty update

update = NoteUpdate()

assert update.model_dump(exclude_unset=True) == {}


# Test 9 — Explicit None

update = NoteUpdate(title=None)

assert update.model_dump(exclude_unset=True) == {
    "title": None
}


# Test 10 — Invalid tag

try:
    NoteCreate(
        title="MCP",
        content="Learning MCP",
        tags=["AI", "   "]
    )

except ValidationError:
    pass

else:
    raise AssertionError("Empty tag was accepted")

print("\nAll model tests passed successfully.")