# API Documentation

Complete reference documentation for all REST API endpoints in the FastAPI boilerplate.

## Table of Contents

- [Base URL](#base-url)
- [Authentication](#authentication)
- [Response Format](#response-format)
- [Endpoints](#endpoints)
  - [Health](#health)
  - [Redis](#redis)
  - [Elasticsearch](#elasticsearch)
  - [Kafka](#kafka)
- [Error Handling](#error-handling)
- [Rate Limiting](#rate-limiting)

---

## Base URL

```
http://localhost:8000
```

### Interactive Documentation

| Tool | URL | Description |
|------|-----|-------------|
| Swagger UI | http://localhost:8000/docs | Interactive API explorer |
| ReDoc | http://localhost:8000/redoc | Alternative documentation UI |
| OpenAPI JSON | http://localhost:8000/openapi.json | OpenAPI 3.0 specification |

---

## Authentication

> **Note**: This boilerplate does not include authentication. For production use, implement:
> - JWT tokens
> - OAuth2
> - API keys
> - Session-based auth

---

## Response Format

All responses are JSON with appropriate HTTP status codes.

### Success Response
```json
{
  "field": "value",
  "data": { ... }
}
```

### Error Response
```json
{
  "detail": "Error message describing what went wrong"
}
```

---

## Endpoints

### Health

#### GET /

Root endpoint returning a welcome message.

**Request**
```http
GET / HTTP/1.1
Host: localhost:8000
```

**Response** `200 OK`
```json
{
  "message": "FastAPI with Redis, Elasticsearch, and Kafka"
}
```

---

#### GET /health

Comprehensive health check for all services.

**Request**
```http
GET /health HTTP/1.1
Host: localhost:8000
```

**Response** `200 OK`
```json
{
  "api": "healthy",
  "redis": "healthy",
  "elasticsearch": "healthy",
  "kafka": "healthy"
}
```

**Unhealthy Response Example**
```json
{
  "api": "healthy",
  "redis": "unhealthy: Connection refused",
  "elasticsearch": "healthy",
  "kafka": "unhealthy: no brokers available"
}
```

---

### Redis

#### POST /redis/set

Store a key-value pair in Redis.

**Request**
```http
POST /redis/set HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "key": "user:123:name",
  "value": "John Doe"
}
```

**Request Body Schema**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| key | string | Yes | Redis key |
| value | string | Yes | Value to store |

**Response** `200 OK`
```json
{
  "message": "Set user:123:name = John Doe"
}
```

**Validation Error** `422 Unprocessable Entity`
```json
{
  "detail": [
    {
      "loc": ["body", "key"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

---

#### GET /redis/get/{key}

Retrieve a value from Redis by key.

**Request**
```http
GET /redis/get/user:123:name HTTP/1.1
Host: localhost:8000
```

**Path Parameters**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| key | string | Yes | Redis key to retrieve |

**Response** `200 OK`
```json
{
  "key": "user:123:name",
  "value": "John Doe"
}
```

**Not Found** `404 Not Found`
```json
{
  "detail": "Key not found"
}
```

---

### Elasticsearch

#### POST /elasticsearch/index/{index_name}

Add (index) a document to Elasticsearch.

**Request**
```http
POST /elasticsearch/index/products HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "name": "Wireless Keyboard",
  "price": 79.99,
  "category": "Electronics",
  "description": "Ergonomic wireless keyboard with backlight",
  "in_stock": true,
  "tags": ["wireless", "keyboard", "ergonomic"]
}
```

**Path Parameters**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| index_name | string | Yes | Elasticsearch index name |

**Request Body**
Any valid JSON object. Fields are automatically indexed.

**Response** `200 OK`
```json
{
  "result": "created",
  "id": "a1b2c3d4e5f6"
}
```

**Result Values**
| Value | Description |
|-------|-------------|
| created | New document was created |
| updated | Existing document was updated |

---

#### GET /elasticsearch/search/{index_name}

Search for documents in an Elasticsearch index.

**Request**
```http
GET /elasticsearch/search/products?q=keyboard HTTP/1.1
Host: localhost:8000
```

**Path Parameters**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| index_name | string | Yes | Elasticsearch index to search |

**Query Parameters**
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| q | string | Yes | Search query text |

**Response** `200 OK`
```json
{
  "hits": [
    {
      "_index": "products",
      "_id": "a1b2c3d4e5f6",
      "_score": 1.5234,
      "_source": {
        "name": "Wireless Keyboard",
        "price": 79.99,
        "category": "Electronics",
        "description": "Ergonomic wireless keyboard with backlight",
        "in_stock": true,
        "tags": ["wireless", "keyboard", "ergonomic"]
      }
    }
  ]
}
```

**Response Fields**
| Field | Description |
|-------|-------------|
| _index | Index containing the document |
| _id | Unique document identifier |
| _score | Relevance score (higher = more relevant) |
| _source | Original document data |

**Empty Results**
```json
{
  "hits": []
}
```

---

### Kafka

#### POST /kafka/produce

Send a message to a Kafka topic.

**Request**
```http
POST /kafka/produce HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "message": {
    "event": "user_signup",
    "user_id": 12345,
    "email": "user@example.com",
    "timestamp": "2024-01-15T10:30:00Z"
  }
}
```

**Request with Custom Topic**
```http
POST /kafka/produce HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "topic": "user-events",
  "message": {
    "event": "user_signup",
    "user_id": 12345
  }
}
```

**Request Body Schema**
| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| topic | string | No | demo-topic | Kafka topic to produce to |
| message | object | Yes | - | Message payload (any JSON) |

**Response** `200 OK`
```json
{
  "status": "sent",
  "topic": "demo-topic",
  "partition": 0,
  "offset": 42
}
```

**Response Fields**
| Field | Description |
|-------|-------------|
| status | Always "sent" on success |
| topic | Topic the message was sent to |
| partition | Partition where message is stored |
| offset | Position of message in partition |

---

#### GET /kafka/consume

Consume messages from a Kafka topic.

**Request**
```http
GET /kafka/consume?topic=demo-topic&timeout=5&max_messages=10 HTTP/1.1
Host: localhost:8000
```

**Query Parameters**
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| topic | string | No | demo-topic | Topic to consume from |
| timeout | float | No | 5.0 | Wait time in seconds |
| max_messages | int | No | 10 | Maximum messages to return |

**Response** `200 OK`
```json
{
  "messages": [
    {
      "event": "user_signup",
      "user_id": 12345,
      "email": "user@example.com"
    },
    {
      "event": "user_login",
      "user_id": 12345
    }
  ],
  "count": 2
}
```

**Empty Response** (no messages available)
```json
{
  "messages": [],
  "count": 0
}
```

> **Note**: This endpoint creates a temporary consumer that reads from the earliest offset. In production, use a persistent consumer with proper offset management.

---

#### GET /kafka/messages

Get in-memory stored messages (demo endpoint).

**Request**
```http
GET /kafka/messages HTTP/1.1
Host: localhost:8000
```

**Response** `200 OK`
```json
{
  "messages": [],
  "count": 0
}
```

> **Note**: This is a demo endpoint. In production, consumed messages would be stored in a database.

---

## Error Handling

### HTTP Status Codes

| Code | Description | Common Causes |
|------|-------------|---------------|
| 200 | OK | Successful request |
| 404 | Not Found | Resource doesn't exist (e.g., Redis key) |
| 422 | Unprocessable Entity | Invalid request body |
| 500 | Internal Server Error | Service failure |

### Error Response Format

All errors return a JSON object with a `detail` field:

```json
{
  "detail": "Human-readable error message"
}
```

### Validation Errors (422)

Pydantic validation errors include location and type:

```json
{
  "detail": [
    {
      "loc": ["body", "key"],
      "msg": "field required",
      "type": "value_error.missing"
    },
    {
      "loc": ["body", "value"],
      "msg": "str type expected",
      "type": "type_error.str"
    }
  ]
}
```

### Service Unavailable Errors

When a backend service is unavailable:

```json
{
  "detail": "Service unavailable: Connection refused"
}
```

---

## Rate Limiting

> **Note**: Rate limiting is not implemented in this boilerplate. For production, consider:

### Redis-based Rate Limiting Example

```python
# Pseudocode for rate limiting
@app.middleware("http")
async def rate_limit(request, call_next):
    client_ip = request.client.host
    key = f"rate_limit:{client_ip}"

    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, 60)  # 60 second window

    if count > 100:  # 100 requests per minute
        raise HTTPException(429, "Too many requests")

    return await call_next(request)
```

---

## Examples

### cURL Examples

```bash
# Health check
curl http://localhost:8000/health

# Redis SET
curl -X POST http://localhost:8000/redis/set \
  -H "Content-Type: application/json" \
  -d '{"key": "test", "value": "hello"}'

# Redis GET
curl http://localhost:8000/redis/get/test

# Elasticsearch Index
curl -X POST http://localhost:8000/elasticsearch/index/products \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": 999}'

# Elasticsearch Search
curl "http://localhost:8000/elasticsearch/search/products?q=Laptop"

# Kafka Produce
curl -X POST http://localhost:8000/kafka/produce \
  -H "Content-Type: application/json" \
  -d '{"message": {"event": "test"}}'

# Kafka Consume
curl "http://localhost:8000/kafka/consume?timeout=3"
```

### Python Examples

```python
import requests

BASE_URL = "http://localhost:8000"

# Health check
response = requests.get(f"{BASE_URL}/health")
print(response.json())

# Redis operations
requests.post(f"{BASE_URL}/redis/set", json={"key": "foo", "value": "bar"})
response = requests.get(f"{BASE_URL}/redis/get/foo")
print(response.json())

# Elasticsearch operations
requests.post(
    f"{BASE_URL}/elasticsearch/index/products",
    json={"name": "Phone", "price": 599}
)
response = requests.get(f"{BASE_URL}/elasticsearch/search/products?q=Phone")
print(response.json())

# Kafka operations
requests.post(
    f"{BASE_URL}/kafka/produce",
    json={"message": {"event": "purchase", "amount": 99.99}}
)
response = requests.get(f"{BASE_URL}/kafka/consume?timeout=3")
print(response.json())
```

### JavaScript/Fetch Examples

```javascript
const BASE_URL = 'http://localhost:8000';

// Health check
const health = await fetch(`${BASE_URL}/health`).then(r => r.json());
console.log(health);

// Redis SET
await fetch(`${BASE_URL}/redis/set`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ key: 'foo', value: 'bar' })
});

// Redis GET
const redisValue = await fetch(`${BASE_URL}/redis/get/foo`).then(r => r.json());
console.log(redisValue);

// Elasticsearch Index
await fetch(`${BASE_URL}/elasticsearch/index/products`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ name: 'Tablet', price: 399 })
});

// Elasticsearch Search
const searchResults = await fetch(
  `${BASE_URL}/elasticsearch/search/products?q=Tablet`
).then(r => r.json());
console.log(searchResults);

// Kafka Produce
await fetch(`${BASE_URL}/kafka/produce`, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ message: { event: 'click', button: 'submit' } })
});

// Kafka Consume
const messages = await fetch(`${BASE_URL}/kafka/consume?timeout=3`).then(r => r.json());
console.log(messages);
```
