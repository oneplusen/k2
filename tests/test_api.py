import pytest

from app import create_app
from app.config import Config
from app.extensions import db


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


@pytest.fixture
def app():
    app = create_app(TestConfig)
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_data(client):
    client_resp = client.post("/api/clients", json={"name": "ACME Corp", "email": "acme@example.com"})
    product_a = client.post("/api/products", json={"name": "Widget", "price": "100.00"})
    product_b = client.post("/api/products", json={"name": "Gadget", "price": "250.50"})
    return {
        "client_id": client_resp.get_json()["id"],
        "product_a_id": product_a.get_json()["id"],
        "product_b_id": product_b.get_json()["id"],
    }


def test_create_client(client):
    response = client.post("/api/clients", json={"name": "Test Client"})
    assert response.status_code == 201
    data = response.get_json()
    assert data["name"] == "Test Client"
    assert data["id"] is not None


def test_create_client_validation(client):
    response = client.post("/api/clients", json={"name": ""})
    assert response.status_code == 422


def test_create_product(client):
    response = client.post("/api/products", json={"name": "Item", "price": "99.99"})
    assert response.status_code == 201
    assert response.get_json()["price"] == 99.99


def test_create_product_invalid_price(client):
    response = client.post("/api/products", json={"name": "Item", "price": "-1"})
    assert response.status_code == 422


def test_create_order(client, sample_data):
    response = client.post(
        "/api/orders",
        json={
            "client_id": sample_data["client_id"],
            "items": [
                {"product_id": sample_data["product_a_id"], "quantity": 2},
                {"product_id": sample_data["product_b_id"], "quantity": 1},
            ],
        },
    )
    assert response.status_code == 201
    data = response.get_json()
    assert data["total_amount"] == 450.5
    assert len(data["items"]) == 2


def test_create_order_without_client(client, sample_data):
    response = client.post(
        "/api/orders",
        json={
            "client_id": 9999,
            "items": [{"product_id": sample_data["product_a_id"], "quantity": 1}],
        },
    )
    assert response.status_code == 404


def test_create_order_without_items(client, sample_data):
    response = client.post(
        "/api/orders",
        json={"client_id": sample_data["client_id"], "items": []},
    )
    assert response.status_code == 422


def test_create_order_unknown_product(client, sample_data):
    response = client.post(
        "/api/orders",
        json={
            "client_id": sample_data["client_id"],
            "items": [{"product_id": 9999, "quantity": 1}],
        },
    )
    assert response.status_code == 404


def test_list_orders_by_client(client, sample_data):
    client.post(
        "/api/orders",
        json={
            "client_id": sample_data["client_id"],
            "items": [{"product_id": sample_data["product_a_id"], "quantity": 3}],
        },
    )

    response = client.get(f"/api/clients/{sample_data['client_id']}/orders")
    assert response.status_code == 200
    orders = response.get_json()
    assert len(orders) == 1
    assert orders[0]["total_amount"] == 300.0


def test_list_orders_unknown_client(client):
    response = client.get("/api/clients/9999/orders")
    assert response.status_code == 404
