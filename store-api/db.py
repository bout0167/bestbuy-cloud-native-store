
import os
from dotenv import load_dotenv
from azure.cosmos import CosmosClient, exceptions

load_dotenv()

COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT")
COSMOS_KEY = os.getenv("COSMOS_KEY")
DATABASE_NAME = os.getenv("COSMOS_DATABASE", "BestBuyDB")
CONTAINER_NAME = os.getenv("COSMOS_CONTAINER", "Orders")

if not COSMOS_ENDPOINT or not COSMOS_KEY:
    raise ValueError("Cosmos DB environment variables are missing.")

client = CosmosClient(COSMOS_ENDPOINT, credential=COSMOS_KEY)

database = client.get_database_client(DATABASE_NAME)
orders_container = database.get_container_client(CONTAINER_NAME)
analytics_container = database.get_container_client("Analytics")


def create_order(order):
    return orders_container.create_item(body=order)


def get_all_orders():
    query = """
        SELECT * FROM c
        ORDER BY c.created_at DESC
    """

    return list(
        orders_container.query_items(
            query=query,
            enable_cross_partition_query=True
        )
    )


def get_order(order_id):
    try:
        return orders_container.read_item(
            item=order_id,
            partition_key=order_id
        )
    except exceptions.CosmosResourceNotFoundError:
        return None


def update_order(order):
    return orders_container.upsert_item(body=order)

def get_analytics_records():
    query = "SELECT * FROM c"

    return list(
        analytics_container.query_items(
            query=query,
            enable_cross_partition_query=True
        )
    )