# FastAPI Boilerplate: Redis, Elasticsearch & Kafka

A production-ready FastAPI boilerplate demonstrating integration with **Redis**, **Elasticsearch**, and **Apache Kafka**. Includes Docker Compose orchestration, management UIs, and comprehensive documentation.

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [Service URLs](#service-urls)
- [API Endpoints](#api-endpoints)
- [Configuration](#configuration)
- [Development](#development)
- [Testing](#testing)
- [Documentation](#documentation)
- [Use Cases](#use-cases)
- [Contributing](#contributing)

---

## Features

- **Async Everything** - Built with async/await for high performance
- **Docker Compose** - One command to start entire stack
- **Hot Reload** - Code changes reflect instantly during development
- **Health Checks** - Automatic service health monitoring
- **Management UIs** - Web interfaces for Redis, Elasticsearch, and Kafka
- **Interactive Docs** - Auto-generated Swagger UI and ReDoc
- **Type Safety** - Pydantic models for request/response validation
- **Zero-Config Testing** - Test script with no external dependencies

---

## Tech Stack

| Component | Technology | Version |
|-----------|------------|---------|
| **API Framework** | [FastAPI](https://fastapi.tiangolo.com/) | 0.109.0 |
| **ASGI Server** | [Uvicorn](https://www.uvicorn.org/) | 0.27.0 |
| **Cache/KV Store** | [Redis](https://redis.io/) | 7 (Alpine) |
| **Search Engine** | [Elasticsearch](https://www.elastic.co/) | 8.12.0 |
| **Event Streaming** | [Apache Kafka](https://kafka.apache.org/) | 7.5.0 |
| **Coordination** | [Zookeeper](https://zookeeper.apache.org/) | 7.5.0 |
| **Containerization** | [Docker Compose](https://docs.docker.com/compose/) | v2+ |

---

## Quick Start

### Prerequisites

- [Docker](https://www.docker.com/get-started) (v20.10+)
- [Docker Compose](https://docs.docker.com/compose/install/) (v2.0+)
- Python 3.10+ (for running tests locally)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd boilerplate_redis_elasticsearch_kafka
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```

3. **Start all services**
   ```bash
   docker-compose up -d
   ```

4. **Wait for services to be healthy** (~60 seconds for first run)
   ```bash
   docker-compose ps
   ```

5. **Verify installation**
   ```bash
   curl http://localhost:8000/health
   ```

### Stopping Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v
```

---

## Project Structure

```
boilerplate_redis_elasticsearch_kafka/
├── app/
│   ├── __init__.py          # Package marker
│   ├── main.py              # FastAPI application & endpoints
│   └── config.py            # Configuration management
├── docs/
│   ├── ARCHITECTURE.md      # System architecture documentation
│   ├── TESTING.md           # Testing guidelines
│   └── API.md               # API endpoint reference
├── docker-compose.yml       # Multi-service orchestration
├── Dockerfile               # API container build
├── requirements.txt         # Python dependencies
├── test_endpoints.py        # End-to-end test script
├── .env.example             # Environment template
├── .gitignore               # Git ignore patterns
└── README.md                # This file
```

---

## Service URLs

Once running, access these services:

| Service | URL | Description |
|---------|-----|-------------|
| **FastAPI** | http://localhost:8000 | Main API |
| **Swagger UI** | http://localhost:8000/docs | Interactive API docs |
| **ReDoc** | http://localhost:8000/redoc | Alternative API docs |
| **AKHQ** | http://localhost:8080 | Kafka management UI |
| **Kibana** | http://localhost:5601 | Elasticsearch UI |
| **Redis Commander** | http://localhost:8081 | Redis management UI |

---

## API Endpoints

### Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Welcome message |
| GET | `/health` | Service health status |

### Redis (Key-Value Store)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/redis/set` | Store key-value pair |
| GET | `/redis/get/{key}` | Retrieve value by key |

### Elasticsearch (Search)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/elasticsearch/index/{index_name}` | Index a document |
| GET | `/elasticsearch/search/{index_name}?q={query}` | Search documents |

### Kafka (Event Streaming)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/kafka/produce` | Send message to topic |
| GET | `/kafka/consume` | Consume messages from topic |
| GET | `/kafka/messages` | Get stored messages (demo) |

For detailed API documentation, see [docs/API.md](docs/API.md).

---

## Configuration

### Environment Variables

Copy `.env.example` to `.env` and customize:

```bash
# Application
APP_NAME=FastAPI Boilerplate

# Redis
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0

# Elasticsearch
ELASTICSEARCH_HOST=elasticsearch
ELASTICSEARCH_PORT=9200

# Kafka
KAFKA_BOOTSTRAP_SERVERS=kafka:9092
KAFKA_TOPIC=demo-topic
KAFKA_CONSUMER_GROUP=fastapi-group
```

### Configuration Priority

1. Environment variables (highest)
2. `.env` file
3. Default values in code (lowest)

---

## Development

### Hot Reload

The API service supports hot reload. Edit files in `app/` and changes apply automatically.

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
```

### Rebuild After Changes

```bash
# Rebuild API container
docker-compose up -d --build api

# Rebuild all
docker-compose up -d --build
```

### Access Container Shell

```bash
docker-compose exec api bash
```

---

## Testing

### Run Automated Tests

```bash
python test_endpoints.py
```

### Expected Output

```
🚀 Starting System Verification...

--- Testing Health ---
✅ Service: api          Status: healthy
✅ Service: redis        Status: healthy
✅ Service: elasticsearch Status: healthy
✅ Service: kafka        Status: healthy

--- Testing Redis ---
✅ Redis Set             {'message': 'Set test_key = test_value_...'}
✅ Redis Get             Got: test_value_... Expected: test_value_...

--- Testing Elasticsearch ---
✅ ES Index              {'result': 'created', 'id': '...'}
✅ ES Search             Found 1 hits

--- Testing Kafka ---
✅ Kafka Produce         {'status': 'sent', 'topic': 'demo-topic', ...}
✅ Kafka Consume         Found our message: True. Total msgs: 1
```

### Manual Testing

See [docs/TESTING.md](docs/TESTING.md) for manual testing examples with cURL and PowerShell.

---

## Documentation

| Document | Description |
|----------|-------------|
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | System architecture, diagrams, data flow |
| [TESTING.md](docs/TESTING.md) | Testing guidelines, troubleshooting |
| [API.md](docs/API.md) | Complete API endpoint reference |

---

## Use Cases

This boilerplate is ideal for building:

### E-Commerce Platform
- **Redis**: Shopping cart, sessions, inventory locks
- **Elasticsearch**: Product search, autocomplete
- **Kafka**: Order events, inventory updates

### Real-Time Analytics
- **Redis**: Live counters, trending topics
- **Elasticsearch**: Log aggregation, metrics
- **Kafka**: Event streams, data pipelines

### Social Media Backend
- **Redis**: User presence, activity feeds
- **Elasticsearch**: Post/user search
- **Kafka**: Notifications, activity events

### IoT Data Platform
- **Redis**: Device state caching
- **Elasticsearch**: Sensor data analytics
- **Kafka**: Telemetry streams

---

## Common Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f

# Check status
docker-compose ps

# Restart a service
docker-compose restart api

# Rebuild and start
docker-compose up -d --build

# Remove everything including data
docker-compose down -v
```

---

## Troubleshooting

### Services Not Starting

```bash
# Check container status
docker-compose ps

# View logs for errors
docker-compose logs elasticsearch
docker-compose logs kafka
```

### Elasticsearch Taking Long to Start

Elasticsearch requires ~60 seconds on first run. Check progress:
```bash
docker-compose logs -f elasticsearch
```

### Kafka Connection Issues

Ensure Zookeeper is healthy first:
```bash
docker-compose logs zookeeper
```

### Port Conflicts

If ports are in use, modify `docker-compose.yml` port mappings or stop conflicting services.

---

## Security Notes

> **Warning**: This boilerplate is configured for development, not production.

For production deployment:

1. **Enable authentication** on all services
2. **Use TLS/SSL** for encrypted communication
3. **Configure firewalls** and private networks
4. **Use secrets management** (Docker secrets, Vault)
5. **Enable Elasticsearch security** (`xpack.security.enabled=true`)
6. **Configure Kafka SASL/SSL**
7. **Set Redis password** (`requirepass`)

---

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `python test_endpoints.py`
5. Submit a pull request

---

## License

MIT License - feel free to use this boilerplate for any project.

---

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Redis Documentation](https://redis.io/documentation)
- [Elasticsearch Guide](https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html)
- [Apache Kafka Documentation](https://kafka.apache.org/documentation/)
- [Docker Compose Reference](https://docs.docker.com/compose/compose-file/)
