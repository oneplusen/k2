from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from app.schemas import ClientCreate, OrderCreate, ProductCreate
from app.services import (
    BusinessRuleError,
    NotFoundError,
    create_client,
    create_order,
    create_product,
    get_orders_by_client,
)

api = Blueprint("api", __name__, url_prefix="/api")


def _parse_body(model_class):
    try:
        return model_class.model_validate(request.get_json(force=True))
    except ValidationError as exc:
        raise exc


@api.errorhandler(ValidationError)
def handle_validation_error(exc: ValidationError):
    return jsonify({"error": "Validation failed", "details": exc.errors()}), 422


@api.errorhandler(NotFoundError)
def handle_not_found(exc: NotFoundError):
    return jsonify({"error": str(exc)}), 404


@api.errorhandler(BusinessRuleError)
def handle_business_rule(exc: BusinessRuleError):
    return jsonify({"error": str(exc)}), 400


@api.route("/clients", methods=["POST"])
def post_client():
    data = _parse_body(ClientCreate)
    client = create_client(name=data.name, email=data.email)
    return jsonify(client.to_dict()), 201


@api.route("/clients", methods=["GET"])
def list_clients():
    from app.models import Client

    clients = Client.query.order_by(Client.created_at.desc()).all()
    return jsonify([client.to_dict() for client in clients])


@api.route("/products", methods=["POST"])
def post_product():
    data = _parse_body(ProductCreate)
    product = create_product(
        name=data.name,
        price=data.price,
        description=data.description,
    )
    return jsonify(product.to_dict()), 201


@api.route("/products", methods=["GET"])
def list_products():
    from app.models import Product

    products = Product.query.order_by(Product.created_at.desc()).all()
    return jsonify([product.to_dict() for product in products])


@api.route("/orders", methods=["POST"])
def post_order():
    data = _parse_body(OrderCreate)
    order = create_order(data)
    return jsonify(order.to_dict()), 201


@api.route("/clients/<int:client_id>/orders", methods=["GET"])
def list_client_orders(client_id: int):
    orders = get_orders_by_client(client_id)
    return jsonify([order.to_dict() for order in orders])
