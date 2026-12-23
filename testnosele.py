Folder structure
api-testing-suite/
├── .github/
│ └── workflows/
│ └── tests.yml
├── tests/
│ ├── conftest.py
│ ├── test_posts.py
│ ├── test_users.py
│ └── test_negative.py
├── requirements.txt
├── pytest.ini
└── README.md

requirements.txt
requests==2.32.3
pytest==8.3.3
pytest-html==4.1.1
jsonschema==4.23.0

pytest.ini
[pytest]
addopts = -v --html=report.html --self-contained-html
markers =
 smoke: quick sanity tests
 negative: invalid input and error cases

tests/conftest.py
import pytest
import requests
BASE = "https://jsonplaceholder.typicode.com"
@pytest.fixture(scope="session")
def base():
 return BASE

@pytest.fixture(scope="session")
def s():
 sess = requests.Session()
 sess.headers.update({"Content-Type": "application/json; charset=UTF-8"})
 yield sess
 sess.close()

tests/test_posts.py
import pytest
from jsonschema import validate
POST_SCHEMA = {
 "type": "object",
 "required": ["userId", "id", "title", "body"],
 "properties": {
 "userId": {"type": "integer"},
 "id": {"type": "integer"},
 "title": {"type": "string"},
 "body": {"type": "string"},
 },
}

@pytest.mark.smoke
def test_get_all_posts(s, base):
 r = s.get(f"{base}/posts")
 assert r.status_code == 200
 assert len(r.json()) == 100
 assert r.elapsed.total_seconds() < 3

@pytest.mark.smoke
def test_get_single_post_schema(s, base):
 r = s.get(f"{base}/posts/1")
 assert r.status_code == 200
 validate(r.json(), POST_SCHEMA)
 assert r.json()["id"] == 1

def test_filter_posts_by_user(s, base):
 r = s.get(f"{base}/posts", params={"userId": 1})
 assert r.status_code == 200
 assert all(p["userId"] == 1 for p in r.json())

def test_get_comments_of_post(s, base):
 r = s.get(f"{base}/posts/1/comments")
 assert r.status_code == 200
 assert all(c["postId"] == 1 for c in r.json())

def test_create_post(s, base):
 body = {"title": "qa", "body": "testing", "userId": 1}
 r = s.post(f"{base}/posts", json=body)
 assert r.status_code == 201
 d = r.json()
 assert d["title"] == "qa" and d["userId"] == 1
 assert "id" in d

def test_update_post_put(s, base):
 body = {"id": 1, "title": "new", "body": "upd", "userId": 1}
 r = s.put(f"{base}/posts/1", json=body)
 assert r.status_code == 200
 assert r.json()["title"] == "new"

def test_patch_post(s, base):
 r = s.patch(f"{base}/posts/1", json={"title": "patched"})
 assert r.status_code == 200
 assert r.json()["title"] == "patched"

def test_delete_post(s, base):
 r = s.delete(f"{base}/posts/1")
 assert r.status_code == 200

tests/test_users.py

import pytest

@pytest.mark.smoke
def test_get_users(s, base):
 r = s.get(f"{base}/users")
 assert r.status_code == 200
 assert len(r.json()) == 10

@pytest.mark.parametrize("uid", [1, 5, 10])
def test_user_has_valid_email(s, base, uid):
 r = s.get(f"{base}/users/{uid}")
 assert r.status_code == 200
 assert "@" in r.json()["email"]

def test_user_has_nested_address(s, base):
 d = s.get(f"{base}/users/1").json()
 assert "geo" in d["address"]
 assert {"lat", "lng"} <= set(d["address"]["geo"])

def test_content_type_header(s, base):
 r = s.get(f"{base}/users/1")
 assert "application/json" in r.headers["Content-Type"]

tests/test_negative.py

import pytest

@pytest.mark.negative
@pytest.mark.parametrize("path", ["/posts/9999", "/users/0",
"/comments/99999"])
def test_missing_resource_returns_404(s, base, path):
 assert s.get(f"{base}{path}").status_code == 404

@pytest.mark.negative
def test_invalid_endpoint_returns_404(s, base):
 assert s.get(f"{base}/postss").status_code == 404

@pytest.mark.negative
def test_filter_with_no_match_returns_empty_list(s, base):
 r = s.get(f"{base}/posts", params={"userId": 9999})
 assert r.status_code == 200
 assert r.json() == []

@pytest.mark.negative
def test_response_time_under_limit(s, base):
 assert s.get(f"{base}/posts/1").elapsed.total_seconds() < 3

.github/workflows/tests.yml

name: API Tests

on:
 push:
 branches: [main]
 pull_request:
 branches: [main]

jobs:
 test:
 runs-on: ubuntu-latest
 steps:
 - uses: actions/checkout@v4
 - uses: actions/setup-python@v5
 with:
 python-version: "3.11"
 - run: pip install -r requirements.txt
 - run: pytest
 - uses: actions/upload-artifact@v4
 if: always()
 with:
 name: test-report
 path: report.htm