"""Frontend service: the web page. It holds no data and calls the other two services."""
import os

import requests
from flask import Flask, jsonify, redirect, render_template, request, url_for
from prometheus_flask_exporter import PrometheusMetrics

PRODUCTS_URL = os.getenv("PRODUCTS_URL", "http://products:5000")
ORDERS_URL = os.getenv("ORDERS_URL", "http://orders:5000")

app = Flask(__name__)
metrics = PrometheusMetrics(app, group_by="url_rule")


@app.errorhandler(requests.RequestException)
def backend_down(error):
    return "A backend service is unavailable, please try again.", 503


def fetch(url):
    reply = requests.get(url, timeout=5)
    reply.raise_for_status()
    return reply.json()


@app.get("/health")
@metrics.do_not_track()
def health():
    return jsonify(status="ok")


@app.get("/")
def index():
    return render_template("index.html",
                           products=fetch(f"{PRODUCTS_URL}/products"),
                           orders=fetch(f"{ORDERS_URL}/orders"),
                           message=request.args.get("message"),
                           version=os.getenv("APP_VERSION", "dev"))


@app.post("/order")
def place_order():
    order = {"product_id": request.form.get("product_id", type=int),
             "quantity": request.form.get("quantity", type=int)}
    reply = requests.post(f"{ORDERS_URL}/orders", json=order, timeout=10)
    message = "Order placed" if reply.ok else reply.json()["error"]
    return redirect(url_for("index", message=message))
