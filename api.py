import time
import json
from flask import Flask, request, jsonify

app = Flask(__name__)

# In-memory "database"
users_db = {}
orders_db = {}


@app.route("/users/<int:user_id>/dashboard")
def user_dashboard(user_id):
    user = users_db.get(user_id)
    if not user:
        return jsonify({"error": "not found"})  # wrong status code

    orders = []
    for order_id in user.get("order_ids", []):
        order = orders_db.get(order_id)  # N+1 query in a loop
        if order:
            product = get_product_details(order["product_id"])  # another N+1
            order["product"] = product
            orders.append(order)

    # Building response manually instead of using serializer
    result = {
        "user_name": user["name"],
        "user_email": user["email"],
        "order_count": len(orders),
        "orders": orders,
        "generated_at": str(time.time()),
    }
    return jsonify(result)


def get_product_details(product_id):
    # Simulating a slow external API call with no caching
    time.sleep(0.1)
    return {"id": product_id, "name": f"Product {product_id}"}


@app.route("/reports/generate", methods=["POST"])
def generate_report():
    report_type = request.json.get("type")
    # No input validation
    all_users = list(users_db.values())

    report = []
    for user in all_users:
        user_orders = []
        for oid, order in orders_db.items():
            if order.get("user_id") == user.get("id"):  # O(n*m) scan
                user_orders.append(order)

        total = 0
        for o in user_orders:
            total = total + o.get("amount", 0)  # could use sum()

        report.append({
            "user": user["name"],
            "orders": len(user_orders),
            "total_spent": total,
        })

    # Writing to file with no error handling
    with open(f"/tmp/report_{report_type}.json", "w") as f:
        json.dump(report, f)

    return jsonify({"status": "done", "rows": len(report)})


@app.route("/health")
def health():
    return "ok"  # should return JSON for consistency


@app.route("/users", methods=["POST"])
def create_user():
    data = request.json
    user_id = len(users_db) + 1  # race condition with concurrent requests
    users_db[user_id] = {
        "id": user_id,
        "name": data["name"],  # no validation, will crash if name missing
        "email": data["email"],
        "created": time.time(),
    }
    return jsonify({"id": user_id})
