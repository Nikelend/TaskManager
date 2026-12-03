from fastapi.testclient import TestClient
from app.main import app
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from uuid import uuid4

from app.database import Base, get_db
from app.config import settings
import pytest

TEST_DATABASE_URL = settings.test_database_url
test_engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
@pytest.fixture(autouse=True)
def clean_database():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    yield
    Base.metadata.drop_all(bind=test_engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)



def test_add():
    assert 2 + 3 == 5


def test_subtract():
    assert 10 - 4 == 6


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"message": "Task Manager API"}

def test_register_user():
    email = f"test-{uuid4().hex}@example.com"
    response = client.post("/users/register", json={"username": "testuser", "email": email, "password": "1234"})

    assert response.status_code == 200
    assert response.json()["username"] == "testuser"
    assert response.json()["email"] == email
    assert "password" not in response.json()
    assert "hashed_password" not in response.json()

def test_login_user():
    email = f"test-{uuid4().hex}@example.com"
    password = "1234"

    register_response = client.post(
        "/users/register",
        json={"username": "testuser","email": email,"password": password})

    assert register_response.status_code == 200

    login_response = client.post("/users/login",json={"email": email,"password": password})

    assert login_response.status_code == 200

    response_data = login_response.json()

    assert "access_token" in response_data
    assert response_data["token_type"] == "bearer"
    assert isinstance(response_data["access_token"], str)
    assert len(response_data["access_token"]) > 0

def test_login_wrong_password():
    email = f"test-{uuid4().hex}@example.com"
    password = "1234"
    
    register_response = client.post("/users/register",json={"username": "testuser","email": email,"password": password})

    assert register_response.status_code == 200

    login_response = client.post("/users/login",json={"email": email,"password": "wrong password"})
    assert login_response.status_code == 401

    assert login_response.json()["detail"] == "Invalid password"

def test_login_user_not_found():
    email = f"test-{uuid4().hex}@example.com"
    password = "1234"

    login_response = client.post("/users/login",json={"email": email, "password": password})
    assert login_response.status_code == 404

    assert login_response.json()["detail"] == "User not found"

def test_create_task():
    email = f"test-{uuid4().hex}@example.com"
    password = "1234"
        
    register_response = client.post("/users/register", json={"username": "testuser","email": email,"password": password})
    
    assert register_response.status_code == 200

    login_response = client.post("/users/login", json={"email": email,"password": password})
    
    assert login_response.status_code == 200
    
    access_token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    task_data = {"title": "Learn Python", "description": "Practice API testing", "priority": "high"}

    response = client.post("/tasks", json=task_data, headers = headers)

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["title"] == task_data["title"]
    assert response_data["description"] == task_data["description"]
    assert response_data["priority"] == task_data["priority"]
    assert "id" in response_data

def test_get_tasks():
    email = f"test-{uuid4().hex}@example.com"
    password = "1234"
            
    register_response = client.post("/users/register", json={"username": "testuser","email": email,"password": password})
        
    assert register_response.status_code == 200
    
    login_response = client.post("/users/login", json={"email": email,"password": password})
        
    assert login_response.status_code == 200
        
    access_token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}
    task_data = {"title": "Learn Python", "description": "Practice API testing", "priority": "high"}
    task_data1 = {"title": "Learn Python1", "description": "Practice API testing1", "priority": "high"}
    
    response1 = client.post("/tasks", json=task_data, headers = headers)
    response2 = client.post("/tasks", json=task_data1, headers = headers)
    
    assert response1.status_code == 200
    assert response2.status_code == 200

    response = client.get("/tasks", headers = headers)
    assert response.status_code == 200

    tasks = response.json()

    assert len(tasks) == 2
    task_titles = [task["title"] for task in tasks]
    assert "Learn Python" in task_titles
    assert "Learn Python1" in task_titles

def test_user_only_sees_own_tasks():
    email1 = f"test-{uuid4().hex}@example.com"
    email2 = f"test-{uuid4().hex}@example.com"
    password = "1234"
            
    register_response1 = client.post("/users/register", json={"username": "testuser1","email": email1,"password": password})
    register_response2 = client.post("/users/register", json={"username": "testuser2","email": email2,"password": password})
        
    assert register_response1.status_code == 200
    assert register_response2.status_code == 200

    login_response1 = client.post("/users/login", json={"email": email1, "password": password})
    login_response2 = client.post("/users/login", json={"email": email2, "password": password})

    assert login_response1.status_code == 200
    assert login_response2.status_code == 200

    token1 = login_response1.json()["access_token"]
    token2 = login_response2.json()["access_token"]

    headers1 = {"Authorization": f"Bearer {token1}"} 
    headers2 = {"Authorization": f"Bearer {token2}"}

    task_data1 = {"title": "Learn Python", "description": "Practice API testing", "priority": "high"}
    task_data2 = {"title": "Learn Python1", "description": "Practice API testing1", "priority": "medium"}

    response1 = client.post("/tasks", json=task_data1, headers = headers1)
    response2 = client.post("/tasks", json=task_data2, headers = headers2)

    task_data3 = ({"title": "Learn Python1", "description": "Practice API testing1", "priority": "low"})

    response3 = client.post("/tasks", json=task_data3, headers = headers2)

    assert response1.status_code == 200
    assert response2.status_code == 200
    assert response3.status_code == 200

    response = client.get("/tasks", headers = headers1)

    assert response.status_code == 200

    tasks = response.json()
    task_titles = [task["title"] for task in tasks]

    assert len(tasks) == 1
    assert "Learn Python" in task_titles
    assert "Learn Python1" not in task_titles

def test_update_task():
    email = f"test-{uuid4().hex}@example.com"
    password = "1234"
                
    register_response = client.post("/users/register", json={"username": "testuser","email": email,"password": password})
            
    assert register_response.status_code == 200

    login_response = client.post("/users/login", json={"email": email,"password": password})
    assert login_response.status_code == 200
        
    access_token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    task_data = {"title": "Learn Python", "description": "Practice API testing", "priority": "high"}
    response = client.post("/tasks", json=task_data, headers = headers)
    assert response.status_code == 200

    task_id = response.json()["id"]

    updated_task = {"title": "Learn Python FastAPI", "description": "Practice PUT request", "priority": "medium"}
    update_response = client.put(f"/tasks/{task_id}", json=updated_task, headers=headers)

    assert update_response.status_code == 200
    response_data = update_response.json()

    assert response_data["id"] == task_id
    assert response_data["title"] == "Learn Python FastAPI"
    assert response_data["description"] == "Practice PUT request"
    assert response_data["priority"] == "medium"

def test_delete_task():
    email = f"test-{uuid4().hex}@example.com"
    password = "1234"

    register_response = client.post("/users/register", json={"username": "testuser","email": email,"password": password})
    assert register_response.status_code == 200

    login_response = client.post("/users/login", json={"email": email,"password": password})
    assert login_response.status_code == 200

    access_token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    task_data = {"title": "Learn Python", "description": "Practice API testing", "priority": "high"}
    response = client.post("/tasks", json=task_data, headers = headers) 
    assert response.status_code == 200

    task_id = response.json()["id"]

    delete_response = client.delete(f"/tasks/{task_id}", headers=headers)
    assert delete_response.status_code == 200

    get_response = client.get("/tasks", headers = headers)
    assert get_response.status_code == 200
    assert get_response.json() == []

def test_user_cannot_update_other_user_task():
    email1 = f"test-{uuid4().hex}@example.com"
    email2 = f"test-{uuid4().hex}@example.com"
    password = "1234"
            
    register_response1 = client.post("/users/register", json={"username": "testuser1","email": email1,"password": password})
    register_response2 = client.post("/users/register", json={"username": "testuser2","email": email2,"password": password})
        
    assert register_response1.status_code == 200
    assert register_response2.status_code == 200

    login_response1 = client.post("/users/login", json={"email": email1, "password": password})
    login_response2 = client.post("/users/login", json={"email": email2, "password": password})

    assert login_response1.status_code == 200
    assert login_response2.status_code == 200

    token1 = login_response1.json()["access_token"]
    token2 = login_response2.json()["access_token"]

    headers1 = {"Authorization": f"Bearer {token1}"} 
    headers2 = {"Authorization": f"Bearer {token2}"}

    task_data1 = {"title": "Learn Python", "description": "Practice API testing", "priority": "high"}

    response1 = client.post("/tasks", json=task_data1, headers = headers1)
    
    assert response1.status_code == 200

    task_id = response1.json()["id"]

    updated_task = {"title": "Learn Python FastAPI", "description": "Practice PUT request", "priority": "medium"}
    update_response = client.put(f"/tasks/{task_id}", json=updated_task,headers = headers2)
    assert update_response.status_code == 404
    assert update_response.json()["detail"] == "Task not found"

def test_user_cannot_delete_other_user_task():
    email1 = f"test-{uuid4().hex}@example.com"
    email2 = f"test-{uuid4().hex}@example.com"
    password = "1234"
            
    register_response1 = client.post("/users/register", json={"username": "testuser1","email": email1,"password": password})
    register_response2 = client.post("/users/register", json={"username": "testuser2","email": email2,"password": password})
        
    assert register_response1.status_code == 200
    assert register_response2.status_code == 200

    login_response1 = client.post("/users/login", json={"email": email1, "password": password})
    login_response2 = client.post("/users/login", json={"email": email2, "password": password})

    assert login_response1.status_code == 200
    assert login_response2.status_code == 200

    token1 = login_response1.json()["access_token"]
    token2 = login_response2.json()["access_token"]

    headers1 = {"Authorization": f"Bearer {token1}"} 
    headers2 = {"Authorization": f"Bearer {token2}"}

    task_data1 = {"title": "Learn Python", "description": "Practice API testing", "priority": "high"}

    response1 = client.post("/tasks", json=task_data1, headers = headers1)
    
    assert response1.status_code == 200   
    task_id = response1.json()["id"]

    delete_response = client.delete(f"/tasks/{task_id}", headers=headers2)
    assert delete_response.status_code == 404

    get_response = client.get("/tasks", headers = headers1)
    assert get_response.status_code == 200

    task_ids = [task["id"] for task in get_response.json()]
    assert task_id in task_ids

def test_get_tasks_without_token():
    response = client.get("/tasks")

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

def test_create_task_without_token():
    task_data = {"title": "Learn Python", "description": "Practice API testing", "priority": "high"} 
    response = client.post("/tasks", json=task_data)

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

def test_get_tasks_with_invalid_token():
    headers = {"Authorization": "Bearer invalid_token"}    
    response = client.get("/tasks", headers = headers)

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


