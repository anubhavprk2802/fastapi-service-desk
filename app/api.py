from fastapi import FastAPI, HTTPException, status
from app.exceptions import InvalidTicketError, DuplicateTicketError, TicketNotFoundError, InvalidTransitionError, \
    InvalidCommentError
from app.models.ticket import Ticket
from app.storage.store import TicketStore
from app.config import DATA_PATH
from pydantic import BaseModel


class CreateTicket(BaseModel):
    title: str
    description: str
    reporter: str
    priority: str
    category: str

class TransitionTicket(BaseModel):
    performed_by: str

class BlockPayload(BaseModel):
    performed_by: str
    reason: str

class CommentTicket(BaseModel):
    author: str
    message: str

class Server:
    def __init__(self):
        self.server = FastAPI()
        self.store = TicketStore()
        self.store.load_from_file(DATA_PATH)
        self._register_routes()


    def _register_routes(self):

        @self.server.get('/')
        def root():
            return {"message": "Welcome to the ticket API"}

        @self.server.post('/tickets')
        def create_tickets(ticket_item: CreateTicket):
            new_ticket_dict: dict = {}
            try:
                new_ticket: Ticket = self.store.create_ticket(title=ticket_item.title,
                                         description=ticket_item.description,
                                         reporter=ticket_item.reporter,
                                         priority=ticket_item.priority,
                                         category=ticket_item.category)
            except (InvalidTicketError,DuplicateTicketError) as e:
                if  e == InvalidTicketError:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                        detail="Invalid ticket data")
                raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                        detail="Duplicate Ticket")
            else:
                self.store.save_to_file(DATA_PATH)
                new_ticket_dict[new_ticket.ticket_id] = Ticket.to_dict(ticket=new_ticket)
            return new_ticket_dict

        @self.server.get('/tickets')
        def list_all_tickets():
            tickets = self.store.list_all()
            return [Ticket.to_dict(ticket=t) for t in tickets]

        @self.server.get('/tickets/{ticket_id}')
        def get_one_ticket(ticket_id: str):
            try:
                fetched_tickets: Ticket = self.store.get_ticket(ticket_id)
            except TicketNotFoundError:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="Ticket not found")
            return Ticket.to_dict(ticket=fetched_tickets)

        @self.server.delete('/tickets/{ticket_id}')
        def delete_ticket(ticket_id: str):
            try:
                self.store.delete_ticket(ticket_id)
            except TicketNotFoundError:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="Ticket not found")
            self.store.save_to_file(DATA_PATH)
            return {"message": f"Ticket {ticket_id} deleted successfully"}

        @self.server.get('/tickets/status/{ticket_status}')
        def get_tickets_by_status(ticket_status: str):
            try:
                fetched_tickets: list = self.store.filter_by_status(ticket_status)
            except InvalidTicketError:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                    detail="Invalid ticket status")
            return [Ticket.to_dict(ticket=t) for t in fetched_tickets]

        @self.server.get('/tickets/priority/{priority}')
        def get_tickets_by_priority(priority: str):
            try:
                fetched_tickets: list = self.store.filter_by_priority(priority)
            except InvalidTicketError:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                    detail="Invalid ticket priority")
            return [Ticket.to_dict(ticket=t) for t in fetched_tickets]

        @self.server.post('/tickets/{ticket_id}/comments')
        def add_ticket_comments(ticket_id: str, payload: CommentTicket):
            try:
                fetched_ticket: Ticket = self.store.get_ticket(ticket_id)
            except TicketNotFoundError:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="Ticket not found")
            else:
                try:
                    fetched_ticket.add_comment(author=payload.author, message=payload.message)
                except InvalidCommentError:
                    raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                        detail="Invalid comment")
                self.store.save_to_file(DATA_PATH)
                return Ticket.to_dict(ticket=fetched_ticket)


        @self.server.patch('/tickets/{ticket_id}/start')
        def start_ticket(ticket_id: str, payload: TransitionTicket):
            try:
                fetched_ticket: Ticket = self.store.get_ticket(ticket_id)
            except TicketNotFoundError:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="Ticket not found")
            else:
                try:
                    fetched_ticket.start(performed_by=payload.performed_by)
                except InvalidTransitionError:
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                        detail="Invalid ticket transition")
            self.store.save_to_file(DATA_PATH)
            return Ticket.to_dict(ticket=fetched_ticket)

        @self.server.patch('/tickets/{ticket_id}/block')
        def block_ticket(ticket_id: str, payload: BlockPayload):
            try:
                fetched_ticket: Ticket = self.store.get_ticket(ticket_id)
            except TicketNotFoundError:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="Ticket not found")
            else:
                try:
                    fetched_ticket.block(performed_by=payload.performed_by,reason=payload.reason)
                except (InvalidTransitionError,InvalidTicketError):
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                        detail="Invalid ticket transition/reason")
            self.store.save_to_file(DATA_PATH)
            return Ticket.to_dict(ticket=fetched_ticket)

        @self.server.patch('/tickets/{ticket_id}/unblock')
        def unblock_ticket(ticket_id: str, payload: TransitionTicket):
            try:
                fetched_ticket: Ticket = self.store.get_ticket(ticket_id)
            except TicketNotFoundError:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="Ticket not found")
            else:
                try:
                    fetched_ticket.unblock(performed_by=payload.performed_by)
                except InvalidTransitionError:
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                        detail="Invalid ticket transition")
            self.store.save_to_file(DATA_PATH)
            return Ticket.to_dict(ticket=fetched_ticket)

        @self.server.patch('/tickets/{ticket_id}/resolve')
        def resolve_ticket(ticket_id: str, payload: TransitionTicket):
            try:
                fetched_ticket: Ticket = self.store.get_ticket(ticket_id)
            except TicketNotFoundError:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="Ticket not found")
            else:
                try:
                    fetched_ticket.resolve(performed_by=payload.performed_by)
                except InvalidTransitionError:
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                        detail="Invalid ticket transition")
            self.store.save_to_file(DATA_PATH)
            return Ticket.to_dict(ticket=fetched_ticket)

        @self.server.patch('/tickets/{ticket_id}/close')
        def close_ticket(ticket_id: str, payload: TransitionTicket):
            try:
                fetched_ticket: Ticket = self.store.get_ticket(ticket_id)
            except TicketNotFoundError:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="Ticket not found")
            else:
                try:
                    fetched_ticket.close(performed_by=payload.performed_by)
                except InvalidTransitionError:
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                        detail="Invalid ticket transition")
            self.store.save_to_file(DATA_PATH)
            return Ticket.to_dict(ticket=fetched_ticket)

        @self.server.patch('/tickets/{ticket_id}/reopen')
        def reopen_ticket(ticket_id: str, payload: TransitionTicket):
            try:
                fetched_ticket: Ticket = self.store.get_ticket(ticket_id)
            except TicketNotFoundError:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                    detail="Ticket not found")
            else:
                try:
                    fetched_ticket.reopen(performed_by=payload.performed_by)
                except InvalidTransitionError:
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                        detail="Invalid ticket transition")
            self.store.save_to_file(DATA_PATH)
            return Ticket.to_dict(ticket=fetched_ticket)