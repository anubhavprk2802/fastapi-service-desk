import pytest

from app.storage.store import TicketStore
from app.exceptions import InvalidTicketError


def test_save_and_load_roundtrip(tmp_data_path):
    s1 = TicketStore()
    t1 = s1.create_ticket("A", "desc", "rep", "P1", "Cat")
    t2 = s1.create_ticket("B", "desc", "rep", "P2", "Cat")
    t2.start(performed_by="user")
    t2.block(performed_by="user", reason="Waiting")

    s1.save_to_file(str(tmp_data_path))

    s2 = TicketStore()
    s2.load_from_file(str(tmp_data_path))

    loaded = s2.list_all()
    assert len(loaded) == 2
    ids = {t.ticket_id for t in loaded}
    assert t1.ticket_id in ids
    assert t2.ticket_id in ids


def test_load_corrupt_json_raises(tmp_data_path):
    tmp_data_path.write_text("{ not valid json }")
    s = TicketStore()
    with pytest.raises(InvalidTicketError):
        s.load_from_file(str(tmp_data_path))


def test_counter_moves_forward_after_load(tmp_data_path):
    s1 = TicketStore()
    t1 = s1.create_ticket("A", "desc", "rep", "P1", "Cat")
    s1.save_to_file(str(tmp_data_path))

    s2 = TicketStore()
    s2.load_from_file(str(tmp_data_path))
    t2 = s2.create_ticket("B", "desc", "rep", "P2", "Cat")

    assert t2.ticket_id != t1.ticket_id
