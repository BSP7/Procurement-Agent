from sqlalchemy.orm import Session

from app.db.models import Vendor
from app.repositories.base import BaseRepository


class VendorRepository(BaseRepository[Vendor]):
    def __init__(self):
        super().__init__(Vendor)

    def get_by_category(self, db: Session, category: str) -> list[Vendor]:
        return db.query(self.model).filter(self.model.category == category).all()


vendor_repo = VendorRepository()
