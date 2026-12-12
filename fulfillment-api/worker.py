
import json
import os
from datetime import datetime, timezone

from azure.servicebus import ServiceBusClient
from dotenv import load_dotenv

from db import get_order, save_order
from events import publish_event

load_dotenv()

CONNECTION_STRING = os.getenv("SERVICE_BUS_CONNECTION_STRING")
QUEUE_NAME = os.getenv(
    "SERVICE_BUS_QUEUE_NAME",
    "order-fulfillment"
)


def process_message(message):
    body = b"".join(message.body).decode("utf-8")
    data = json.loads(body)

    order_id = data["order_id"]
    order = get_order(order_id)

    if not order:
        raise ValueError(f"Order {order_id} was not found")

    # A message can be delivered more than once.
    # Do not fulfill an order twice.
    if order.get("status") == "Fulfilled":
        print(f"Order {order_id} is already fulfilled")
        return

    if order.get("status") != "Processing":
        raise ValueError(
            f"Order {order_id} is not in Processing status"
        )

    order["status"] = "Fulfilled"
    order["fulfilled_at"] = datetime.now(timezone.utc).isoformat()

    save_order(order)

    event = {
        "eventType": "OrderFulfilled",
        "orderId": order_id,
        "eventTime": order["fulfilled_at"],
        "total": order["total"],
    }

    publish_event(event)

    print(f"Order {order_id} fulfilled successfully")


def main():
    if not CONNECTION_STRING:
        raise ValueError("Service Bus connection string is missing")

    print("Fulfillment worker is running...")

    with ServiceBusClient.from_connection_string(
        CONNECTION_STRING
    ) as client:

        with client.get_queue_receiver(
            queue_name=QUEUE_NAME,
            max_wait_time=5
        ) as receiver:

            while True:
                messages = receiver.receive_messages(
                    max_message_count=5,
                    max_wait_time=5
                )

                for message in messages:
                    try:
                        process_message(message)
                        receiver.complete_message(message)

                    except Exception as error:
                        print(f"Message processing failed: {error}")
                        receiver.abandon_message(message)


if __name__ == "__main__":
    main()
