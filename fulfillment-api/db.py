
import os

from dotenv import load_dotenv
from azure.cosmos import CosmosClient, exceptions

load_dotenv()

client = CosmosClient(
    os.getenv("COSMOS_ENDPOINT"),
    credential=os.getenv("COSMOS_KEY")
)

database = client.get_database_client(
    os.getenv("COSMOS_DATABASE", "BestBuyDB")
)

container = database.get_container_client(
    os.getenv("COSMOS_CONTAINER", "Orders")
)


def get_order(order_id):
    try:
        return container.read_item(
            item=order_id,
            partition_key=order_id
        )
    except exceptions.CosmosResourceNotFoundError:
        return None


def save_order(order):
    return container.upsert_item(body=order)
