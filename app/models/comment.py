from dataclasses import dataclass, field
from datetime import datetime
from app.exceptions import InvalidCommentError

@dataclass
class Comment:
    author:str
    message:str
    timestamp: datetime = field(default_factory = datetime.now)

    def __post_init__(self):
        if self.message.strip() == "":
            raise InvalidCommentError(self.author, self.message, "Message cannot be empty")
        if self.author.strip() == "":
            raise InvalidCommentError(self.author, self.message, "Author cannot be empty")

    @staticmethod
    def to_dict(comments: list)->  list:
        temp_comm_list: list = [{"author": comm_obj.author, "message": comm_obj.message} for comm_obj in comments]
        return temp_comm_list

    @staticmethod
    def from_dict(comments: dict)-> list:
        comm_added: list = [Comment(author=comment['author'],message=comment['message']) for comment in comments]
        return comm_added