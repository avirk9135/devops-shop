import pytest

from app import Product, app, db


@pytest.fixture
def client():
    with app.app_context():
        db.drop_all()
        db.create_all()
        db.session.add(Product(id=1, name="Laptop", price=1000, stock=5))
        db.session.commit()
    return app.test_client()


def test_health(client):
    assert client.get("/health").status_code == 200


def test_list_products(client):
    assert client.get("/products").json == [
        {"id": 1, "name": "Laptop", "price": 1000, "stock": 5}
    ]


def test_reserve_reduces_stock(client):
    assert client.post("/products/1/reserve", json={"quantity": 2}).json["stock"] == 3
    assert client.get("/products").json[0]["stock"] == 3


@pytest.mark.parametrize(
    "product_id, quantity, status",
    [(1, 6, 409), (99, 1, 404), (1, 0, 400), (1, -1, 400), (1, "two", 400)],
)
def test_reserve_rejects_bad_requests(client, product_id, quantity, status):
    response = client.post(f"/products/{product_id}/reserve", json={"quantity": quantity})
    assert response.status_code == status
    assert client.get("/products").json[0]["stock"] == 5
