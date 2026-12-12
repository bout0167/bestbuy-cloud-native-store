
import json
import os

from azure.eventhub import EventHubProducerClient, EventData
from dotenv import load_dotenv

load_dotenv()


def publish_event(event):
    connection_string = os.getenv("EVENT_HUB_CONNECTION_STRING")
    event_hub_name = os.getenv("EVENT_HUB_NAME", "order-events")

    if not connection_string:
        raise ValueError("Event Hubs connection string is missing")

    producer = EventHubProducerClient.from_connection_string(
        conn_str=connection_string,
        eventhub_name=event_hub_name
    )

    try:
        batch = producer.create_batch()
        batch.add(EventData(json.dumps(event)))
        producer.send_batch(batch)
    finally:
        producer.close()
