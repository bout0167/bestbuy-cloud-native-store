# Best Buy Cloud-Native Store

A cloud-native e-commerce application deployed on Microsoft Azure using React, FastAPI, Docker, and Azure Kubernetes Service (AKS).

The project includes three separate web applications for customers, employees, and managers, supported by backend services, asynchronous order fulfillment, and real-time analytics.

## 1. Project Features

- **Customer Store:** Browse products, add items to the cart, and place orders.
- **Employee Portal:** View customer orders and manage fulfillment.
- **Manager Dashboard:** View order statistics, revenue, fulfilled orders, and product performance.
- **Order Processing:** Process orders using Azure Service Bus and a background worker.
- **Analytics:** Process order events using Azure Event Hubs and Azure Stream Analytics.

## 2. Architecture

The application consists of six containerized components deployed to Azure Kubernetes Service.

| Component | Technology | Responsibility |
|---|---|---|
| Customer Frontend | React, Vite, Nginx | Customer shopping interface |
| Employee Frontend | React, Vite, Nginx | Employee order interface |
| Manager Frontend | React, Vite, Nginx | Analytics dashboard |
| Store API | Python, FastAPI | Store and order operations |
| Fulfillment API | Python, FastAPI | Fulfillment operations |
| Fulfillment Worker | Python | Background order processing |

### Azure Services

| Service | Purpose |
|---|---|
| Azure Kubernetes Service (AKS) | Runs the six application components |
| Azure Cosmos DB | Stores orders and analytics |
| Azure Service Bus | Handles asynchronous fulfillment messages |
| Azure Event Hubs | Receives order events |
| Azure Stream Analytics | Processes events and generates analytics |

### Architecture Diagram

![Best Buy Architecture](docs/architecture.png)

## 3. Application Workflow

### Order Fulfillment

1. A customer places an order through the Customer Frontend.
2. The Store API processes the order and stores the order information in Cosmos DB.
3. The Store API publishes an `OrderCreated` event to Event Hubs and sends a fulfillment message to Service Bus.
4. The Fulfillment Worker processes the message from the `order-fulfillment` queue.
5. The fulfillment process updates the order status in Cosmos DB.
6. The Employee Portal displays the order and its status.

### Analytics

1. Order events are sent to the `order-events` Event Hub.
2. Stream Analytics reads and processes the events.
3. The query calculates order, fulfillment, revenue, and product metrics using five-minute tumbling windows.
4. The results are stored in the Cosmos DB `Analytics` container.
5. The Manager Dashboard retrieves the analytics through the Store API.

## 4. Azure Configuration

| Setting | Value |
|---|---|
| Resource Group | `rg-bestbuy-store` |
| AKS Cluster | `bestbuy-aks` |
| Region | `mexicocentral` |
| Kubernetes Namespace | `bestbuy` |
| Cosmos DB Database | `BestBuyDB` |
| Cosmos DB Containers | `Orders`, `Analytics` |
| Service Bus Queue | `order-fulfillment` |
| Event Hub | `order-events` |
| Stream Analytics Input | `order-eventsordersinput` |
| Stream Analytics Output | `Analytics` |

## 5. Docker Images

The application components are published to Docker Hub under the `bou0167` account.

Frontend images deployed to AKS:

- `bou0167/bestbuy-customer-frontend:aks-v1`
- `bou0167/bestbuy-employee-frontend:aks-v1`
- `bou0167/bestbuy-manager-frontend:aks-v1`

Backend and worker images:

- `bou0167/bestbuy-store-api`
- `bou0167/bestbuy-fulfillment-api`
- `bou0167/bestbuy-fulfillment-worker`

Docker Hub: https://hub.docker.com/u/bou0167

## 6. Kubernetes Deployment

The six components are deployed in the `bestbuy` namespace.

Connect to the cluster:

```bash
az login

az aks get-credentials \
  --resource-group rg-bestbuy-store \
  --name bestbuy-aks
```

Check deployments and pods:

```bash
kubectl get deployments -n bestbuy
kubectl get pods -n bestbuy
```

Check services:

```bash
kubectl get services -n bestbuy
```

### Frontend Access and Public IP Limitation

The Azure region had a public IP quota of three addresses for this deployment.

The three allocated addresses were used by:
- AKS outbound connectivity.
- Store API LoadBalancer service.
- Fulfillment API LoadBalancer service.

This left no available public IP addresses for the three frontend LoadBalancer services. Their external IP assignments remained pending.

Instead of requesting a quota increase, the frontend applications were accessed using Kubernetes port-forwarding.

Run each command in a separate terminal:

**Customer:**

```bash
kubectl port-forward svc/customer-frontend-service 5173:80 -n bestbuy
```

**Employee:**

```bash
kubectl port-forward svc/employee-frontend-service 5174:80 -n bestbuy
```

**Manager:**

```bash
kubectl port-forward svc/manager-frontend-service 5175:80 -n bestbuy
```

Access the applications:

- Customer: http://localhost:5173
- Employee: http://localhost:5174
- Manager: http://localhost:5175

The port-forward terminals must remain open while accessing the applications.

### Frontend Deployment Strategy

The frontend Deployments use the Kubernetes `Recreate` strategy.

This was necessary because the AKS cluster had insufficient CPU capacity to run old and replacement frontend pods simultaneously during rolling updates.

## 7. Repository Structure

```text
fullstack final/
│
├── customer-frontend/
├── employee-frontend/
├── manager-frontend/
├── store-api/
├── fulfillment-api/
│   └── worker.py
├── analytics/
├── data/
├── Deployment Files/
│   └── kubernetes/
├── docs/
├── .github/
│   └── workflows/
└── README.md
```

## 8. Local Development

### Frontend

For each frontend:

```bash
cd customer-frontend
npm install
npm run dev
```

Repeat for `employee-frontend` and `manager-frontend`.

### Store API

```bash
cd store-api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

### Fulfillment API

```bash
cd fulfillment-api
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8003
```

### Fulfillment Worker

Run separately:

```bash
cd fulfillment-api
PYTHONPATH=.. python worker.py
```

The backend services require their corresponding Azure configuration and credentials.

## 9. Testing and Monitoring

Check application pods:

```bash
kubectl get pods -n bestbuy
```

Check Store API logs:

```bash
kubectl logs deployment/store-api -n bestbuy --tail=50
```

Check Fulfillment API logs:

```bash
kubectl logs deployment/fulfillment-api -n bestbuy --tail=50
```

Check Fulfillment Worker logs:

```bash
kubectl logs deployment/fulfillment-worker -n bestbuy --tail=50
```

Check analytics:

```bash
curl http://172.195.85.99:8001/analytics
```

The analytics response includes:

- `orders_created`
- `fulfilled_orders`
- `revenue`
- `items_sold`
- `product_performance`

## 10. CI/CD

GitHub Actions workflows are maintained in:

```text
.github/workflows/
```

Docker images are published to Docker Hub and Kubernetes manifests define the application deployments.

## 11. AI Usage

AI tools were used to assist with application development, Azure configuration, Docker and Kubernetes troubleshooting, and project documentation. Suggestions were reviewed and adapted during implementation and deployment.

## 12. Project Links

- **GitHub Repository:** [Add repository URL]
- **Docker Hub:** https://hub.docker.com/u/bou0167
- **Architecture Diagram:** `docs/architecture.png`
