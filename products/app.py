"""Products service: owns the catalogue and its stock."""
import os

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite://")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
db = SQLAlchemy(app)
metrics = PrometheusMetrics(app, group_by="url_rule")


class Product(db.Model):
    __tablename__ = "products"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    stock = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "price": self.price, "stock": self.stock}


@app.get("/health")
@metrics.do_not_track()
def health():
    return jsonify(status="ok")


@app.get("/products")
def list_products():
    return jsonify([p.to_dict() for p in Product.query.order_by(Product.id)])


@app.post("/products/<int:product_id>/reserve")
def reserve(product_id):
    """Take `quantity` items out of stock, or refuse if there are not enough."""
    quantity = (request.get_json(silent=True) or {}).get("quantity")
    if type(quantity) is not int or quantity < 1:
        return jsonify(error="Quantity must be a positive number"), 400

    # The row lock stops two simultaneous orders from selling the same item.
    product = db.session.get(Product, product_id, with_for_update=True)
    if product is None:
        return jsonify(error="Product not found"), 404
    if product.stock < quantity:
        return jsonify(error="Not enough stock"), 409

    product.stock -= quantity
    db.session.commit()
    return jsonify(product.to_dict())
