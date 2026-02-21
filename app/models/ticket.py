from app.models.comment import Comment
from datetime import datetime
from app.exceptions import InvalidTicketError,InvalidTransitionError


class Ticket:
    # Class constant
    ALLOWED_PRIORITIES: set = {"P1", "P2", "P3", "P4"}
    ALLOWED_STATUS: set = {"OPEN", "IN_PROGRESS", "BLOCKED", "RESOLVED", "CLOSED"}
    VALID_TRANSITIONS: dict[str,dict[str,str]] = {'OPEN':{'start':'IN_PROGRESS'},
                                                  'IN_PROGRESS':{'block':'BLOCKED',
                                                                 'resolve':'RESOLVED'},
                                                  'BLOCKED':{'unblock':'IN_PROGRESS'},
                                                  'RESOLVED':{'close':'CLOSED','reopen':'OPEN'},
                                                  'CLOSED':{'reopen':'OPEN'}}

    # Initialize class variable
    counter: int = 1

    def __init__(self,title: str, description: str, reporter: str, priority: str, category: str, is_restore: bool = False,**restored_ticket):

        if title.strip() == "":
            raise InvalidTicketError("Title cannot be empty")
        if reporter.strip() == "":
            raise InvalidTicketError("Reporter cannot be empty")
        if priority.strip() not in self.ALLOWED_PRIORITIES:
            raise InvalidTicketError("Priority must be one of P1, P2, P3, P4")
        if category.strip() == "":
            raise InvalidTicketError("Category cannot be empty")

        # Initialize object attributes
        self.title: str = title.strip()
        self.description: str = description.strip()
        self.reporter: str = reporter.strip()
        self.priority: str = priority.strip()
        self.category: str = category.strip()
        # Initialize other attributes
        self.created_at: datetime = datetime.now()
        self.comments: list[Comment] = []

        if not is_restore:
            # Initialize status for a ticket
            self.__status = "OPEN"
            self.__block_reason = None

            # Set Ticket ID
            self.ticket_id: str = f"T-{Ticket.counter:04d}"
            # Increment ID for the second object
            Ticket.counter += 1
        else:

            try:
                self.created_at = datetime.fromisoformat(restored_ticket["created_at"])
            except (KeyError, TypeError, ValueError):
                raise InvalidTicketError("Invalid data file")
            self.__status = restored_ticket["status"]
            if self.__status not in self.ALLOWED_STATUS:
                raise InvalidTicketError('Entered status is invalid. '
                                         'Allowed status are "OPEN", "IN_PROGRESS", "BLOCKED", "RESOLVED", "CLOSED"')
            raw_reason = restored_ticket.get("block_reason")
            if self.__status != "BLOCKED":
                self.__block_reason = None
            else:
                if raw_reason is None or str(raw_reason).strip() == "":
                    raise InvalidTicketError("Invalid data file")
                self.__block_reason = str(raw_reason).strip()
            self.ticket_id: str = restored_ticket["ticket_id"]
            try:
                curr_max_id = int(self.ticket_id.split('-')[1])
            except (ValueError,IndexError):
                raise InvalidTicketError("Invalid ticket ID format")
            else:
                if Ticket.counter <= curr_max_id:
                    Ticket.counter = curr_max_id + 1

    def __str__(self)-> str:
        if len(self.comments) == 0:
            latest_comment = "No comments yet"
        else:
            latest_author = self.comments[-1].author
            latest_comment = f"{latest_author} - {self.comments[-1].message}"

        blocked_line = ""
        if self.__status == "BLOCKED":
            blocked_line = f"Block Reason: {self.__block_reason}"

        return (f"Ticket ID: {self.ticket_id}"
                f"\nTitle: {self.title}"
                f"\nStatus: {self.status}"
                f"\nPriority & Category: {self.priority} - {self.category}"
                f"\nReporter: {self.reporter}"
                f"\nCreated At: {self.created_at.strftime('%Y-%m-%d %H:%M:%S')}"
                f"\nComments: {len(self.comments)}"
                f"\nLatest Comment: {latest_comment}"
                f"\n{blocked_line}")

    def __repr__(self)-> str:
        title = self.title
        if len(title) > 30:
            title = title[:27] + "..."

        created = self.created_at.isoformat(timespec="seconds")
        return (
            "Ticket("
            f"ticket_id={self.ticket_id!r}, "
            f"title={title!r}, "
            f"priority={self.priority!r}, "
            f"category={self.category!r}, "
            f"reporter={self.reporter!r}, "
            f"created_at={created!r}, "
            f"comments={len(self.comments)}"
            ")"
        )

    def add_comment(self, author: str, message: str)-> Comment:
        comment_added = Comment(author, message)
        self.comments.append(comment_added)
        return comment_added

    @property
    def status(self)-> str:
        return self.__status

    @property
    def block_reason(self):
        return self.__block_reason

    @staticmethod
    def to_dict(ticket)-> dict:
        ticket_dict: dict = {
            "ticket_id": ticket.ticket_id,
            "title": ticket.title,
            "description": ticket.description,
            "reporter": ticket.reporter,
            "priority": ticket.priority,
            "category": ticket.category,
            "created_at": ticket.created_at.isoformat(),
            "status": ticket.status,
            "block_reason": ticket.block_reason,
            "comments": Comment.to_dict(ticket.comments)
        }
        return ticket_dict

    @staticmethod
    def from_dict(ticket: dict):
        new_ticket = Ticket(title=ticket["title"], description=ticket["description"], reporter=ticket["reporter"]
                            , priority=ticket["priority"], category=ticket["category"], is_restore=True,status=ticket["status"]
                            , block_reason=ticket["block_reason"], created_at=ticket["created_at"], ticket_id=ticket["ticket_id"])
        new_ticket.comments = Comment.from_dict(ticket['comments'])
        return new_ticket


    def __transition(self,action: str)->None:
        allowed = self.VALID_TRANSITIONS.get(self.__status,{})
        if action not in allowed:
            raise InvalidTransitionError(self.__status, action)
        self.__status = allowed[action]

    def start(self,performed_by: str)-> None:
        self.__transition('start')

    def block(self,performed_by: str, reason: str)-> None:
        if reason is None or reason.strip()=="":
            raise InvalidTicketError("Block reason cannot be empty")
        self.__block_reason = reason.strip()
        self.__transition('block')


    def unblock(self,performed_by: str)-> None:
        self.__block_reason = None
        self.__transition('unblock')

    def resolve(self,performed_by: str)-> None:
        self.__transition('resolve')

    def close(self,performed_by: str)-> None:
        self.__transition('close')

    def reopen(self,performed_by: str)-> None:
        self.__transition('reopen')










