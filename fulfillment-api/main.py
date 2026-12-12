from fastapi import FastAPI, HTTPException

from db import connect


app = FastAPI(title="Best Buy Fulfillment API")


@app.get("/")
def home():
    return {
        "message": "Best Buy Fulfillment API is running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/fulfill/{order_id}")
def fulfill_order(order_id: int):

    with connect() as connection:

        order = connection.execute(
            "SELECT * FROM orders WHERE id = ?",
            (order_id,)
        ).fetchone()

        if not order:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        if order["status"] == "Fulfilled":
            return {
                "message": "Order already fulfilled",
                "order_id": order_id
            }

        connection.execute(
            """
            UPDATE orders
            SET status = 'Fulfilled'
            WHERE id = ?
            """,
            (order_id,)
        )

    return {
        "message": "Order fulfilled successfully",
        "order_id": order_id,
        "status": "Fulfilled"
    }