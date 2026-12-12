
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from events import publish_event

from db import (
    create_order,
    get_all_orders,
    get_order,
    update_order,
    get_analytics_records,
)


PRODUCTS = [
    {"id": 1, "name": "iPhone 17", "price": 1099.99},
    {"id": 2, "name": "MacBook Air", "price": 1499.99},
    {"id": 3, "name": "Samsung Galaxy S26", "price": 999.99},
    {"id": 4, "name": "Sony WH-1000XM6", "price": 499.99},
    {"id": 5, "name": "iPad Air", "price": 799.99},
]


class OrderItemRequest(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class OrderRequest(BaseModel):
    customer_name: str = Field(min_length=1)
    items: List[OrderItemRequest]


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Best Buy Store API started with Cosmos DB")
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
        "http://localhost:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Best Buy Store API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/products")
def get_products():
    return PRODUCTS


@app.post("/orders")
def create_new_order(request: OrderRequest):
    if not request.items:
        raise HTTPException(
            status_code=400,
            detail="An order must contain at least one item"
        )

    order_items = []
    total = 0
    total_quantity = 0

    for requested_item in request.items:
        product = next(
            (
                p for p in PRODUCTS
                if p["id"] == requested_item.product_id
            ),
            None
        )

        if not product:
            raise HTTPException(
                status_code=404,
                detail=f"Product {requested_item.product_id} not found"
            )

        subtotal = round(
            product["price"] * requested_item.quantity,
            2
        )

        order_items.append({
            "product_id": product["id"],
            "product_name": product["name"],
            "quantity": requested_item.quantity,
            "unit_price": product["price"],
            "subtotal": subtotal,
        })

        total += subtotal
        total_quantity += requested_item.quantity

    total = round(total, 2)

    order_id = str(__import__("uuid").uuid4())

    order = {
        "id": order_id,
        "customer_name": request.customer_name,
        "product_name": (
            order_items[0]["product_name"]
            if len(order_items) == 1
            else "Multiple products"
        ),
        "quantity": total_quantity,
        "unit_price": round(total / total_quantity, 2),
        "total": total,
        "status": "Pending",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "items": order_items,
    }

    try:
        create_order(order)
        event = {
            "eventType": "OrderCreated",
            "orderId": order_id,
            "eventTime": datetime.now(timezone.utc).isoformat(),
            "total": total,
            "items": order_items,
        }
    except Exception as error:
        print(f"Cosmos DB order creation failed: {error}")
        raise HTTPException(
            status_code=500,
            detail="Could not save order"
        )

    try:
        publish_event(event)
        print(f"OrderCreated event published: {order_id}")
    except Exception as error:
        # The order is already saved. Do not pretend checkout failed.
        print(f"WARNING: Could not publish OrderCreated event: {error}")

    # Keep the response format compatible with the existing frontend.
    return {
        **order,
        "order_items": order_items,
    }


@app.get("/orders")
def list_orders():
    try:
        orders = get_all_orders()

        return [
            {
                **order,
                "order_items": order.get("items", []),
            }
            for order in orders
        ]

    except Exception as error:
        print(f"Cosmos DB order retrieval failed: {error}")
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve orders"
        )


@app.get("/orders/{order_id}")
def get_single_order(order_id: str):
    try:
        order = get_order(order_id)

        if not order:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        return {
            **order,
            "order_items": order.get("items", []),
        }

    except HTTPException:
        raise

    except Exception as error:
        print(f"Cosmos DB order retrieval failed: {error}")
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve order"
        )



@app.get("/analytics")
def get_analytics():
    try:
        records = get_analytics_records()

        orders_created = 0
        fulfilled_orders = 0
        revenue = 0
        items_sold = 0
        product_totals = {}

        for record in records:

            record_type = record.get("recordType")

            if record_type == "OrderSummary":
                orders_created += record.get("orders_created", 0)
                revenue += record.get("revenue", 0)

            elif record_type == "FulfillmentSummary":
                fulfilled_orders += record.get(
                    "orders_fulfilled", 0
                )

            elif record_type == "ProductSummary":
                quantity = record.get("quantity_sold", 0)
                items_sold += quantity

                product_id = record.get("product_id")
                product_name = record.get("product_name")

                if product_id not in product_totals:
                    product_totals[product_id] = {
                        "product_id": product_id,
                        "product_name": product_name,
                        "quantity_sold": 0,
                        "revenue": 0,
                    }

                product_totals[product_id]["quantity_sold"] += quantity

                product_totals[product_id]["revenue"] += (
                    record.get("product_revenue", 0)
                )

        return {
            "orders_created": orders_created,
            "fulfilled_orders": fulfilled_orders,
            "revenue": round(revenue, 2),
            "items_sold": items_sold,
            "product_performance": list(product_totals.values()),
        }

    except Exception as error:
        print(f"Analytics retrieval failed: {error}")
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve analytics"
        )
