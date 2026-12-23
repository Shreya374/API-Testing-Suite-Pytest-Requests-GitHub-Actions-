# API Testing Suite: Pytest + Requests
Automated REST API tests for JSONPlaceholder using Python, Pytest, Requests
and JSON Schema validation, with CI on GitHub Actions.
## What it covers
- GET, POST, PUT, PATCH, DELETE on /posts
- Query filters and nested resources (/posts/1/comments)
- JSON schema validation of response bodies
- Header and response-time checks
- Negative cases: 404s, invalid endpoints, empty results
## Tech
Python 3.11, Pytest, Requests, jsonschema, pytest-html, GitHub Actions
## Run
pip install -r requirements.txt
pytest
pytest -m smoke
pytest -m negative
## CI
Every push to main runs the suite and uploads report.html as a build
artifact.
## Notes
JSONPlaceholder is a fake API: writes return success but are not saved, so
tests assert on the response, not on later reads.
