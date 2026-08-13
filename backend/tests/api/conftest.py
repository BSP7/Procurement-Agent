import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, get_db
from main import app

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session")
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session(setup_db):
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


from app.db.models import Tenant, User
from app.infrastructure.auth.jwt import create_access_token
from app.api.auth import get_password_hash

@pytest.fixture(scope="function")
def test_user(db_session):
    tenant = Tenant(name="Test Tenant")
    db_session.add(tenant)
    db_session.commit()
    db_session.refresh(tenant)

    user = User(
        username="test_requester",
        email="test@tenant.com",
        hashed_password=get_password_hash("password"),
        role="Requester",
        tenant_id=tenant.id
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture(scope="function")
def auth_headers(test_user):
    token = create_access_token({
        "sub": test_user.username,
        "role": test_user.role,
        "tenant_id": test_user.tenant_id,
        "user_id": test_user.id
    })
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="function")
def client(db_session, auth_headers):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    c = TestClient(app)
    c.headers.update(auth_headers)
    yield c
    app.dependency_overrides.clear()
