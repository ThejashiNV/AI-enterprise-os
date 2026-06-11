import uuid

import pytest

from src.domain import InvalidTransition, Mission, MissionStatus


def test_create_strips_and_defaults_to_draft():
    m = Mission.create(uuid.uuid4(), "  Research EVs  ", "  do it  ")
    assert m.title == "Research EVs"
    assert m.prompt == "do it"
    assert m.status is MissionStatus.DRAFT
    assert not m.is_terminal


@pytest.mark.parametrize("title,prompt", [("", "p"), ("t", ""), ("   ", "p")])
def test_create_rejects_empty(title, prompt):
    with pytest.raises(ValueError):
        Mission.create(uuid.uuid4(), title, prompt)


def test_valid_transition_path():
    m = Mission.create(uuid.uuid4(), "t", "p")
    m.transition_to(MissionStatus.PLANNING)
    m.transition_to(MissionStatus.RUNNING)
    m.transition_to(MissionStatus.AWAITING_APPROVAL)
    m.transition_to(MissionStatus.COMPLETED)
    assert m.is_terminal


def test_illegal_transition_raises():
    m = Mission.create(uuid.uuid4(), "t", "p")
    with pytest.raises(InvalidTransition):
        m.transition_to(MissionStatus.COMPLETED)  # DRAFT -> COMPLETED not allowed


def test_terminal_state_is_frozen():
    m = Mission.create(uuid.uuid4(), "t", "p")
    m.transition_to(MissionStatus.CANCELLED)
    with pytest.raises(InvalidTransition):
        m.transition_to(MissionStatus.RUNNING)
