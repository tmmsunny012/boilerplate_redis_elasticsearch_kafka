# Testing Documentation

This document provides comprehensive testing guidelines for the FastAPI boilerplate with Redis, Elasticsearch, and Kafka integration.

## Table of Contents

- [Overview](#overview)
- [Test Types](#test-types)
- [Running Tests](#running-tests)
- [Test Script Reference](#test-script-reference)
- [Manual Testing](#manual-testing)
- [Health Check Testing](#health-check-testing)
- [Service-Specific Testing](#service-specific-testing)
- [Troubleshooting](#troubleshooting)

---

## Overview

The boilerplate includes a zero-dependency test script (`test_endpoints.py`) that validates all service integrations without requiring external testing libraries.

### Test Philosophy

1. **End-to-End Testing**: Validate actual service communication
2. **Zero Dependencies**: Uses only Python standard library
3. **Colored Output**: Visual feedback for test results
4. **Sequential Testing**: Health check gates subsequent tests

---

## Test Types

### 1. Health Check Tests

Validates that all services are operational:

| Service | Check Method | Expected Result |
|---------|--------------|-----------------|
| API | HTTP GET /health | Response 200 |
| Redis | PING command | "healthy" |
| Elasticsearch | Cluster health API | "healthy" |
| Kafka | Broker list check | "healthy" |

### 2. Redis Integration Tests

| Test | Operation | Validation |
|------|-----------|------------|
| SET | POST /redis/set | Success message |
| GET | GET /redis/get/{key} | Value matches SET |

### 3. Elasticsearch Integration Tests

| Test | Operation | Validation |
|------|-----------|------------|
| Index | POST /elasticsearch/index/{idx} | Document created |
| Search | GET /elasticsearch/search/{idx}?q= | Document found |

### 4. Kafka Integration Tests

| Test | Operation | Validation |
|------|-----------|------------|
| Produce | POST /kafka/produce | Message sent with offset |
| Consume | GET /kafka/consume | Message retrieved |

---

## Running Tests

### Prerequisites

1. All services must be running:
   ```bash
   docker-compose up -d
   ```

2. Wait for services to be healthy:
   ```bash
   docker-compose ps
   ```
   All services should show "healthy" status.

### Execute Test Script

```bash
# From project root
python test_endpoints.py
```

### Expected Output

```
🚀 Starting System Verification...

--- Testing Health ---
✅ Service: api         Status: healthy
✅ Service: redis       Status: healthy
✅ Service: elasticsearch Status: healthy
✅ Service: kafka       Status: healthy

--- Testing Redis ---
✅ Redis Set            {'message': 'Set test_key = test_value_1234567890'}
✅ Redis Get            Got: test_value_1234567890 Expected: test_value_1234567890

--- Testing Elasticsearch ---
✅ ES Index             {'result': 'created', 'id': 'abc123...'}
✅ ES Search            Found 1 hits

--- Testing Kafka ---
✅ Kafka Produce        {'status': 'sent', 'topic': 'demo-topic', 'partition': 0, 'offset': 5}
✅ Kafka Consume        Found our message: True. Total msgs: 1
```

---

## Test Script Reference

### File: `test_endpoints.py`

```python
# Configuration
BASE_URL = "http://localhost:8000"

# Core Functions
def print_result(name, passed, details="")  # Colored output
def make_request(endpoint, method, data)    # HTTP client

# Test Functions
def test_health()           # Health check for all services
def test_redis()            # Redis SET/GET operations
def test_elasticsearch()    # ES index/search operations
def test_kafka()            # Kafka produce/consume operations
```

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | All tests passed |
| 1 | One or more tests failed |

---

## Manual Testing

### Using cURL

#### Health Check
```bash
curl http://localhost:8000/health
```

#### Redis Operations
```bash
# Set a value
curl -X POST http://localhost:8000/redis/set \
  -H "Content-Type: application/json" \
  -d '{"key": "mykey", "value": "myvalue"}'

# Get a value
curl http://localhost:8000/redis/get/mykey
```

#### Elasticsearch Operations
```bash
# Index a document
curl -X POST http://localhost:8000/elasticsearch/index/products \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": 999, "category": "Electronics"}'

# Search documents
curl "http://localhost:8000/elasticsearch/search/products?q=Laptop"
```

#### Kafka Operations
```bash
# Produce a message
curl -X POST http://localhost:8000/kafka/produce \
  -H "Content-Type: application/json" \
  -d '{"message": {"event": "user_signup", "user_id": 123}}'

# Consume messages
curl "http://localhost:8000/kafka/consume?timeout=3&max_messages=5"
```

### Using PowerShell

#### Health Check
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/health"
```

#### Redis Operations
```powershell
# Set
Invoke-RestMethod -Uri "http://localhost:8000/redis/set" `
  -Method Post -ContentType "application/json" `
  -Body '{"key": "mykey", "value": "myvalue"}'

# Get
Invoke-RestMethod -Uri "http://localhost:8000/redis/get/mykey"
```

#### Elasticsearch Operations
```powershell
# Index
Invoke-RestMethod -Uri "http://localhost:8000/elasticsearch/index/products" `
  -Method Post -ContentType "application/json" `
  -Body '{"name": "Laptop", "price": 999}'

# Search
Invoke-RestMethod -Uri "http://localhost:8000/elasticsearch/search/products?q=Laptop"
```

#### Kafka Operations
```powershell
# Produce
Invoke-RestMethod -Uri "http://localhost:8000/kafka/produce" `
  -Method Post -ContentType "application/json" `
  -Body '{"message": {"event": "test", "id": 1}}'

# Consume
Invoke-RestMethod -Uri "http://localhost:8000/kafka/consume?timeout=3"
```

### Using Swagger UI

Navigate to http://localhost:8000/docs for interactive API testing.

1. Click on an endpoint to expand it
2. Click "Try it out"
3. Fill in the request body/parameters
4. Click "Execute"
5. View the response

---

## Health Check Testing

### Comprehensive Health Endpoint

**Endpoint**: `GET /health`

**Response Structure**:
```json
{
  "api": "healthy",
  "redis": "healthy",
  "elasticsearch": "healthy",
  "kafka": "healthy"
}
```

### Individual Service Health Checks

#### Redis Health
```bash
# Direct Redis check (if redis-cli available)
docker exec -it $(docker ps -qf "name=redis") redis-cli ping
# Expected: PONG
```

#### Elasticsearch Health
```bash
# Direct ES cluster health
curl http://localhost:9200/_cluster/health?pretty
```

**Expected Response**:
```json
{
  "cluster_name": "docker-cluster",
  "status": "yellow",  // yellow is OK for single-node
  "number_of_nodes": 1,
  "active_shards": 5
}
```

#### Kafka Health
```bash
# List topics (confirms broker is responsive)
docker exec -it $(docker ps -qf "name=kafka") \
  kafka-topics --bootstrap-server localhost:9092 --list
```

---

## Service-Specific Testing

### Redis Testing

#### Test Cases

| # | Test Case | Method | Expected |
|---|-----------|--------|----------|
| 1 | Set string value | POST /redis/set | Success message |
| 2 | Get existing key | GET /redis/get/{key} | Returns value |
| 3 | Get non-existent key | GET /redis/get/{key} | 404 error |
| 4 | Overwrite existing key | POST /redis/set | Updated value |

#### Example Test Flow
```bash
# 1. Set initial value
curl -X POST http://localhost:8000/redis/set \
  -H "Content-Type: application/json" \
  -d '{"key": "user:1:name", "value": "John"}'

# 2. Verify value
curl http://localhost:8000/redis/get/user:1:name
# Expected: {"key": "user:1:name", "value": "John"}

# 3. Test non-existent key
curl http://localhost:8000/redis/get/nonexistent
# Expected: {"detail": "Key not found"} with 404 status

# 4. Overwrite value
curl -X POST http://localhost:8000/redis/set \
  -H "Content-Type: application/json" \
  -d '{"key": "user:1:name", "value": "Jane"}'

# 5. Verify update
curl http://localhost:8000/redis/get/user:1:name
# Expected: {"key": "user:1:name", "value": "Jane"}
```

### Elasticsearch Testing

#### Test Cases

| # | Test Case | Method | Expected |
|---|-----------|--------|----------|
| 1 | Index document | POST /es/index/{idx} | Created with ID |
| 2 | Search existing | GET /es/search/{idx}?q= | Hits returned |
| 3 | Search no results | GET /es/search/{idx}?q= | Empty hits array |
| 4 | Search non-existent index | GET /es/search/{idx}?q= | 404 or empty |

#### Example Test Flow
```bash
# 1. Create index with document
curl -X POST http://localhost:8000/elasticsearch/index/test-products \
  -H "Content-Type: application/json" \
  -d '{"name": "Wireless Mouse", "price": 29.99, "category": "Electronics"}'

# 2. Wait for indexing (ES is near-real-time)
sleep 1

# 3. Search by name
curl "http://localhost:8000/elasticsearch/search/test-products?q=Mouse"
# Expected: hits array with the document

# 4. Search by category
curl "http://localhost:8000/elasticsearch/search/test-products?q=Electronics"
# Expected: hits array with the document

# 5. Search with no results
curl "http://localhost:8000/elasticsearch/search/test-products?q=Keyboard"
# Expected: empty hits array
```

### Kafka Testing

#### Test Cases

| # | Test Case | Method | Expected |
|---|-----------|--------|----------|
| 1 | Produce message | POST /kafka/produce | Status sent with offset |
| 2 | Consume messages | GET /kafka/consume | Messages array |
| 3 | Produce to custom topic | POST /kafka/produce | Message to specified topic |
| 4 | Consume with timeout | GET /kafka/consume?timeout= | Returns within timeout |

#### Example Test Flow
```bash
# 1. Produce a message
curl -X POST http://localhost:8000/kafka/produce \
  -H "Content-Type: application/json" \
  -d '{"message": {"event": "order_created", "order_id": 12345}}'
# Expected: {"status": "sent", "topic": "demo-topic", "partition": 0, "offset": N}

# 2. Produce to custom topic
curl -X POST http://localhost:8000/kafka/produce \
  -H "Content-Type: application/json" \
  -d '{"topic": "orders", "message": {"event": "order_shipped", "order_id": 12345}}'

# 3. Consume from default topic
curl "http://localhost:8000/kafka/consume?timeout=5&max_messages=10"
# Expected: {"messages": [...], "count": N}

# 4. Consume from custom topic
curl "http://localhost:8000/kafka/consume?topic=orders&timeout=3"
```

---

## Troubleshooting

### Common Issues

#### 1. Connection Refused

**Symptom**: `Connection Failed: [Errno 111] Connection refused`

**Cause**: Services not running or not ready

**Solution**:
```bash
# Check service status
docker-compose ps

# Wait for services to be healthy
docker-compose logs -f api

# Restart services if needed
docker-compose restart
```

#### 2. Elasticsearch Unhealthy

**Symptom**: `"elasticsearch": "unhealthy: Connection refused"`

**Cause**: ES takes time to start (30-60 seconds)

**Solution**:
```bash
# Check ES logs
docker-compose logs elasticsearch

# Check ES health directly
curl http://localhost:9200/_cluster/health

# Wait and retry
sleep 30 && curl http://localhost:8000/health
```

#### 3. Kafka Connection Issues

**Symptom**: `"kafka": "unhealthy: no brokers available"`

**Cause**: Kafka depends on Zookeeper and takes time to start

**Solution**:
```bash
# Check Zookeeper first
docker-compose logs zookeeper

# Check Kafka logs
docker-compose logs kafka

# Verify Kafka is listening
docker exec -it $(docker ps -qf "name=kafka") \
  kafka-topics --bootstrap-server localhost:9092 --list
```

#### 4. Redis Connection Issues

**Symptom**: `"redis": "unhealthy: Connection refused"`

**Cause**: Redis container not started

**Solution**:
```bash
# Check Redis container
docker-compose ps redis

# Test Redis directly
docker exec -it $(docker ps -qf "name=redis") redis-cli ping
```

### Debugging Commands

```bash
# View all container logs
docker-compose logs

# View specific service logs
docker-compose logs api
docker-compose logs redis
docker-compose logs elasticsearch
docker-compose logs kafka

# Follow logs in real-time
docker-compose logs -f

# Check container resource usage
docker stats

# Restart all services
docker-compose down && docker-compose up -d

# Rebuild and restart API
docker-compose up -d --build api
```

### Log Locations

| Service | Log Access |
|---------|------------|
| API | `docker-compose logs api` |
| Redis | `docker-compose logs redis` |
| Elasticsearch | `docker-compose logs elasticsearch` |
| Kafka | `docker-compose logs kafka` |
| Zookeeper | `docker-compose logs zookeeper` |

---

## Performance Testing

### Load Testing with wrk (Optional)

```bash
# Install wrk (if available)
# Test health endpoint
wrk -t4 -c100 -d30s http://localhost:8000/health

# Test Redis GET
wrk -t4 -c100 -d30s http://localhost:8000/redis/get/test_key
```

### Benchmark Results (Expected)

| Endpoint | Requests/sec | Avg Latency |
|----------|--------------|-------------|
| GET /health | ~5000 | ~5ms |
| GET /redis/get | ~3000 | ~10ms |
| GET /es/search | ~500 | ~50ms |
| POST /kafka/produce | ~1000 | ~20ms |

> Note: Actual performance depends on hardware and Docker resource allocation.

---

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Integration Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    - name: Start services
      run: docker-compose up -d

    - name: Wait for services
      run: |
        echo "Waiting for services to be healthy..."
        sleep 60

    - name: Run tests
      run: python test_endpoints.py

    - name: Cleanup
      run: docker-compose down
```

### Pre-commit Hook

```bash
#!/bin/bash
# .git/hooks/pre-commit

# Start services if not running
docker-compose up -d

# Wait for health
sleep 10

# Run tests
python test_endpoints.py
exit_code=$?

# Stop services
docker-compose down

exit $exit_code
```
