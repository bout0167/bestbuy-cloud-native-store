
import json
import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from azure.servicebus import ServiceBusClient, ServiceBusMessage
from dotenv import load_dotenv

from db import get_order, save_order

load_dotenv()

app = FastAPI(title="Best Buy Fulfillment API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Best Buy Fulfillment API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/fulfill/{order_id}")
def fulfill_order(order_id: str):
    order = get_order(order_id)

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.get("status") != "Pending":
        raise HTTPException(
            status_code=409,
            detail=f"Order status is {order.get('status')}"
        )

    order["status"] = "Processing"

    try:
        save_order(order)

        connection_string = os.getenv(
            "SERVICE_BUS_CONNECTION_STRING"
        )
        queue_name = os.getenv(
            "SERVICE_BUS_QUEUE_NAME",
            "order-fulfillment"
        )

        if not connection_string:
            raise ValueError("Service Bus connection string is missing")

        message_body = {
            "order_id": order_id
        }

        with ServiceBusClient.from_connection_string(
            connection_string
        ) as client:

            with client.get_queue_sender(
                queue_name=queue_name
            ) as sender:

                message = ServiceBusMessage(
                    json.dumps(message_body)
                )
                sender.send_messages(message)

    except Exception as error:
        print(f"Fulfillment request failed: {error}")

        order["status"] = "Pending"
        save_order(order)

        raise HTTPException(
            status_code=500,
            detail="Could not submit fulfillment request"
        )

    return {
        "message": "Fulfillment request submitted",
        "order_id": order_id,
        "status": "Processing"
    }
