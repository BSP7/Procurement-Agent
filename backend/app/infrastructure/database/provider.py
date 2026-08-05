import abc
from collections.abc import Iterator

from sqlalchemy.orm import Session


class DatabaseProvider(abc.ABC):
    @abc.abstractmethod
    def get_session(self) -> Iterator[Session]:
        pass
