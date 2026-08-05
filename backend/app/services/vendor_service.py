from sqlalchemy.orm import Session

from app.db.models import Vendor
from app.repositories.vendor import vendor_repo


class VendorService:
    def __init__(self, db: Session):
        self.db = db

    def get_vendor(self, vendor_id: int) -> Vendor:
        return vendor_repo.get(self.db, vendor_id)  # type: ignore

    def search_vendors(self, category: str | None = None) -> list[Vendor]:
        if category:
            return vendor_repo.get_by_category(self.db, category)
        return vendor_repo.get_multi(self.db)
