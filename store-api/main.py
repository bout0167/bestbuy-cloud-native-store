
import os
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from db import connect, initialize_database


load_dotenv()


PRODUCTS = [
    {"id": 1, "name": "iPhone 17", "price": 1099.99},
    {"id": 2, "name": "MacBook Air", "price": 1499.99},
    {"id": 3, "name": "Samsung Galaxy S26", "price": 999.99},
    {"id": 4, "name": "Sony WH-1000XM6", "price": 499.99},
    {"id": 5, "name": "iPad Air", "price": 799.99}
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="Best Buy Store API",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


class OrderItem(BaseModel):
    product_id: int
    quantity: Annotated[int, Field(gt=0, le=100)]


class OrderRequest(BaseModel):
    customer_name: Annotated[str, Field(min_length=1, max_length=100)]
    items: Annotated[list[OrderItem], Field(min_length=1)]


@app.get("/")
def home():
    return {"message": "Best Buy Store API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/products")
def get_products():
    return PRODUCTS


@app.post("/orders", status_code=201)
def create_order(order: OrderRequest):

    prepared_items = []
    total = 0
    total_quantity = 0

    for item in order.items:

        product = next(
            (p for p in PRODUCTS if p["id"] == item.product_id),
            None
        )

        if not product:
            raise HTTPException(
                status_code=404,
                detail=f"Product {item.product_id} not found"
            )

        subtotal = round(product["price"] * item.quantity, 2)

        prepared_items.append({
            "product_id": product["id"],
            "product_name": product["name"],
            "quantity": item.quantity,
            "unit_price": product["price"],
            "subtotal": subtotal
        })

        total += subtotal
        total_quantity += item.quantity

    total = round(total, 2)

    first_product = (
        prepared_items[0]["product_name"]
        if len(prepared_items) == 1
        else "Multiple products"
    )

    with connect() as connection:

        cursor = connection.execute(
            """
            INSERT INTO orders (
                customer_name,
                product_name,
                quantity,
                unit_price,
                total,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                order.customer_name.strip(),
                first_product,
                total_quantity,
                round(total / total_quantity, 2),
                total,
                "Pending"
            )
        )

        order_id = cursor.lastrowid

        for item in prepared_items:
            connection.execute(
                """
                INSERT INTO order_items (
                    order_id,
                    product_id,
                    product_name,
                    quantity,
                    unit_price,
                    subtotal
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    item["product_id"],
                    item["product_name"],
                    item["quantity"],
                    item["unit_price"],
                    item["subtotal"]
                )
            )

    return {
        "message": "Order placed successfully",
        "order_id": order_id,
        "customer_name": order.customer_name,
        "items": prepared_items,
        "total": total,
        "status": "Pending"
    }


@app.get("/orders")
def get_orders():

    with connect() as connection:

        orders = connection.execute(
            "SELECT * FROM orders ORDER BY id DESC"
        ).fetchall()

        result = []

        for order in orders:

            items = connection.execute(
                """
                SELECT * FROM order_items
                WHERE order_id = ?
                """,
                (order["id"],)
            ).fetchall()

            order_data = dict(order)
            order_data["items"] = [dict(item) for item in items]

            result.append(order_data)

    return result


@app.get("/orders/{order_id}")
def get_order(order_id: int):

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

        items = connection.execute(
            """
            SELECT * FROM order_items
            WHERE order_id = ?
            """,
            (order_id,)
        ).fetchall()

    result = dict(order)
    result["items"] = [dict(item) for item in items]

    return result


@app.get("/analytics")
def get_analytics():

    with connect() as connection:

        summary = connection.execute("""
            SELECT
                COUNT(*) AS total_orders,
                COALESCE(SUM(total), 0) AS revenue,
                COALESCE(SUM(quantity), 0) AS items_sold
            FROM orders
            WHERE status = 'Fulfilled'
        """).fetchone()

        products = connection.execute("""
            SELECT
                oi.product_name,
                SUM(oi.quantity) AS units_sold,
                SUM(oi.subtotal) AS revenue
            FROM order_items oi
            JOIN orders o ON oi.order_id = o.id
            WHERE o.status = 'Fulfilled'
            GROUP BY oi.product_name
            ORDER BY units_sold DESC
        """).fetchall()

    return {
        "total_orders": summary["total_orders"],
        "revenue": round(summary["revenue"], 2),
        "items_sold": summary["items_sold"],
        "products": [dict(row) for row in products]
    }
