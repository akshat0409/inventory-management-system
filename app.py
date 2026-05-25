from flask import Flask, request, jsonify, render_template
import json
from datetime import datetime

app = Flask(__name__)

FILE = "data.json"
def load_data():
    try:
        with open(FILE, "r") as f:
            return json.load(f)
    except:
        return []


def save_data(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=4)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/add", methods=["POST"])
def add_product():
    data = load_data()
    new_product = request.json

    required_fields = ["id", "name", "qty", "category"]

    for field in required_fields:
        if field not in new_product:
            return jsonify({"error": f"{field} is required"}), 400

    for product in data:
        if product["id"] == new_product["id"]:
            return jsonify({"error": "Product ID already exists"}), 400

    new_product["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    data.append(new_product)
    save_data(data)

    return jsonify({
        "message": "Product added successfully",
        "product": new_product
    }), 201

@app.route("/products", methods=["GET"])
def get_products():
    return jsonify(load_data())


@app.route("/search/<string:name>", methods=["GET"])
def search_product(name):
    data = load_data()

    result = []

    for product in data:
        if name.lower() in product["name"].lower():
            result.append(product)

    return jsonify(result)

@app.route("/sell", methods=["POST"])
def sell_product():
    data = load_data()
    req = request.json

    if "id" not in req or "qty" not in req:
        return jsonify({"error": "id and qty are required"}), 400

    for product in data:
        if product["id"] == req["id"]:

            if product["qty"] < req["qty"]:
                return jsonify({"error": "Not enough stock available"}), 400

            product["qty"] -= req["qty"]

            save_data(data)

            return jsonify({
                "message": "Product sold successfully",
                "remaining_qty": product["qty"]
            })

    return jsonify({"error": "Product not found"}), 404

@app.route("/update/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    data = load_data()
    req = request.json

    for product in data:
        if product["id"] == product_id:

            product["name"] = req.get("name", product["name"])
            product["qty"] = req.get("qty", product["qty"])
            product["category"] = req.get("category", product["category"])

            save_data(data)

            return jsonify({
                "message": "Product updated successfully",
                "updated_product": product
            })

    return jsonify({"error": "Product not found"}), 404


@app.route("/delete/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    data = load_data()

    new_data = []

    deleted = False

    for product in data:
        if product["id"] != product_id:
            new_data.append(product)
        else:
            deleted = True

    if not deleted:
        return jsonify({"error": "Product not found"}), 404

    save_data(new_data)

    return jsonify({"message": "Product deleted successfully"})


@app.route("/low-stock", methods=["GET"])
def low_stock_products():
    data = load_data()

    low_stock = []

    for product in data:
        if product["qty"] <= 5:
            low_stock.append(product)

    return jsonify(low_stock)

@app.route("/stats", methods=["GET"])
def inventory_stats():
    data = load_data()

    total_products = len(data)

    total_quantity = 0

    low_stock_count = 0

    for product in data:
        total_quantity += product["qty"]

        if product["qty"] <= 5:
            low_stock_count += 1

    return jsonify({
        "total_products": total_products,
        "total_quantity": total_quantity,
        "low_stock_products": low_stock_count
    })

@app.route("/product/<int:product_id>", methods=["GET"])
def get_single_product(product_id):
    data = load_data()

    for product in data:
        if product["id"] == product_id:
            return jsonify(product)

    return jsonify({"error": "Product not found"}), 404

# =========================
# Run Flask App
# =========================
if __name__ == "__main__":
    app.run(debug=True)
