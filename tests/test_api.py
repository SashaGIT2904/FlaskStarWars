import pytest

from models import User, db
from seed import seed

CREDENTIALS = {"email": "luke@example.com", "password": "tatooine-1977"}


def test_catalogue_is_paginated(client):
    body = client.get("/characters?per_page=2").json
    assert [c["name"] for c in body["results"]] == [
        "Luke Skywalker", "Leia Organa"]
    assert (body["total"], body["pages"]) == (3, 2)


@pytest.mark.parametrize("kind", ["characters", "planets", "starships"])
def test_item_detail_and_not_found(client, kind):
    assert client.get(f"/{kind}/1").json["id"] == 1
    missing = client.get(f"/{kind}/999")
    assert (missing.status_code, missing.json) == (
        404, {"message": "Not found"})


def test_unknown_resource_returns_json_404(client):
    response = client.get("/droids")
    assert response.status_code == 404
    assert "message" in response.json


def test_register_hashes_and_hides_the_password(client):
    response = client.post("/auth/register", json=CREDENTIALS)
    assert response.status_code == 201
    assert "password" not in response.json
    stored = db.session.scalar(db.select(User)).password
    assert stored != CREDENTIALS["password"]


@pytest.mark.parametrize("body", [
    None, [], {}, {"email": "luke@example.com"},
    {"email": "not-an-email", "password": "long-enough"},
    {"email": "luke@example.com", "password": "short"},
])
def test_register_rejects_invalid_input(client, body):
    assert client.post("/auth/register", json=body).status_code == 400


def test_email_is_unique_ignoring_case(client):
    client.post("/auth/register", json=CREDENTIALS)
    repeated = {**CREDENTIALS, "email": "LUKE@example.com"}
    assert client.post("/auth/register", json=repeated).status_code == 409


def test_login_does_not_reveal_which_emails_exist(client):
    client.post("/auth/register", json=CREDENTIALS)
    wrong = client.post(
        "/auth/login", json={**CREDENTIALS, "password": "wrong-password"})
    unknown = client.post(
        "/auth/login", json={**CREDENTIALS, "email": "nobody@example.com"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json == unknown.json


def test_favorites_require_a_token(client):
    assert client.get("/me/favorites").status_code == 401
    assert client.post("/me/favorites/planets/1").status_code == 401


@pytest.mark.parametrize("kind", ["characters", "planets", "starships"])
def test_favorite_lifecycle(client, login, kind):
    headers = login()
    url = f"/me/favorites/{kind}/2"
    assert client.post(url, headers=headers).status_code == 201
    assert client.post(url, headers=headers).status_code == 409
    saved = client.get("/me/favorites", headers=headers).json
    assert [item["id"] for item in saved[kind]] == [2]
    assert client.delete(url, headers=headers).status_code == 204
    assert client.delete(url, headers=headers).status_code == 404


def test_favorites_are_private_to_each_user(client, login):
    leia, han = login(), login("han@example.com")
    client.post("/me/favorites/planets/1", headers=leia)
    assert client.get("/me/favorites", headers=han).json["planets"] == []
    assert client.delete(
        "/me/favorites/planets/1", headers=han).status_code == 404


def test_cannot_save_a_missing_item(client, login):
    response = client.post("/me/favorites/planets/999", headers=login())
    assert response.status_code == 404


def test_seed_can_run_twice(client):
    assert seed() == 0
