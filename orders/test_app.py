from unittest.mock import Mock, patch

import pytest
import requests

from app import app, db


@pytest.fixture
def client():
    with app.app_context():
        db.drop_all()
        db.create_all()
    return app.test_client()


def test_health(client):
    assert client.get("/health").status_code == 200


@patch("app.requests.post")
def test_create_order(post, client):
    post.return_value = Mock(ok=True, json=lambda: {"name": "Laptop", "price": 1000})
    response = client.post("/orders", json={"product_id": 1, "quantity": 2})
    assert response.status_code == 201
    assert client.get("/orders").json == [
        {"id": 1, "product": "Laptop", "quantity": 2, "total": 2000}
    ]


@patch("app.requests.post")
def test_out_of_stock_is_not_saved(post, client):
    post.return_value = Mock(ok=False, status_code=409, content=b'{"error": "Not enough stock"}')
    response = client.post("/orders", json={"product_id": 1, "quantity": 99})
    assert response.status_code == 409
    assert response.json["error"] == "Not enough stock"
    assert client.get("/orders").json == []


@patch("app.requests.post", side_effect=requests.ConnectionError)
def test_products_service_down(post, client):
    assert client.post("/orders", json={"product_id": 1, "quantity": 1}).status_code == 503


def test_missing_product_id(client):
    assert client.post("/orders", json={"quantity": 1}).status_code == 400
