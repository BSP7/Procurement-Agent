from app.db.database import SessionLocal
from app.db.models import Vendor


def seed():
    db = SessionLocal()
    vendors = [
        Vendor(
            name="TechCorp Supplies",
            category="IT",
            rating=4.5,
            reliability_score=0.9,
            lead_time_days=3,
            certifications="ISO 9001",
        ),
        Vendor(
            name="Global Office Solutions",
            category="Office",
            rating=4.2,
            reliability_score=0.85,
            lead_time_days=5,
            certifications="None",
        ),
        Vendor(
            name="Elite Manufacturing",
            category="Hardware",
            rating=4.8,
            reliability_score=0.95,
            lead_time_days=14,
            certifications="ISO 27001",
        ),
        Vendor(
            name="FastShip Logistics",
            category="Logistics",
            rating=4.0,
            reliability_score=0.8,
            lead_time_days=2,
            certifications="None",
        ),
        Vendor(
            name="SecureSoft Systems",
            category="Software",
            rating=4.9,
            reliability_score=0.98,
            lead_time_days=1,
            certifications="SOC 2",
        ),
    ]

    for vendor in vendors:
        existing = db.query(Vendor).filter(Vendor.name == vendor.name).first()
        if not existing:
            db.add(vendor)

    db.commit()
    db.close()
    print("Database seeded with mock vendors.")


if __name__ == "__main__":
    seed()
