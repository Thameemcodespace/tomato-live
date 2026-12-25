
import uuid

from fastapi import FastAPI, HTTPException

from database import get_connection, init_db
from schemas import (
    OrderCreate,
    RiderCreate,
    LocationUpdate,
    OrderStatusUpdate
)
from models import ALLOWED_TRANSITIONS, ORDER_STATUSES
from dispatch import dispatch_order
from tracking import get_order_tracking


app = FastAPI(
    title="Tomato Live API",
    description="Food order dispatch and rider tracking backend",
    version="1.0.0"
)

init_db()


@app.get("/")
def home():
    return {"message": "Welcome to Tomato Live API"}


@app.get("/health")
def health():
    return {"status": "healthy"}


# Register a rider
@app.post("/api/riders")
def register_rider(data: RiderCreate):
    rider_id = str(uuid.uuid4())

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO riders
            (id, name, latitude, longitude, capacity)
            VALUES (?, ?, ?, ?, ?)
        """, (
            rider_id,
            data.name,
            data.latitude,
            data.longitude,
            data.capacity
        ))

        connection.commit()

        return {
            "message": "Rider registered successfully",
            "rider_id": rider_id,
            "name": data.name,
            "capacity": data.capacity
        }

    finally:
        connection.close()


# Update rider location
@app.patch("/api/riders/{rider_id}/location")
def update_rider_location(
    rider_id: str,
    data: LocationUpdate
):
    connection = get_connection()

    try:
        result = connection.execute("""
            UPDATE riders
            SET latitude = ?, longitude = ?
            WHERE id = ?
        """, (
            data.latitude,
            data.longitude,
            rider_id
        ))

        connection.commit()

        if result.rowcount == 0:
            raise HTTPException(404, "Rider not found")

        return {"message": "Rider location updated"}

    finally:
        connection.close()


# Create an order with customer location
@app.post("/api/orders")
def create_order(data: OrderCreate):
    order_id = str(uuid.uuid4())

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO orders (
                id, customer_id, restaurant_id, total,
                restaurant_lat, restaurant_lon,
                customer_lat, customer_lon, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'PLACED')
        """, (
            order_id,
            data.customer_id,
            data.restaurant_id,
            data.total,
            data.restaurant_lat,
            data.restaurant_lon,
            data.customer_lat,
            data.customer_lon
        ))

        connection.commit()

        return {
            "message": "Order created successfully",
            "order_id": order_id,
            "status": "PLACED"
        }

    finally:
        connection.close()


# Get order details
@app.get("/api/orders/{order_id}")
def get_order(order_id: str):
    connection = get_connection()

    try:
        order = connection.execute(
            "SELECT * FROM orders WHERE id = ?",
            (order_id,)
        ).fetchone()

        if not order:
            raise HTTPException(404, "Order not found")

        return dict(order)

    finally:
        connection.close()


# Update order status
@app.post("/api/orders/{order_id}/status")
def update_order_status(
    order_id: str,
    data: OrderStatusUpdate
):
    if data.status not in ORDER_STATUSES:
        raise HTTPException(400, "Invalid order status")

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        order = connection.execute(
            "SELECT * FROM orders WHERE id = ?",
            (order_id,)
        ).fetchone()

        if not order:
            raise HTTPException(404, "Order not found")

        old_status = order["status"]

        if data.status not in ALLOWED_TRANSITIONS[old_status]:
            raise HTTPException(
                400,
                f"Cannot change {old_status} to {data.status}"
            )

        # Release rider capacity after delivery or cancellation
        if data.status in ["DELIVERED", "CANCELLED"]:
            if order["rider_id"]:
                connection.execute("""
                    UPDATE riders
                    SET current_load = current_load - 1
                    WHERE id = ? AND current_load > 0
                """, (order["rider_id"],))

        connection.execute("""
            UPDATE orders
            SET status = ?
            WHERE id = ?
        """, (data.status, order_id))

        connection.commit()

        return {
            "message": "Order status updated",
            "order_id": order_id,
            "status": data.status
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# Automatically assign nearest available rider
@app.post("/api/orders/{order_id}/dispatch")
def dispatch(order_id: str):
    return dispatch_order(order_id)


# Customer tracking
@app.get("/api/orders/{order_id}/tracking")
def track_order(order_id: str):
    return get_order_tracking(order_id)
