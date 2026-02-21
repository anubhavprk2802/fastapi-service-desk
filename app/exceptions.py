class InvalidTicketError(Exception):
    def __init__(self, msg):
        self.msg = msg
        super().__init__(self.msg)

    def __str__(self):
        return f"{self.msg}"

class TicketNotFoundError(Exception):
    def __init__(self, ticket_id, msg = "Ticket not found"):
        self.ticket_id = ticket_id
        self.msg = msg
        super().__init__(self.msg)

    def __str__(self):
        return f"{self.msg}: {self.ticket_id}"

class InvalidCommentError(Exception):
    def __init__(self, author, message, msg):
        self.author = author
        self.message = message
        self.msg = msg
        super().__init__(msg)

    def __str__(self):
        if self.author.strip() == "":
            return f"Author -> {self.msg}"
        return f"Message -> {self.msg}"

class DuplicateTicketError(Exception):
    def __init__(self, ticket_id: str, msg="Duplicate Ticket ID"):
        self.ticket_id: str = ticket_id
        self.msg: str = msg
        super().__init__(self.msg)

    def __str__(self):
        return f"{self.msg}: {self.ticket_id}"


class InvalidTransitionError(Exception):
    def __init__(self, current_status: str, action: str):
        self.current_status = current_status
        self.action = action
        super().__init__(f"Invalid transition: action '{self.action}' not allowed from status '{self.current_status}'")


