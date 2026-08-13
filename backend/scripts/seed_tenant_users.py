import os
import sys

# Add the parent directory to sys.path so we can import from app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import SessionLocal, engine
from app.db.models import Base, User, Tenant
from app.api.auth import get_password_hash

def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    tenant = db.query(Tenant).filter(Tenant.name == "Acme Corp").first()
    if not tenant:
        tenant = Tenant(name="Acme Corp")
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
        print(f"Created Tenant: {tenant.name} (ID: {tenant.id})")
    
    users = [
        {"username": "acme_requester", "email": "req@acme.com", "role": "Requester"},
        {"username": "acme_manager", "email": "mgr@acme.com", "role": "Procurement Manager"},
        {"username": "acme_approver", "email": "app@acme.com", "role": "Approver"},
    ]
    
    for u_data in users:
        user = db.query(User).filter(User.username == u_data["username"]).first()
        if not user:
            user = User(
                username=u_data["username"],
                email=u_data["email"],
                hashed_password=get_password_hash("password123"),
                role=u_data["role"],
                tenant_id=tenant.id
            )
            db.add(user)
            db.commit()
            print(f"Created User: {user.username} (Role: {user.role}, Tenant: {tenant.name})")

if __name__ == "__main__":
    main()
