# Best Buy Cloud-Native Store

A cloud-native e-commerce application built with React, FastAPI, Docker, and Microsoft Azure.

The application includes three web portals for customers, employees, and managers, supported by backend services, order processing, and business analytics.

## 1. Features

- **Customer Store:** Browse products and place orders.
- **Employee Portal:** View and manage customer orders.
- **Manager Dashboard:** View sales, revenue, and product analytics.
- **Order Processing:** Asynchronous fulfillment using Azure Service Bus.
- **Analytics:** Event processing using Azure Event Hubs and Stream Analytics.
- **Cloud Deployment:** Application components deployed to Azure Kubernetes Service (AKS).
- **CI/CD:** Automated builds and deployments using GitHub Actions.

## 2. Architecture

### Application Components

| Component | Technology |
|---|---|
| Customer Frontend | React, Vite, Nginx |
| Employee Frontend | React, Vite, Nginx |
| Manager Frontend | React, Vite, Nginx |
| Store API | Python, FastAPI |
| Fulfillment API | Python, FastAPI |
| Fulfillment Worker | Python |

### Azure Services

| Service | Purpose |
|---|---|
| Azure Kubernetes Service | Runs the application |
| Azure Cosmos DB | Stores orders and analytics |
| Azure Service Bus | Handles fulfillment messages |
| Azure Event Hubs | Receives order events |
| Azure Stream Analytics | Processes analytics data |

### Architecture Diagram

```mermaid
flowchart TB
    C["Customer"] --> CF["Customer Frontend"]
    E["Employee"] --> EF["Employee Frontend"]
    M["Manager"] --> MF["Manager Frontend"]

    CF --> SA["Store API"]
    CF --> FA["Fulfillment API"]
    EF --> FA
    MF --> SA

    SA --> SB["Azure Service Bus"]
    SB --> FW["Fulfillment Worker"]
    FW --> DB["Cosmos DB"]

    SA --> EH["Azure Event Hubs"]
    EH --> ASA["Stream Analytics"]
    ASA --> DB

    SA --> DB
```

## 3. Order and Analytics Workflow

**Order Fulfillment**
1. Customer places an order.
2. Store API saves the order in Cosmos DB.
3. A fulfillment message is sent to Azure Service Bus.
4. The Fulfillment Worker processes the message.
5. Order status is updated.

**Analytics**
1. Order events are sent to Event Hubs.
2. Stream Analytics processes the events using five-minute windows.
3. Results are stored in Cosmos DB.
4. The Manager Dashboard retrieves the analytics through the Store API.

## 4. Azure Configuration

| Setting | Value |
|---|---|
| Resource Group | `rg-bestbuy-store` |
| AKS Cluster | `bestbuy-aks` |
| Region | `mexicocentral` |
| Namespace | `bestbuy` |
| Cosmos DB Database | `BestBuyDB` |
| Cosmos DB Containers | `Orders`, `Analytics` |
| Service Bus Queue | `order-fulfillment` |
| Event Hub | `order-events` |

## 5. Docker Images

All application images are published to Docker Hub.

| Component | Image |
|---|---|
| Customer Frontend | `bou0167/bestbuy-customer-frontend` |
| Employee Frontend | `bou0167/bestbuy-employee-frontend` |
| Manager Frontend | `bou0167/bestbuy-manager-frontend` |
| Store API | `bou0167/bestbuy-store-api` |
| Fulfillment API | `bou0167/bestbuy-fulfillment-api` |
| Fulfillment Worker | `bou0167/bestbuy-fulfillment-worker` |

[Docker Hub](https://hub.docker.com/u/bou0167)

## 6. Kubernetes Deployment

Connect to AKS:

```bash
az login

az aks get-credentials \
  --resource-group rg-bestbuy-store \
  --name bestbuy-aks
```

Deploy the Kubernetes manifests:

```bash
kubectl apply -f "Deployment Files/kubernetes/" -n bestbuy
```

Check the deployment:

```bash
kubectl get pods -n bestbuy
kubectl get services -n bestbuy
```

### Accessing the Frontends

Due to the Azure public IP quota, the frontend applications are accessed using port-forwarding.

Run each command in a separate terminal:

```bash
kubectl port-forward svc/customer-frontend-service 5173:80 -n bestbuy
```

```bash
kubectl port-forward svc/employee-frontend-service 5174:80 -n bestbuy
```

```bash
kubectl port-forward svc/manager-frontend-service 5175:80 -n bestbuy
```

| Application | URL |
|---|---|
| Customer | http://localhost:5173 |
| Employee | http://localhost:5174 |
| Manager | http://localhost:5175 |

Keep the terminals open while using the applications.

## 7. Repository Structure

```text
fullstack final/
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

## 8. CI/CD

GitHub Actions automates the build and deployment of all six application components.

Each component has its own workflow, using a shared reusable workflow.

The pipeline:

1. Builds the Docker image.
2. Pushes the image to Docker Hub.
3. Connects to AKS.
4. Updates the corresponding Kubernetes Deployment.
5. Verifies the deployment rollout.

GitHub repository secrets:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN`
- `KUBE_CONFIG`

[View GitHub Actions](../../actions)

## 9. Monitoring

Check application Pods:

```bash
kubectl get pods -n bestbuy
```

View worker logs:

```bash
kubectl logs deployment/fulfillment-worker -n bestbuy --tail=50
```

Check analytics:

```bash
curl http://172.195.85.99:8001/analytics
```

The analytics endpoint returns order counts, fulfilled orders, revenue, items sold, and product performance.

## 10. Estimated Azure Costs

The cost estimate is based on 10,000 orders per month.

| Service | Monthly Cost (CAD) |
|---|---:|
| AKS / Compute | To calculate |
| Cosmos DB | To calculate |
| Service Bus | To calculate |
| Event Hubs | To calculate |
| Stream Analytics | To calculate |
| Networking | To calculate |
| **Total** | **To calculate** |

[Azure Pricing Calculator](https://azure.microsoft.com/en-ca/pricing/calculator/)

## 11. AI Usage

AI tools were used to assist with development, architecture, Azure configuration, troubleshooting, CI/CD, and documentation. Suggestions were reviewed and adapted during implementation.

## 12. Project Links

- **GitHub:** [Add repository URL]
- **Docker Hub:** https://hub.docker.com/u/bou0167
- **GitHub Actions:** [View workflows](../../actions)
- **Demo Video:** [Add YouTube link]
