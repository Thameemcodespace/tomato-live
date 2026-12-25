
import math
import uuid
from fastapi import HTTPException

from database import get_connection


def calculate_distance(lat1, lon1, lat2, lon2):
    radius = 6371

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )

    return 2 * radius * math.asin(math.sqrt(a))


def dispatch_order(order_id):
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        order = connection.execute(
            "SELECT * FROM orders WHERE id = ?",
            (order_id,)
        ).fetchone()

        if not order:
            raise HTTPException(404, "Order not found")

        if order["status"] != "READY":
            raise HTTPException(
                400,
                "Order must be READY before dispatch"
            )

        riders = connection.execute("""
            SELECT * FROM riders
            WHERE current_load < capacity
        """).fetchall()

        if not riders:
            raise HTTPException(
                404,
                "No available rider"
            )

        nearest_rider = min(
            riders,
            key=lambda rider: calculate_distance(
                order["restaurant_lat"],
                order["restaurant_lon"],
                rider["latitude"],
                rider["longitude"]
            )
        )

        rider_id = nearest_rider["id"]

        # Atomic capacity reservation
        result = connection.execute("""
            UPDATE riders
            SET current_load = current_load + 1
            WHERE id = ?
            AND current_load < capacity
        """, (rider_id,))

        if result.rowcount != 1:
            raise HTTPException(
                409,
                "Rider capacity is full"
            )

        connection.execute("""
            UPDATE orders
            SET rider_id = ?, status = 'ASSIGNED'
            WHERE id = ? AND status = 'READY'
        """, (rider_id, order_id))

        connection.commit()

        distance = calculate_distance(
            order["restaurant_lat"],
            order["restaurant_lon"],
            nearest_rider["latitude"],
            nearest_rider["longitude"]
        )

        eta_minutes = round((distance / 25) * 60)

        return {
            "message": "Rider assigned successfully",
            "order_id": order_id,
            "rider_id": rider_id,
            "distance_km": round(distance, 2),
            "estimated_time_minutes": eta_minutes
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
