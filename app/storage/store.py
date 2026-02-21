from json import JSONDecodeError
from app.models.ticket import Ticket
from app.exceptions import DuplicateTicketError,TicketNotFoundError,InvalidTicketError
import json

class TicketStore:
    def __init__(self):
        self.__tickets: dict[str,Ticket] = {}

    def add_ticket(self,ticket: Ticket)-> None:
        ts_key: str = ticket.ticket_id
        ts_value: Ticket = ticket
        if ts_key in self.__tickets:
            raise DuplicateTicketError(ticket_id=ts_key)
        self.__tickets[ts_key] = ts_value

    def get_ticket(self, ticket_id: str)-> Ticket:
        if ticket_id not in self.__tickets:
            raise TicketNotFoundError(ticket_id=ticket_id)
        return self.__tickets[ticket_id]

    def list_all(self)-> list[Ticket]:
        all_tickets: list[Ticket] = [self.__tickets[ticket] for ticket in self.__tickets]
        return all_tickets

    def create_ticket(self,title: str, description: str,reporter: str,priority: str,category: str)-> Ticket:
        new_ticket = Ticket(title=title, description=description, reporter=reporter, priority=priority, category=category)

        self.add_ticket(new_ticket)
        return new_ticket

    def delete_ticket(self, ticket_id: str)-> None:
        ticket_id = ticket_id.strip()
        if ticket_id not in self.__tickets:
            raise TicketNotFoundError(ticket_id=ticket_id)
        del(self.__tickets[ticket_id])

    def filter_by_status(self, status: str)-> list[Ticket]:
        status =  status.strip()
        if status not in Ticket.ALLOWED_STATUS:
            raise InvalidTicketError('Entered status is invalid. '
                                     'Allowed status are "OPEN", "IN_PROGRESS", "BLOCKED", "RESOLVED", "CLOSED"')
        filtered_status_list = [self.__tickets[ticket] for ticket in self.__tickets  if self.__tickets[ticket].status==status]
        return filtered_status_list

    def filter_by_priority(self, priority: str)-> list[Ticket]:
        priority = priority.strip()
        if priority not in Ticket.ALLOWED_PRIORITIES:
            raise InvalidTicketError('Entered priority is invalid. '
                                     'Allowed priority are "P1", "P2", "P3", "P4"')
        filtered_priority_list = [self.__tickets[ticket] for ticket in self.__tickets  if self.__tickets[ticket].priority==priority]
        return filtered_priority_list

    def save_to_file(self,path: str)-> None:
        temp_ticket_dict: dict = {}
        for ticket in self.__tickets:
            temp_ticket_dict[ticket] = Ticket.to_dict(ticket=self.__tickets[ticket])
        with open(path,'w') as json_file:
            json.dump(temp_ticket_dict, json_file, indent=4)

    def load_from_file(self,path: str)-> InvalidTicketError | FileNotFoundError | None:
        try:
            with open(path, 'r') as file:
                try:
                    json_data = json.load(file)
                    for data in json_data:
                        self.__tickets[data] = Ticket.from_dict(json_data[data])
                except JSONDecodeError:
                    raise InvalidTicketError("Invalid data file")
        except FileNotFoundError:
            raise FileNotFoundError

