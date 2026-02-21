import pytest

from app.storage.store import TicketStore
from app.exceptions import DuplicateTicketError, TicketNotFoundError, InvalidTicketError


def test_create_and_get_ticket():
    store = TicketStore()
    t = store.create_ticket("A", "desc", "rep", "P1", "Cat")
    got = store.get_ticket(t.ticket_id)
    assert got.ticket_id == t.ticket_id


def test_duplicate_add_raises():
    store = TicketStore()
    t = store.create_ticket("A", "desc", "rep", "P1", "Cat")
    with pytest.raises(DuplicateTicketError):
        store.add_ticket(t)


def test_get_missing_raises():
    store = TicketStore()
    with pytest.raises(TicketNotFoundError):
        store.get_ticket("T-9999")


def test_delete_ticket():
    store = TicketStore()
    t = store.create_ticket("A", "desc", "rep", "P1", "Cat")
    store.delete_ticket(t.ticket_id)
    with pytest.raises(TicketNotFoundError):
        store.get_ticket(t.ticket_id)


def test_filter_invalid_status_raises():
    store = TicketStore()
    with pytest.raises(InvalidTicketError):
        store.filter_by_status("NOT_A_STATUS")


def test_filter_invalid_priority_raises():
    store = TicketStore()
    with pytest.raises(InvalidTicketError):
        store.filter_by_priority("PX")
