# Best Buy Cloud-Native Store

A cloud-native store built with React, FastAPI, Docker and Microsoft Azure. Customers place orders, employees fulfill them, and managers view sales analytics.

**Student Name**: Nada Boutou
**Student Number**: 041174001
## 1. Architecture

```mermaid
flowchart TB
    C[Customer] --> CF[Customer Frontend]
    E[Employee] --> EF[Employee Frontend]
    M[Manager] --> MF[Manager Frontend]

    CF -->|products, new orders| SA[Store API]
    EF -->|list orders| SA
    EF -->|fulfill order| FA[Fulfillment API]
    MF -->|analytics| SA

    SA <-->|orders and analytics| DB[(Cosmos DB)]
    FA -->|set Processing| DB
    FA -->|send message| SB[Service Bus queue]
    SB --> FW[Fulfillment Worker]
    FW -->|set Fulfilled| DB

    SA -->|OrderCreated| EH[Event Hubs]
    FW -->|OrderFulfilled| EH
    EH --> ASA[Stream Analytics]
    ASA -->|summaries| DB
```

## 2. Workflows

**Orders**
1. The customer places an order. The Store API saves it in Cosmos DB as `Pending`.
2. The employee clicks **Fulfill Order**. The Fulfillment API sets it to `Processing` and sends a message to Service Bus.
3. The Fulfillment Worker reads the message and sets the order to `Fulfilled`.

**Analytics**

Business question: **Which products sell the most units, and how much revenue does each one bring in?**

1. The Store API and Fulfillment Worker send order events to Event Hubs.
2. Stream Analytics groups the events in five-minute windows.
3. The results are saved in the Cosmos DB `Analytics` container.
4. The Manager Dashboard reads them through the Store API.

Revenue and units are counted when an order is created, including orders not yet fulfilled.

**How the result is checked:** [analytics/query.sql](analytics/query.sql)

**Limitation:** if publishing an event fails, the order is still saved, so analytics can undercount.

## 3. Components

| Component | Source | Docker Hub image | GitHub Actions |
|---|---|---|---|
| Customer Frontend | [customer-frontend](customer-frontend) | [image](https://hub.docker.com/r/bou0167/bestbuy-customer-frontend) | [workflow](https://github.com/bout0167/bestbuy-cloud-native-store/actions/workflows/customer-frontend.yml) |
| Employee Frontend | [employee-frontend](employee-frontend) | [image](https://hub.docker.com/r/bou0167/bestbuy-employee-frontend) | [workflow](https://github.com/bout0167/bestbuy-cloud-native-store/actions/workflows/employee-frontend.yml) |
| Manager Frontend | [manager-frontend](manager-frontend) | [image](https://hub.docker.com/r/bou0167/bestbuy-manager-frontend) | [workflow](https://github.com/bout0167/bestbuy-cloud-native-store/actions/workflows/manager-frontend.yml) |
| Store API | [store-api](store-api) | [image](https://hub.docker.com/r/bou0167/bestbuy-store-api) | [workflow](https://github.com/bout0167/bestbuy-cloud-native-store/actions/workflows/store-api.yml) |
| Fulfillment API | [fulfillment-api](fulfillment-api) | [image](https://hub.docker.com/r/bou0167/bestbuy-fulfillment-api) | [workflow](https://github.com/bout0167/bestbuy-cloud-native-store/actions/workflows/fulfillment-api.yml) |
| Fulfillment Worker | [worker.py](fulfillment-api/worker.py) | [image](https://hub.docker.com/r/bou0167/bestbuy-fulfillment-worker) | [workflow](https://github.com/bout0167/bestbuy-cloud-native-store/actions/workflows/fulfillment-worker.yml) |

## 4. Azure Configuration

| Setting | Value |
|---|---|
| Resource group | `rg-bestbuy-store` |
| AKS cluster | `bestbuy-aks` |
| Region | `mexicocentral` |
| Namespace | `bestbuy` |
| Cosmos DB database | `BestBuyDB` |
| Cosmos DB containers | `Orders`, `Analytics` |
| Service Bus queue | `order-fulfillment` |
| Event Hub | `order-events` |

## 5. Service Choices

| Service | Why | Trade-off considered |
|---|---|---|
| AKS | Runs and updates all containers | More setup than Azure Container Apps |
| Cosmos DB | Stores orders as JSON documents | Harder to run reporting queries than Azure SQL |
| Service Bus | Reliable queue with retries for fulfillment | Costs more than Storage Queues at higher tiers |
| Event Hubs | Receives a stream of order events | A second messaging service to manage |
| Stream Analytics | Summarizes events without custom code | Bills while running, even with few orders |

## 6. Deployment

The Azure resources in section 4 must already exist.

```bash
az login
az aks get-credentials --resource-group rg-bestbuy-store --name bestbuy-aks
kubectl apply -f "Deployment Files/kubernetes/00-namespace.yaml"
```

Create the Secrets (replace each placeholder; never commit real values):

```bash
kubectl create secret generic store-api-secrets -n bestbuy \
  --from-literal=COSMOS_ENDPOINT='<endpoint>' \
  --from-literal=COSMOS_KEY='<key>' \
  --from-literal=EVENT_HUB_CONNECTION_STRING='<connection-string>'

kubectl create secret generic fulfillment-api-secrets -n bestbuy \
  --from-literal=COSMOS_ENDPOINT='<endpoint>' \
  --from-literal=COSMOS_KEY='<key>' \
  --from-literal=EVENT_HUB_CONNECTION_STRING='<connection-string>' \
  --from-literal=SERVICE_BUS_CONNECTION_STRING='<connection-string>'
```

Deploy:

```bash
kubectl apply -f "Deployment Files/kubernetes/"
kubectl get pods,services -n bestbuy
```

Copy the external IPs of the two API services into the frontend workflow files, then push so the frontends are rebuilt.

The manifests contain starting image tags. GitHub Actions replaces them with commit SHA tags, so run the workflows again after re-applying the manifests.

### Open the applications

Run each command in its own terminal:

```bash
kubectl port-forward svc/customer-frontend-service 5173:80 -n bestbuy
kubectl port-forward svc/employee-frontend-service 5174:80 -n bestbuy
kubectl port-forward svc/manager-frontend-service 5175:80 -n bestbuy
```

Customer: http://localhost:5173, Employee: http://localhost:5174, Manager: http://localhost:5175

## 7. CI/CD

Each component has its own workflow that calls a shared reusable workflow. It builds the image, pushes it to Docker Hub, updates the AKS deployment and checks the rollout.

Required repository secrets: `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`, `KUBE_CONFIG` (base64 encoded).

## 8. Monitoring

```bash
kubectl get pods -n bestbuy
kubectl logs deployment/fulfillment-worker -n bestbuy --tail=50
curl http://<STORE_API_IP>:8001/analytics
```

## 9. Estimated Monthly Cost

Assumptions: 10,000 orders per month (about 20,000 events), `mexicocentral`, 730 hours per month, 1 USD = 1.43 CAD, prices before student credits.

| Service | Tier and usage | CAD per month |
|---|---|---:|
| AKS node | 1 x Standard_D2as_v4, free control plane | 110.65 |
| OS disk | 128 GB premium SSD | 28.19 |
| Load balancer | Standard | 26.10 |
| Public IPs | 7 (6 services and 1 outbound) | 36.54 |
| Service Bus | Basic, under 1 million operations | 0.04 |
| Event Hubs | Basic, 1 throughput unit | 15.66 |
| Stream Analytics | 1/3 SU V2, always running | 141.27 |
| Cosmos DB | Serverless, about 4 million RUs and 1 GB | 1.79 |
| **Total** | | **360.24** |

Source: [Azure Pricing Calculator](https://azure.microsoft.com/en-ca/pricing/calculator/).

**Main cost:** Stream Analytics bills while running, even with little traffic. A scheduled summary job could cost less, but would need custom code.

## 10. Troubleshooting

**Problem:** GitHub Actions deployments failed while waiting for the rollout.

**What I tried:** `kubectl get pods` showed the new pods as `Pending`, and the events showed `Insufficient cpu` on the single node. I lowered the CPU and memory requests to `25m` and `64Mi`, and used the `Recreate` strategy for the backend services.

**Result:** all six deployments became ready. The trade-off is a short downtime during each deployment.

## 11. Starter Code and AI Use

**Starter code:** _TODO: name anything you reused and what you changed, or state that none was used._

**AI use:** ChatGPT (OpenAI) and Claude (Anthropic) were used as development assistants and guides throughout the project. They helped with architecture planning, code development, troubleshooting, Azure configuration, Docker, Kubernetes, GitHub Actions, analytics, documentation, and providing step-by-step implementation and deployment instructions.

All suggestions were reviewed, tested, and adapted during development.

## 12. Links
- [GitHub Actions](https://github.com/bout0167/bestbuy-cloud-native-store/actions)
- Demo video: [https://youtu.be/iHMAqwec__Y](https://youtu.be/iHMAqwec__Y)