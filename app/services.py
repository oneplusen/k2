from decimal import Decimal

from app.extensions import db
from app.models import Client, Order, OrderItem, Product
from app.schemas import OrderCreate


class NotFoundError(Exception):
    def __init__(self, resource: str, resource_id: int):
        self.resource = resource
        self.resource_id = resource_id
        super().__init__(f"{resource} with id {resource_id} not found")


class BusinessRuleError(Exception):
    pass


def create_client(name: str, email: str | None = None) -> Client:
    client = Client(name=name, email=email)
    db.session.add(client)
    db.session.commit()
    return client


def create_product(name: str, price: Decimal, description: str | None = None) -> Product:
    product = Product(name=name, price=price, description=description)
    db.session.add(product)
    db.session.commit()
    return product


def create_order(data: OrderCreate) -> Order:
    client = db.session.get(Client, data.client_id)
    if client is None:
        raise NotFoundError("Client", data.client_id)

    order = Order(client_id=data.client_id, total_amount=Decimal("0"))
    db.session.add(order)
    db.session.flush()

    total = Decimal("0")
    for item_data in data.items:
        product = db.session.get(Product, item_data.product_id)
        if product is None:
            raise NotFoundError("Product", item_data.product_id)

        unit_price = Decimal(str(product.price))
        line_total = unit_price * item_data.quantity
        total += line_total

        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=item_data.quantity,
            unit_price=unit_price,
        )
        db.session.add(order_item)

    order.total_amount = total
    db.session.commit()
    db.session.refresh(order)
    return order


def get_orders_by_client(client_id: int) -> list[Order]:
    client = db.session.get(Client, client_id)
    if client is None:
        raise NotFoundError("Client", client_id)

    return (
        Order.query.filter_by(client_id=client_id)
        .order_by(Order.created_at.desc())
        .all()
    )
