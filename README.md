# Bookstore REST API

A Flask and MongoDB CRUD API developed as a university database engineering project, containerized with Docker and deployed with Kubernetes.

## Architecture

```mermaid
flowchart LR
    Client --> API[Flask Deployment]
    API --> Service[MongoDB Service]
    Service --> DB[(MongoDB StatefulSet)]
    DB --> PVC[Persistent volume]
```

## Features

- List, create, update the price of, and delete books.
- Input validation and appropriate HTTP status codes.
- MongoDB persistent storage through a Kubernetes StatefulSet.
- Kubernetes Secret references instead of embedded credentials.

## Run locally

Start a local MongoDB instance and run:

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export MONGO_URI=mongodb://localhost:27017
python -m flask --app app run --port 8000
```

## Deploy on Kubernetes

Use a local Kubernetes cluster with a storage class and access to the built image. Create credentials interactively; use a URL-safe password.

```sh
docker build -t bookstore-api:1.0 .
read -r -s MONGO_PASSWORD
kubectl create secret generic mongo-credentials \
  --from-literal=username=bookstore \
  --from-literal=password="$MONGO_PASSWORD" \
  --from-literal=uri="mongodb://bookstore:$MONGO_PASSWORD@mongodb:27017/?authSource=admin"
unset MONGO_PASSWORD
kubectl apply -f mongodb.yaml
kubectl rollout status statefulset/mongodb
kubectl apply -f flask-deployment.yaml
kubectl rollout status deployment/bookstore-api
kubectl port-forward deployment/bookstore-api 8000:8000
```

If the cluster cannot see the local image, push it to a registry and update the Deployment image reference. The secret must be in the same namespace as the deployment. Kubernetes secrets are not encrypted by default; use appropriate production secret management.

## API endpoints

| Method | Path | Successful response |
| --- | --- | --- |
| GET | /books | 200 |
| POST | /books | 201 |
| PATCH | /books/<book_id> | 200 |
| DELETE | /books/<book_id> | 204 |

```sh
curl http://localhost:8000/books
curl -X POST http://localhost:8000/books \
  -H 'Content-Type: application/json' \
  -d '{"title":"Sample Book One","isbn":"9780000000001","price":15}'
```

The returned MongoDB ID can be used for PATCH and DELETE. The included sample JSON is synthetic; original course data is not distributed here.

## Tests

```sh
python -m unittest discover -s tests
```

The tests mock MongoDB operations and do not require a live database. This repository is an educational demonstration rather than a production-ready service.
