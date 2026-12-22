
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///food_delivery.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# Order Model
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer = db.Column(db.String(100), nullable=False)
    food = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), default="Pending")

    def to_dict(self):
        return {
            "id": self.id,
            "customer": self.customer,
            "food": self.food,
            "price": self.price,
            "status": self.status
        }


# Create database
with app.app_context():
    db.create_all()


# Home route
@app.route("/")
def home():
    return jsonify({"message": "Food Delivery Tracker Database API"})


# Add order
@app.route("/orders", methods=["POST"])
def add_order():
    data = request.get_json()

    if not data or not all(
        key in data for key in ["customer", "food", "price"]
    ):
        return jsonify({"error": "Missing order details"}), 400

    new_order = Order(
        customer=data["customer"],
        food=data["food"],
        price=data["price"]
    )

    db.session.add(new_order)
    db.session.commit()

    return jsonify({
        "message": "Order added successfully",
        "order": new_order.to_dict()
    }), 201


# Get all orders
@app.route("/orders", methods=["GET"])
def get_orders():
    orders = Order.query.all()
    return jsonify([order.to_dict() for order in orders])


# Update order
@app.route("/orders/<int:order_id>", methods=["PUT"])
def update_order(order_id):
    order = db.session.get(Order, order_id)

    if order is None:
        return jsonify({"error": "Order not found"}), 404

    data = request.get_json()

    if not data or "status" not in data:
        return jsonify({"error": "Status is required"}), 400

    order.status = data["status"]
    db.session.commit()

    return jsonify({
        "message": "Order updated successfully",
        "order": order.to_dict()
    })


# Delete order
@app.route("/orders/<int:order_id>", methods=["DELETE"])
def delete_order(order_id):
    order = db.session.get(Order, order_id)

    if order is None:
        return jsonify({"error": "Order not found"}), 404

    db.session.delete(order)
    db.session.commit()

    return jsonify({"message": "Order deleted successfully"})


if __name__ == "__main__":
    app.run(debug=True)
