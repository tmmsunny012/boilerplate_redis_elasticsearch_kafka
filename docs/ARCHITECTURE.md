# Architecture Documentation

This document describes the system architecture of the FastAPI boilerplate with Redis, Elasticsearch, and Kafka integration.

## Table of Contents

- [System Overview](#system-overview)
- [Architecture Diagram](#architecture-diagram)
- [Component Details](#component-details)
- [Data Flow](#data-flow)
- [Network Architecture](#network-architecture)
- [Technology Stack](#technology-stack)

---

## System Overview

This boilerplate implements a modern microservices-ready architecture combining:

- **FastAPI** - High-performance async Python web framework
- **Redis** - In-memory data store for caching and real-time features
- **Elasticsearch** - Distributed search and analytics engine
- **Apache Kafka** - Distributed event streaming platform

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT LAYER                                    │
│                                                                             │
│    Browser/App ──────► REST API Calls ──────► WebSocket (future)            │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              API LAYER                                       │
│                                                                             │
│                    ┌─────────────────────────┐                              │
│                    │      FastAPI App        │                              │
│                    │      (Port 8000)        │                              │
│                    │                         │                              │
│                    │  • REST Endpoints       │                              │
│                    │  • Pydantic Validation  │                              │
│                    │  • Async Handlers       │                              │
│                    │  • OpenAPI/Swagger      │                              │
│                    └─────────────────────────┘                              │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
                    ▼               ▼               ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           DATA/SERVICE LAYER                                 │
│                                                                             │
│  ┌─────────────┐    ┌─────────────────┐    ┌──────────────────────────┐    │
│  │   Redis     │    │  Elasticsearch  │    │     Apache Kafka         │    │
│  │ (Port 6379) │    │  (Port 9200)    │    │     (Port 9092)          │    │
│  │             │    │                 │    │                          │    │
│  │ • Caching   │    │ • Full-text     │    │ • Event Streaming        │    │
│  │ • Sessions  │    │   Search        │    │ • Message Queue          │    │
│  │ • KV Store  │    │ • Analytics     │    │ • Pub/Sub                │    │
│  │ • Pub/Sub   │    │ • Aggregations  │    │ • Log Aggregation        │    │
│  └─────────────┘    └─────────────────┘    └──────────────────────────┘    │
│                                                     │                       │
│                                            ┌────────┴────────┐              │
│                                            │    Zookeeper    │              │
│                                            │   (Port 2181)   │              │
│                                            └─────────────────┘              │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         MANAGEMENT/UI LAYER                                  │
│                                                                             │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │
│  │ Redis Commander │  │     Kibana      │  │      AKHQ       │             │
│  │  (Port 8081)    │  │  (Port 5601)    │  │  (Port 8080)    │             │
│  │                 │  │                 │  │                 │             │
│  │ • Browse Keys   │  │ • Visualize     │  │ • Browse Topics │             │
│  │ • View TTLs     │  │ • Dev Tools     │  │ • View Messages │             │
│  │ • Manage Data   │  │ • Dashboards    │  │ • Consumer Grps │             │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘             │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Architecture Diagram

### Service Communication Flow

```
                              ┌──────────────────┐
                              │   HTTP Client    │
                              │  (Browser/App)   │
                              └────────┬─────────┘
                                       │
                                       │ HTTP/REST
                                       ▼
                              ┌──────────────────┐
                              │   FastAPI API    │
                              │   localhost:8000 │
                              └────────┬─────────┘
                                       │
           ┌───────────────────────────┼───────────────────────────┐
           │                           │                           │
           ▼                           ▼                           ▼
┌──────────────────┐        ┌──────────────────┐        ┌──────────────────┐
│      Redis       │        │  Elasticsearch   │        │      Kafka       │
│   redis:6379     │        │ elasticsearch:   │        │   kafka:9092     │
│                  │        │     9200         │        │                  │
│ SET/GET/DEL      │        │ Index/Search     │        │ Produce/Consume  │
└──────────────────┘        └──────────────────┘        └────────┬─────────┘
                                                                  │
                                                                  │
                                                        ┌─────────▼────────┐
                                                        │    Zookeeper     │
                                                        │ zookeeper:2181   │
                                                        │                  │
                                                        │ Coordination     │
                                                        └──────────────────┘
```

### Docker Network Topology

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        Docker Default Network                                │
│                                                                             │
│   ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐  │
│   │   api   │    │  redis  │    │elastic- │    │  kafka  │    │zookeeper│  │
│   │  :8000  │───►│  :6379  │    │ search  │    │  :9092  │───►│  :2181  │  │
│   │         │    └─────────┘    │  :9200  │    └─────────┘    └─────────┘  │
│   │         │───────────────────►         │          ▲                      │
│   │         │                   └─────────┘          │                      │
│   │         │────────────────────────────────────────┘                      │
│   └─────────┘                                                               │
│        │                                                                    │
│        │ (Volume Mount: ./app:/code/app)                                   │
│        ▼                                                                    │
│   Host Filesystem                                                           │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

Port Mappings (Host:Container):
├── 8000:8000  (FastAPI)
├── 6379:6379  (Redis)
├── 9200:9200  (Elasticsearch)
├── 9092:9092  (Kafka Internal)
├── 29092:29092 (Kafka External)
├── 2181:2181  (Zookeeper)
├── 8080:8080  (AKHQ - Kafka UI)
├── 5601:5601  (Kibana)
└── 8081:8081  (Redis Commander)
```

---

## Component Details

### 1. FastAPI Application

**Purpose**: Main API gateway handling all HTTP requests

| Aspect | Details |
|--------|---------|
| **Framework** | FastAPI 0.109.0 |
| **Server** | Uvicorn (ASGI) |
| **Port** | 8000 |
| **Features** | Async/await, Auto OpenAPI docs, Pydantic validation |

**Responsibilities**:
- HTTP request handling and routing
- Request/response validation
- Service orchestration
- Health monitoring
- API documentation (Swagger/ReDoc)

### 2. Redis

**Purpose**: In-memory data store for caching and real-time features

| Aspect | Details |
|--------|---------|
| **Version** | Redis 7 (Alpine) |
| **Port** | 6379 |
| **Protocol** | RESP (Redis Serialization Protocol) |

**Use Cases**:
- Session storage
- API response caching
- Rate limiting
- Real-time leaderboards
- Pub/Sub messaging

**Data Structures**:
```
Strings  : Simple key-value pairs
Hashes   : Field-value pairs (like objects)
Lists    : Ordered collections (queues)
Sets     : Unique unordered collections
Sorted   : Ranked collections (leaderboards)
Sets
```

### 3. Elasticsearch

**Purpose**: Distributed search and analytics engine

| Aspect | Details |
|--------|---------|
| **Version** | 8.12.0 |
| **Port** | 9200 (HTTP), 9300 (Transport) |
| **Protocol** | REST API over HTTP |
| **Memory** | 512MB heap (configurable) |

**Use Cases**:
- Full-text search
- Log analytics (ELK stack)
- Metrics aggregation
- Autocomplete/suggestions
- Geospatial queries

**Index Structure**:
```
Index (like a database)
  └── Documents (like rows)
        └── Fields (like columns)
              └── Analyzed/Indexed for search
```

### 4. Apache Kafka

**Purpose**: Distributed event streaming platform

| Aspect | Details |
|--------|---------|
| **Version** | 7.5.0 (Confluent) |
| **Broker Port** | 9092 (internal), 29092 (external) |
| **Protocol** | Kafka Protocol (binary) |

**Key Concepts**:
```
Topic      : Named channel for messages
Partition  : Ordered subset of a topic (parallelism)
Producer   : Publishes messages to topics
Consumer   : Reads messages from topics
Consumer   : Group of consumers sharing work
Group
Offset     : Position of message in partition
Broker     : Kafka server node
```

**Use Cases**:
- Event-driven microservices
- Real-time data pipelines
- Log aggregation
- Stream processing
- Activity tracking

### 5. Zookeeper

**Purpose**: Distributed coordination service for Kafka

| Aspect | Details |
|--------|---------|
| **Version** | 7.5.0 (Confluent) |
| **Port** | 2181 |
| **Role** | Kafka cluster coordination |

**Responsibilities**:
- Broker registration and discovery
- Controller election
- Topic configuration storage
- ACL management

> **Note**: Kafka is transitioning to KRaft mode (Kafka Raft) which eliminates Zookeeper dependency. This boilerplate uses the traditional Zookeeper setup for compatibility.

---

## Data Flow

### 1. Redis Data Flow (Caching)

```
┌────────┐    POST /redis/set     ┌─────────┐    SET key value    ┌───────┐
│ Client │ ──────────────────────►│ FastAPI │ ──────────────────► │ Redis │
└────────┘                        └─────────┘                     └───────┘

┌────────┐    GET /redis/get/key  ┌─────────┐    GET key          ┌───────┐
│ Client │ ──────────────────────►│ FastAPI │ ──────────────────► │ Redis │
└────────┘                        └─────────┘                     └───────┘
     ▲                                  │                              │
     │                                  │         value                │
     │                                  ◄──────────────────────────────┘
     │         {"key": "x", "value": "y"}
     └──────────────────────────────────┘
```

### 2. Elasticsearch Data Flow (Search)

```
┌────────┐  POST /es/index/idx    ┌─────────┐   Index Document    ┌────────────┐
│ Client │ ─────────────────────► │ FastAPI │ ─────────────────►  │Elasticsearch│
└────────┘       {doc}            └─────────┘                     └────────────┘
                                                                        │
                                       Analyze, Tokenize, Index         │
                                  ◄─────────────────────────────────────┘

┌────────┐  GET /es/search/idx?q= ┌─────────┐   Search Query      ┌────────────┐
│ Client │ ─────────────────────► │ FastAPI │ ─────────────────►  │Elasticsearch│
└────────┘                        └─────────┘                     └────────────┘
     ▲                                  │                              │
     │           {"hits": [...]}        │        Search Results        │
     └──────────────────────────────────┴──────────────────────────────┘
```

### 3. Kafka Data Flow (Event Streaming)

```
Producer Flow:
┌────────┐  POST /kafka/produce   ┌─────────┐                     ┌───────┐
│ Client │ ─────────────────────► │ FastAPI │ ──► Producer ─────► │ Kafka │
└────────┘      {message}         └─────────┘      send()         │ Topic │
     ▲                                  │                         └───────┘
     │    {status, partition, offset}   │                              │
     └──────────────────────────────────┴──────────────────────────────┘

Consumer Flow:
┌────────┐  GET /kafka/consume    ┌─────────┐                     ┌───────┐
│ Client │ ─────────────────────► │ FastAPI │ ◄── Consumer ◄───── │ Kafka │
└────────┘                        └─────────┘     poll()          │ Topic │
     ▲                                  │                         └───────┘
     │         {messages: [...]}        │
     └──────────────────────────────────┘
```

---

## Network Architecture

### Service Discovery

Docker Compose creates a default network where services discover each other by name:

| Service Name | Internal Hostname | Port |
|--------------|-------------------|------|
| api | `api` | 8000 |
| redis | `redis` | 6379 |
| elasticsearch | `elasticsearch` | 9200 |
| kafka | `kafka` | 9092 |
| zookeeper | `zookeeper` | 2181 |

### Health Check Dependencies

```
                    ┌──────────────────┐
                    │   Zookeeper      │
                    │   (healthy)      │
                    └────────┬─────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │     Kafka        │
                    │   (healthy)      │
                    └────────┬─────────┘
                             │
           ┌─────────────────┼─────────────────┐
           │                 │                 │
           ▼                 │                 ▼
┌──────────────────┐         │        ┌──────────────────┐
│     AKHQ         │         │        │      Redis       │
│   (Kafka UI)     │         │        │    (healthy)     │
└──────────────────┘         │        └────────┬─────────┘
                             │                 │
                             │                 │
                             │                 ▼
                             │        ┌──────────────────┐
                             │        │ Redis Commander  │
                             │        └──────────────────┘
                             │
                             │
                    ┌────────▼─────────┐
                    │  Elasticsearch   │
                    │    (healthy)     │
                    └────────┬─────────┘
                             │
           ┌─────────────────┼─────────────────┐
           │                                   │
           ▼                                   ▼
┌──────────────────┐                  ┌──────────────────┐
│     Kibana       │                  │       API        │
└──────────────────┘                  │    (FastAPI)     │
                                      └──────────────────┘
```

---

## Technology Stack

### Core Technologies

| Layer | Technology | Purpose |
|-------|------------|---------|
| API Framework | FastAPI | Async web framework |
| ASGI Server | Uvicorn | High-performance server |
| Validation | Pydantic | Data validation/serialization |
| Cache | Redis | In-memory data store |
| Search | Elasticsearch | Full-text search engine |
| Streaming | Apache Kafka | Event streaming platform |
| Coordination | Zookeeper | Distributed coordination |

### Python Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | 0.109.0 | Web framework |
| uvicorn[standard] | 0.27.0 | ASGI server |
| redis | 5.0.1 | Async Redis client |
| elasticsearch[async] | 8.12.0 | Async ES client |
| pydantic-settings | 2.1.0 | Configuration management |
| aiokafka | 0.10.0 | Async Kafka client |

### Container Images

| Service | Image | Size |
|---------|-------|------|
| API | python:3.12-slim | ~150MB |
| Redis | redis:7-alpine | ~30MB |
| Elasticsearch | elasticsearch:8.12.0 | ~1.2GB |
| Kafka | confluentinc/cp-kafka:7.5.0 | ~700MB |
| Zookeeper | confluentinc/cp-zookeeper:7.5.0 | ~700MB |
| AKHQ | tchiotludo/akhq:latest | ~400MB |
| Kibana | kibana:8.12.0 | ~1GB |
| Redis Commander | redis-commander:latest | ~200MB |

---

## Security Considerations (Production)

> **Warning**: This boilerplate is configured for development. For production:

1. **Elasticsearch**: Enable `xpack.security.enabled=true` and configure TLS
2. **Kafka**: Configure SASL/SSL authentication
3. **Redis**: Enable password authentication with `requirepass`
4. **API**: Add authentication (JWT, OAuth2) and rate limiting
5. **Network**: Use private networks and restrict port exposure
6. **Secrets**: Use Docker secrets or environment variable encryption

---

## Scaling Considerations

### Horizontal Scaling

```
                    ┌─────────────┐
                    │Load Balancer│
                    └──────┬──────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│   API Pod 1  │   │   API Pod 2  │   │   API Pod 3  │
└──────────────┘   └──────────────┘   └──────────────┘
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
┌──────────────┐   ┌──────────────┐   ┌──────────────┐
│Redis Cluster │   │  ES Cluster  │   │ Kafka Cluster│
│  (3+ nodes)  │   │  (3+ nodes)  │   │ (3+ brokers) │
└──────────────┘   └──────────────┘   └──────────────┘
```

### Recommendations

| Service | Production Setup |
|---------|------------------|
| **API** | Multiple instances behind load balancer |
| **Redis** | Redis Cluster (3+ master nodes) or Redis Sentinel |
| **Elasticsearch** | 3+ node cluster with dedicated master nodes |
| **Kafka** | 3+ broker cluster with KRaft mode |
