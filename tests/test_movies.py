"""Unit tests for the /api/v1/movies endpoints.

Covers Create, Read (one + list + filters), Update, Delete, and the main
error paths (404 and validation failures).
"""

BASE = "/api/v1/movies"


# ---------- CREATE ----------

def test_create_movie_returns_201_and_body(client, sample_movie):
    resp = client.post(BASE, json=sample_movie)
    assert resp.status_code == 201
    body = resp.json()
    assert body["id"] == 1
    assert body["title"] == "Inception"
    assert body["status"] == "watched"
    assert "created_at" in body and "updated_at" in body


def test_create_movie_only_title_uses_defaults(client):
    resp = client.post(BASE, json={"title": "Parasite"})
    assert resp.status_code == 201
    assert resp.json()["status"] == "want_to_watch"
    assert resp.json()["rating"] is None


def test_create_movie_missing_title_returns_422(client):
    resp = client.post(BASE, json={"director": "Nobody"})
    assert resp.status_code == 422


def test_create_movie_rating_requires_watched_status(client):
    resp = client.post(BASE, json={"title": "Dune", "status": "want_to_watch", "rating": 8})
    assert resp.status_code == 422


def test_create_movie_invalid_rating_returns_422(client):
    resp = client.post(BASE, json={"title": "Dune", "status": "watched", "rating": 11})
    assert resp.status_code == 422


# ---------- READ ----------

def test_get_movie_by_id(client, sample_movie):
    created = client.post(BASE, json=sample_movie).json()
    resp = client.get(f"{BASE}/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Inception"


def test_get_missing_movie_returns_404_with_message(client):
    resp = client.get(f"{BASE}/999")
    assert resp.status_code == 404
    assert resp.json() == {"detail": "Movie with id 999 not found"}


def test_list_movies_returns_paginated_shape(client):
    for title in ("A", "B", "C"):
        client.post(BASE, json={"title": title})
    resp = client.get(BASE, params={"limit": 2, "offset": 1})
    body = resp.json()
    assert resp.status_code == 200
    assert body["total"] == 3
    assert body["limit"] == 2 and body["offset"] == 1
    assert [m["title"] for m in body["items"]] == ["B", "C"]


def test_list_movies_filters_by_status_genre_and_search(client):
    client.post(BASE, json={"title": "Alien", "genre": "Horror", "status": "watched"})
    client.post(BASE, json={"title": "Aliens", "genre": "Action", "status": "want_to_watch"})
    client.post(BASE, json={"title": "Heat", "genre": "Action", "status": "want_to_watch"})

    assert client.get(BASE, params={"status": "watched"}).json()["total"] == 1
    assert client.get(BASE, params={"genre": "action"}).json()["total"] == 2
    assert client.get(BASE, params={"search": "alien"}).json()["total"] == 2


def test_list_movies_invalid_status_returns_422(client):
    assert client.get(BASE, params={"status": "bogus"}).status_code == 422


# ---------- UPDATE ----------

def test_update_movie_replaces_fields(client, sample_movie):
    created = client.post(BASE, json=sample_movie).json()
    updated_body = {**sample_movie, "rating": 7.5, "notes": "Overrated on rewatch."}
    resp = client.put(f"{BASE}/{created['id']}", json=updated_body)
    assert resp.status_code == 200
    assert resp.json()["rating"] == 7.5
    # Change persisted, not just echoed back.
    assert client.get(f"{BASE}/{created['id']}").json()["notes"] == "Overrated on rewatch."


def test_update_missing_movie_returns_404(client, sample_movie):
    resp = client.put(f"{BASE}/999", json=sample_movie)
    assert resp.status_code == 404


def test_update_movie_with_invalid_body_returns_422(client, sample_movie):
    created = client.post(BASE, json=sample_movie).json()
    resp = client.put(f"{BASE}/{created['id']}", json={"title": ""})
    assert resp.status_code == 422


# ---------- DELETE ----------

def test_delete_movie_returns_204_and_removes_it(client, sample_movie):
    created = client.post(BASE, json=sample_movie).json()
    resp = client.delete(f"{BASE}/{created['id']}")
    assert resp.status_code == 204
    assert resp.content == b""
    assert client.get(f"{BASE}/{created['id']}").status_code == 404


def test_delete_missing_movie_returns_404(client):
  
  def test_delete_missing_movie_returns_404(client):
    assert client.delete(f"{BASE}/999").status_code == 404

def test_health_returns_200(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "broken"}