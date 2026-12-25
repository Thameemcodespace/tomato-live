
from database import get_connection
from dispatch import calculate_distance
from fastapi import HTTPException


def get_order_tracking(order_id):
    connection = get_connection()

    try:
        order = connection.execute(
            "SELECT * FROM orders WHERE id = ?",
            (order_id,)
        ).fetchone()

        if not order:
            raise HTTPException(404, "Order not found")

        result = {
            "order_id": order["id"],
            "status": order["status"],
            "customer_location": {
                "latitude": order["customer_lat"],
                "longitude": order["customer_lon"]
            },
            "rider": None,
            "distance_km": None,
            "estimated_time_minutes": None
        }

        if order["rider_id"]:
            rider = connection.execute(
                "SELECT * FROM riders WHERE id = ?",
                (order["rider_id"],)
            ).fetchone()

            if rider:
                distance = calculate_distance(
                    rider["latitude"],
                    rider["longitude"],
                    order["customer_lat"],
                    order["customer_lon"]
                )

                result["rider"] = {
                    "rider_id": rider["id"],
                    "name": rider["name"],
                    "latitude": rider["latitude"],
                    "longitude": rider["longitude"]
                }

                result["distance_km"] = round(distance, 2)

                result["estimated_time_minutes"] = round(
                    (distance / 25) * 60
                )

        return result

    finally:
        connection.close()
