# Smart AI Memory System API 🧠🚀

A blazing-fast, C++ powered memory retrieval engine and vector database designed to drastically reduce AI token consumption by feeding external LLMs highly structured context rather than raw data dumps.

## 🌟 Architecture Overview

This project implements the **Core Data Layer** of the Smart AI Memory architecture.

1. **The Vector Database:** A fully dockerized PostgreSQL instance equipped with `pgvector` to store semantic embeddings alongside structural metadata fingerprints.
2. **The C++ API Engine:** Built using the ultra-fast `Crow` microframework and `libpqxx`. It exposes REST endpoints protected by a microsecond-fast API key cache.
3. **Internal Network:** Both containers run inside an isolated Docker network (`smart_memory_net`) to avoid port conflicts with the host system while maximizing security and performance.

---

## ⚙️ Prerequisites

You only need Docker installed on your host machine. The C++ dependencies (Crow, nlohmann-json, libpqxx) are fully encapsulated within the Dockerfile.

- Docker
- Docker Compose

---

## 🚀 Getting Started

### 1. Build and Run the Stack

Spin up the entire architecture with a single command. This will download `pgvector`, compile the C++ API engine from source, and launch the services.

```bash
docker compose up -d --build
```

You can verify both containers are running via:

```bash
docker compose ps
```

The C++ API Server will be exposed to your host machine on `http://localhost:8080`.

### 2. View Server Logs

To see the server booting up, initializing the database schema, and loading the API keys into the `std::unordered_set` fast memory cache:

```bash
docker compose logs api -f
```

---

## 🔑 Authentication

All endpoints require an **API Key** passed via the `Authorization` header.
Upon the first boot, the system automatically provisions a default admin key in the PostgreSQL `api_keys` table.

- **Default Key:** `sk-test-super-secret-key`
- **Header Format:** `Authorization: Bearer <API_KEY>`

Requests missing the key or containing an invalid key are rejected in `O(1)` time by the C++ `AuthMiddleware` with a `401 Unauthorized` status, completely bypassing the database for maximum DDoS resilience.

---

## 📡 API Endpoints

### 1. Ingest Data
Endpoint used by an AI to partition CSV data and embed the resulting metadata into `pgvector`.

- **URL:** `POST /api/ingest`
- **Headers:** `Authorization: Bearer <API_KEY>`
- **Payload:**
```json
{
  "csv_data": "id,name,role\n1,Alice,Admin\n2,Bob,User"
}
```
- **Response (200 OK):**
```json
{
  "status": "success",
  "partition_id": "node_9567",
  "message": "Partition embedded and stored in PostgreSQL pgvector successfully."
}
```

### 2. Search Data
Endpoint used by an AI to fetch precise contextual data from a specific tree partition, leveraging the Inverted Index cache.

- **URL:** `POST /api/search`
- **Headers:** `Authorization: Bearer <API_KEY>`
- **Payload:**
```json
{
  "query": "Find Admins",
  "partition_id": "node_1234"
}
```
- **Response (200 OK):**
```json
{
  "status": "success",
  "query": "Find Admins",
  "partition_scanned": "node_1234",
  "results": ["Row1", "Row2"],
  "time_ms": 0.12
}
```

---

## 🧪 Testing the API

We have included a Python client script (`test_api.py`) that acts as a mock LLM Agent. It validates the authorization middleware and hits both endpoints.

Make sure you have the `requests` library installed (`pip install requests`), then run:

```bash
python3 test_api.py
```

### Expected Output
```text
Waiting a few seconds to ensure the API server is fully booted...

==================================================
 TEST 1: Unauthorized Access (No API Key)
==================================================
Status Code: 401
Response: {"error": "Unauthorized - Missing or invalid Authorization header"}

==================================================
 TEST 2: Ingest Data (With Valid API Key)
==================================================
Status Code: 200
Response: {
  "message": "Partition embedded and stored in PostgreSQL pgvector successfully.",
  "partition_id": "node_9383",
  "status": "success"
}

==================================================
 TEST 3: Search Data (With Valid API Key)
==================================================
Status Code: 200
...
```

---

## 🛠️ Development & Customization

If you modify the C++ source code located in `/src`, you must rebuild the container for the changes to take effect:

```bash
docker compose up -d --build api
```
