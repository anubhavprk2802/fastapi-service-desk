import pytest

from app.models.ticket import Ticket
from app.exceptions import InvalidTransitionError, InvalidTicketError


def test_ticket_starts_open():
    t = Ticket("A", "desc", "rep", "P1", "Cat")
    assert t.status == "OPEN"


def test_open_to_in_progress():
    t = Ticket("A", "desc", "rep", "P1", "Cat")
    t.start(performed_by="user")
    assert t.status == "IN_PROGRESS"


def test_invalid_transition_raises():
    t = Ticket("A", "desc", "rep", "P1", "Cat")
    with pytest.raises(InvalidTransitionError):
        t.close(performed_by="user")


def test_block_requires_reason():
    t = Ticket("A", "desc", "rep", "P1", "Cat")
    t.start(performed_by="user")

    with pytest.raises(InvalidTicketError):
        t.block(performed_by="user", reason="")

    with pytest.raises(InvalidTicketError):
        t.block(performed_by="user", reason="   ")


def test_block_unblock_clears_reason():
    t = Ticket("A", "desc", "rep", "P1", "Cat")
    t.start(performed_by="user")

    t.block(performed_by="user", reason="Waiting vendor")
    assert t.status == "BLOCKED"
    assert t.block_reason == "Waiting vendor"

    t.unblock(performed_by="user")
    assert t.status == "IN_PROGRESS"
    assert t.block_reason is None


def test_resolve_close_reopen():
    t = Ticket("A", "desc", "rep", "P1", "Cat")
    t.start(performed_by="user")
    t.resolve(performed_by="user")
    assert t.status == "RESOLVED"

    t.close(performed_by="user")
    assert t.status == "CLOSED"

    t.reopen(performed_by="user")
    assert t.status == "OPEN"
