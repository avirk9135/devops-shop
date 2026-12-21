from unittest.mock import Mock, patch

import pytest
import requests

from app import app


@pytest.fixture
def client():
    return app.test_client()


def test_health(client):
    assert client.get("/health").status_code == 200


@patch("app.fetch")
def test_index_shows_products_and_orders(fetch, client):
    fetch.side_effect = [
        [{"id": 1, "name": "Laptop", "price": 1000, "stock": 5}],
        [{"id": 7, "product": "Mouse", "quantity": 1, "total": 20}],
    ]
    page = client.get("/").text
    assert "Laptop" in page and "Mouse" in page


@patch("app.requests.post")
def test_place_order(post, client):
    post.return_value = Mock(ok=True)
    response = client.post("/order", data={"product_id": 1, "quantity": 2})
    assert post.call_args.kwargs["json"] == {"product_id": 1, "quantity": 2}
    assert response.status_code == 302 and "Order+placed" in response.location


@patch("app.requests.post")
def test_failed_order_shows_reason(post, client):
    post.return_value = Mock(ok=False, json=lambda: {"error": "Not enough stock"})
    response = client.post("/order", data={"product_id": 1, "quantity": 99})
    assert "Not+enough+stock" in response.location


@patch("app.requests.get", side_effect=requests.ConnectionError)
def test_backend_down(get, client):
    assert client.get("/").status_code == 503
