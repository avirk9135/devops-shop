"""Orders service: records orders after reserving stock from the products service."""
import os

import requests
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from prometheus_flask_exporter import PrometheusMetrics

PRODUCTS_URL = os.getenv("PRODUCTS_URL", "http://products:5000")

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite://")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
db = SQLAlchemy(app)
metrics = PrometheusMetrics(app, group_by="url_rule")


class Order(db.Model):
    __tablename__ = "orders"
    id = db.Column(db.Integer, primary_key=True)
    product = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {"id": self.id, "product": self.product,
                "quantity": self.quantity, "total": self.total}


@app.get("/health")
@metrics.do_not_track()
def health():
    return jsonify(status="ok")


@app.get("/orders")
def list_orders():
    """The ten most recent orders, newest first."""
    return jsonify([o.to_dict() for o in Order.query.order_by(Order.id.desc()).limit(10)])


@app.post("/orders")
def create_order():
    data = request.get_json(silent=True) or {}
    product_id, quantity = data.get("product_id"), data.get("quantity")
    if type(product_id) is not int:
        return jsonify(error="product_id must be a number"), 400

    try:
        reply = requests.post(f"{PRODUCTS_URL}/products/{product_id}/reserve",
                              json={"quantity": quantity}, timeout=5)
    except requests.RequestException:
        return jsonify(error="Products service unavailable"), 503
    if not reply.ok:
        return reply.content, reply.status_code, {"Content-Type": "application/json"}

    product = reply.json()
    order = Order(product=product["name"], quantity=quantity, total=product["price"] * quantity)
    db.session.add(order)
    db.session.commit()
    return jsonify(order.to_dict()), 201
