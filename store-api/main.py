import os
from contextlib import asynccontextmanager
from typing import Annotated

import httpx

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from db import connect, initialize_database


load_dotenv()

FULFILLMENT_URL = os.getenv("FULFILLMENT_API_URL")


PRODUCTS = [
    {
        "id": 1,
        "name": "iPhone 17",
        "price": 1099.99
    },
    {
        "id": 2,
        "name": "MacBook Air",
        "price": 1499.99
    },
    {
        "id": 3,
        "name": "Samsung Galaxy S26",
        "price": 999.99
    },
    {
        "id": 4,
        "name": "Sony WH-1000XM6",
        "price": 499.99
    },
    {
        "id": 5,
        "name": "iPad Air",
        "price": 799.99
    }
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
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


class OrderRequest(BaseModel):
    customer_name: Annotated[str, Field(min_length=1)]
    product_id: int
    quantity: Annotated[int, Field(gt=0, le=100)]


async def send_to_fulfillment(order_id: int):
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                f"{FULFILLMENT_URL}/fulfill/{order_id}"
            )
            response.raise_for_status()

    except Exception as error:
        print(f"Fulfillment handoff failed: {error}")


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
def create_order(
    order: OrderRequest,
    background_tasks: BackgroundTasks
):
    product = next(
        (p for p in PRODUCTS if p["id"] == order.product_id),
        None
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    total = round(product["price"] * order.quantity, 2)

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
                order.customer_name,
                product["name"],
                order.quantity,
                product["price"],
                total,
                "Pending"
            )
        )

        order_id = cursor.lastrowid

    background_tasks.add_task(
        send_to_fulfillment,
        order_id
    )

    return {
        "message": "Order placed successfully",
        "order_id": order_id,
        "customer_name": order.customer_name,
        "product": product["name"],
        "quantity": order.quantity,
        "total": total,
        "status": "Pending"
    }


@app.get("/orders")
def get_orders():
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM orders ORDER BY id DESC"
        ).fetchall()

    return [dict(row) for row in rows]


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM orders WHERE id = ?",
            (order_id,)
        ).fetchone()

    if not row:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return dict(row)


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
                product_name,
                SUM(quantity) AS units_sold,
                SUM(total) AS revenue
            FROM orders
            WHERE status = 'Fulfilled'
            GROUP BY product_name
            ORDER BY units_sold DESC
        """).fetchall()

    return {
        "total_orders": summary["total_orders"],
        "revenue": round(summary["revenue"], 2),
        "items_sold": summary["items_sold"],
        "products": [dict(row) for row in products]
    }