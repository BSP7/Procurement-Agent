import abc
from sqlalchemy.orm import Session
from typing import Iterator

class DatabaseProvider(abc.ABC):
    @abc.abstractmethod
    def get_session(self) -> Iterator[Session]:
        pass
