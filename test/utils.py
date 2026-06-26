from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker
from database import Base
from main import app
from fastapi.testclient import TestClient
import pytest
from models import Todos


SQLALCHEMY_DATABASE_URL = "sqlite:///./testdb.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass = StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

def override_get_current_user():
    return {'username': 'krishna', 'id': 1, 'user_role': 'admin'}

client = TestClient(app)

@pytest.fixture
def test_todo():
    todo = Todos(
        title="Learn to code!",
        description="Need to learn everyday!",
        priority=5,
        complete=False,
        owner_id=1,
    )

    db = TestingSessionLocal()
    db.add(todo)
    db.commit()
    yield todo
    with engine.connect() as connection:
        connection.execute(text("DELETE FROM todos;"))
        connection.commit()

import pytest
from models import Users
from test.utils import TestingSessionLocal
from passlib.context import CryptContext

# Set up the hasher for the test database
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@pytest.fixture
def test_user():
    user = Users(
        username="krishna",
        email="krishna@email.com",
        first_name="Krishna",
        last_name="Yadav",
        # Fix 1: Actually hash the test password so passlib doesn't crash
        hashed_password=bcrypt_context.hash("testpassword"),
        role="admin",
        # Fix 2: Match the exact phone number format the test expects
        phone_number="(111)-111-1111"
    )
    db = TestingSessionLocal()
    db.add(user)
    db.commit()
    db.refresh(user)
    
    yield user
    
    db.query(Users).filter(Users.id == user.id).delete()
    db.commit()