import pytest
import requests
import time
from utils.logging import get_logger

logger = get_logger()
BASE_URL = "https://jsonplaceholder.typicode.com"

#Retry Decorator
def retry(func):
    def wrapper(*args, **kwargs):
        attempts = 0
        while attempts < 3:
            try:
                return func(*args, **kwargs)
            except requests.exceptions.RequestException as e:
                attempts += 1
                logger.warning(f"Retry {attempts} for {func.__name__}: {e}")
                time.sleep(2)
        raise Exception(f"Max retries exceeded for {func.__name__}")
    return wrapper

#Session Fixture
@pytest.fixture
def session():
    s = requests.Session()
    yield s
    s.close()

#Data Generator
def generate_post_data():
    yield {"title": "foo", "body": "bar", "userId": 1}
    yield {"title": "baz", "body": "qux", "userId": 2}

#API Functions
@retry
def get_all_posts(session):
    return session.get(f"{BASE_URL}/posts")

@retry
def get_post_by_id(session, post_id):
    return session.get(f"{BASE_URL}/posts/{post_id}")

@retry
def create_post(session, data):
    return session.post(f"{BASE_URL}/posts", json=data)

@retry
def update_post(session, post_id, data):
    return session.put(f"{BASE_URL}/posts/{post_id}", json=data)

@retry
def delete_post(session, post_id):
    return session.delete(f"{BASE_URL}/posts/{post_id}")

#Test Cases
# TC001-get all posts
def test_get_all_posts(session):
    response = get_all_posts(session)
    assert response.status_code == 200
    logger.info(f"Status Code: {response.status_code}")
    assert len(response.json()) == 100
# TC002-get all posts by id(1)
def test_get_post_by_id(session):
    response = get_post_by_id(session, 1)
    assert response.status_code == 200
    logger.info(f"Status Code: {response.status_code}")
    assert response.json()["id"] == 1
#TC003-get all posts by id(35)
def test_get_post_by_id_35(session):
    response = get_post_by_id(session, 35)
    assert response.status_code == 200
    logger.info(f"Status Code: {response.status_code}")
    assert response.json()["id"] == 35
# TC004 (Parametrized)
@pytest.mark.parametrize("data", generate_post_data())
def test_create_post(session, data):
    response = create_post(session, data)
    assert response.status_code == 201
    logger.info(f"Status Code: {response.status_code}")
    assert response.json()["title"] == data["title"]

# TC005-update existing post(1)
def test_update_post(session):
    data = {"title": "updated", "body": "updated body", "userId": 1}
    response = update_post(session, 1, data)
    assert response.status_code == 200
    logger.info(f"Status Code: {response.status_code}")
    assert response.json()["title"] == "updated"
#TC006-update existing post(25)
def test_update_post_25(session):
    data = {"title": "updated25", "body": "updated body", "userId": 1}
    response = update_post(session, 25, data)
    assert response.status_code == 200
    logger.info(f"Status Code: {response.status_code}")
    assert response.json()["title"] == data["title"]
    assert response.json()["body"] == data["body"]
# TC007-delete post
def test_delete_post(session):
    response = delete_post(session, 2)
    assert response.status_code == 200
    logger.info(f"Status Code: {response.status_code}")

#TC007-delete multiple posts
@pytest.mark.parametrize("post_id", [1, 5, 10])
def test_delete_multiple_posts(session, post_id):
    response = delete_post(session, post_id)
    assert response.status_code == 200
    logger.info(f"Status Code: {response.status_code}")
# TC008-getting a non-existent post
def test_get_non_existent_post(session):
    response = get_post_by_id(session, 9945)
    assert response.status_code == 404
    logger.info(f"Status Code: {response.status_code}")
# TC009-creating post with invalid data
def test_create_post_invalid_data(session):
    data = {"invalid": "data"}
    response = create_post(session, data)
    assert response.status_code == 201
    logger.info(f"Status Code: {response.status_code}")
# TC010-getting all users from the API
def test_get_all_users(session):
    response = session.get(f"{BASE_URL}/users")
    assert response.status_code == 200
    logger.info(f"Status Code: {response.status_code}")
#TC011-validating user structure
def test_user_structure(session):
    response = session.get(f"{BASE_URL}/users")
    user = response.json()[0]
    assert "id" in user
    assert "name" in user
    assert "username" in user
    assert "email" in user
    logger.info(f"Status Code: {response.status_code}")
# TC012-getting all comments
def test_get_all_comments(session):
    response = session.get(f"{BASE_URL}/comments")
    assert response.status_code == 200
    logger.info(f"Status Code: {response.status_code}")
    assert len(response.json()) > 0
# TC013
def test_get_post_comments(session):
    response = session.get(f"{BASE_URL}/posts/1/comments")
    assert response.status_code == 200
    logger.info(f"Status Code: {response.status_code}")
    assert len(response.json()) > 0