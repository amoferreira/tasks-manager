from __future__ import annotations

from tinydb import Query, TinyDB

from models.ticket import Ticket, TicketStatus, TicketType


class TicketRepository:
    def __init__(self, db: TinyDB) -> None:
        self._table = db.table("tickets")

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def add(self, ticket: Ticket) -> Ticket:
        data = ticket.model_dump(mode="json")
        doc_id = self._table.insert(data)
        self._table.update({"id": doc_id}, doc_ids=[doc_id])
        ticket.id = doc_id
        return ticket

    def update(self, ticket: Ticket) -> Ticket | None:
        if ticket.id is None:
            return None
        self._table.update(ticket.model_dump(mode="json"), doc_ids=[ticket.id])
        return ticket

    def delete(self, ticket_id: int) -> bool:
        if self._table.get(doc_id=ticket_id) is None:
            return False
        self._table.remove(doc_ids=[ticket_id])
        return True

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    def get(self, ticket_id: int) -> Ticket | None:
        doc = self._table.get(doc_id=ticket_id)
        return Ticket.model_validate(dict(doc)) if doc is not None else None

    def get_all(self) -> list[Ticket]:
        return [Ticket.model_validate(dict(doc)) for doc in self._table.all()]

    def get_by_status(self, status: TicketStatus) -> list[Ticket]:
        q = Query()
        return [
            Ticket.model_validate(dict(doc))
            for doc in self._table.search(q.status == status.value)
        ]

    def get_by_type(self, ticket_type: TicketType) -> list[Ticket]:
        q = Query()
        return [
            Ticket.model_validate(dict(doc))
            for doc in self._table.search(q.type == ticket_type.value)
        ]

    def search(self, query: str) -> list[Ticket]:
        lower = query.lower()
        return [
            Ticket.model_validate(dict(doc))
            for doc in self._table.all()
            if lower in doc.get("title", "").lower()
            or lower in doc.get("ticket_ref", "").lower()
            or any(lower in tag.lower() for tag in doc.get("tags", []))
        ]
