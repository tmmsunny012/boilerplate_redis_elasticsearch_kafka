"""
FastAPI Application with Redis, Elasticsearch, and Kafka Integration
=====================================================================

This is a complete FastAPI application that demonstrates:
- Application lifecycle management (startup/shutdown)
- Async database connections (Redis, Elasticsearch & Kafka)
- RESTful API endpoints with different HTTP methods
- Request/Response validation with Pydantic
- Error handling with HTTPException
- Event streaming with Apache Kafka

WHAT IS FASTAPI?
----------------
FastAPI is a modern, high-performance web framework for building APIs with Python.
Key features:
- Fast: Very high performance, on par with NodeJS and Go
- Easy: Designed to be easy to use and learn
- Automatic docs: Generates interactive API documentation (Swagger UI)
- Type hints: Uses Python type hints for validation and documentation
"""

# =============================================================================
# IMPORTS
# =============================================================================

# contextlib.asynccontextmanager: Used to create async context managers
# Context managers handle setup and cleanup (like "with open(file)" but for async)
from contextlib import asynccontextmanager

# redis.asyncio: Async Redis client for non-blocking Redis operations
# We import it "as redis" so we can use redis.Redis instead of the full path
import redis.asyncio as redis

# AsyncElasticsearch: Async client for Elasticsearch operations
from elasticsearch import AsyncElasticsearch

# aiokafka: Async Kafka client for producing and consuming messages
# AIOKafkaProducer: Sends messages to Kafka topics
# AIOKafkaConsumer: Reads messages from Kafka topics
from aiokafka import AIOKafkaProducer, AIOKafkaConsumer

# asyncio: Python's async library, used for running background tasks
import asyncio

# json: For serializing/deserializing Kafka messages
import json

# FastAPI: The main framework class to create our application
# HTTPException: Used to return HTTP error responses (404, 500, etc.)
from fastapi import FastAPI, HTTPException

# BaseModel: Pydantic's base class for creating data models
# Pydantic handles data validation, serialization, and documentation
from pydantic import BaseModel

# Import our settings from config.py (contains Redis/ES connection details)
from app.config import settings


# =============================================================================
# PYDANTIC MODELS (Data Validation & Serialization)
# =============================================================================
"""
WHAT IS PYDANTIC?
-----------------
Pydantic is a data validation library that uses Python type hints.
When you define a model, Pydantic will:
1. Validate incoming data matches the expected types
2. Convert data to the correct types when possible (e.g., "123" -> 123)
3. Generate JSON Schema for automatic API documentation
4. Raise clear errors if validation fails

WHY USE PYDANTIC WITH FASTAPI?
------------------------------
- Automatic request body parsing and validation
- Automatic response serialization to JSON
- Auto-generated API documentation with examples
- Type safety and IDE autocompletion
"""


class Item(BaseModel):
    """
    A Pydantic model representing a key-value pair for Redis operations.

    When used as a request body parameter, FastAPI will:
    1. Read the request body as JSON
    2. Validate that 'key' and 'value' are both strings
    3. Create an Item instance with the validated data
    4. Pass it to your endpoint function

    Example JSON request body:
    {
        "key": "my_key",
        "value": "my_value"
    }
    """
    key: str    # Required string field - the Redis key
    value: str  # Required string field - the Redis value


# =============================================================================
# GLOBAL CLIENT VARIABLES
# =============================================================================
"""
WHY GLOBAL VARIABLES FOR CLIENTS?
---------------------------------
We need database connections to persist across multiple requests.
Creating a new connection for each request would be:
1. Slow (connection overhead)
2. Resource-intensive (too many connections)
3. Potentially hitting connection limits

These are initialized as None and set during application startup.
The "| None" syntax means the type is either redis.Redis or None.
"""

redis_client: redis.Redis | None = None
es_client: AsyncElasticsearch | None = None
kafka_producer: AIOKafkaProducer | None = None

# We store consumed messages in a list for demo purposes
# In production, you'd process messages as they arrive or store in a database
consumed_messages: list[dict] = []


# =============================================================================
# APPLICATION LIFESPAN (Startup & Shutdown)
# =============================================================================
"""
WHAT IS LIFESPAN?
-----------------
Lifespan is FastAPI's way to handle application startup and shutdown events.
This is where you:
- Initialize database connections (startup)
- Load ML models or configuration (startup)
- Close connections gracefully (shutdown)
- Clean up resources (shutdown)

HOW DOES @asynccontextmanager WORK?
-----------------------------------
It's a decorator that turns an async generator function into a context manager.
Everything before 'yield' runs on STARTUP.
Everything after 'yield' runs on SHUTDOWN.

The pattern:
    async def lifespan(app):
        # STARTUP CODE HERE
        yield
        # SHUTDOWN CODE HERE

WHAT IS 'async' AND 'await'?
----------------------------
- 'async def' defines an asynchronous function (a coroutine)
- 'await' pauses the function until an async operation completes
- This allows other code to run while waiting for I/O (non-blocking)

Example:
    await redis_client.get("key")  # Pauses here, lets other requests run
                                    # Resumes when Redis responds
"""


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage the application lifecycle - initialize and cleanup resources.

    This function is called once when the application starts and provides
    a way to run cleanup code when the application shuts down.

    Args:
        app: The FastAPI application instance (provided automatically)
    """
    # We need 'global' to modify module-level variables from inside a function
    # Without 'global', Python would create new local variables instead
    global redis_client, es_client, kafka_producer

    # =========================================================================
    # STARTUP: Runs when the application starts
    # =========================================================================

    # Initialize Redis connection
    # redis.Redis() creates an async connection pool to Redis
    redis_client = redis.Redis(
        host=settings.redis_host,       # Redis server hostname (from config)
        port=settings.redis_port,       # Redis port, default 6379
        db=settings.redis_db,           # Redis database number (0-15)
        decode_responses=True,          # Automatically decode bytes to strings
                                        # Without this, you'd get b"value" instead of "value"
    )

    # Initialize Elasticsearch connection
    # AsyncElasticsearch() creates an async HTTP client to Elasticsearch
    es_client = AsyncElasticsearch(
        # hosts: List of Elasticsearch nodes to connect to
        # In production, you might have multiple nodes for high availability
        hosts=[f"http://{settings.elasticsearch_host}:{settings.elasticsearch_port}"]
    )

    # -------------------------------------------------------------------------
    # Initialize Kafka Producer
    # -------------------------------------------------------------------------
    # AIOKafkaProducer sends messages to Kafka topics asynchronously.
    #
    # Key concepts:
    # - bootstrap_servers: Initial Kafka brokers to connect to
    #   Kafka will discover other brokers in the cluster automatically
    # - value_serializer: Function to convert Python objects to bytes
    #   Kafka only stores bytes, so we serialize to JSON then encode to UTF-8
    #
    # Producer workflow:
    # 1. Producer connects to bootstrap servers
    # 2. Producer discovers topic partitions
    # 3. Messages are buffered and sent in batches (for efficiency)
    # 4. Kafka acknowledges receipt of messages
    # -------------------------------------------------------------------------
    kafka_producer = AIOKafkaProducer(
        bootstrap_servers=settings.kafka_bootstrap_servers,
        # value_serializer: Converts Python dict -> JSON string -> bytes
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    )
    # start() establishes connection to Kafka brokers
    # This must be called before sending messages
    await kafka_producer.start()

    # 'yield' pauses the function here - the application runs
    # When the app shuts down, execution continues after yield
    yield

    # =========================================================================
    # SHUTDOWN: Runs when the application stops
    # =========================================================================

    # Always close connections gracefully to:
    # 1. Release resources on the server side
    # 2. Ensure any pending operations complete
    # 3. Prevent connection leaks

    if redis_client:
        await redis_client.close()
    if es_client:
        await es_client.close()
    if kafka_producer:
        # stop() flushes any pending messages and closes the connection
        await kafka_producer.stop()


# =============================================================================
# FASTAPI APPLICATION INSTANCE
# =============================================================================
"""
CREATING THE FASTAPI APP
------------------------
FastAPI() creates the main application object. Common parameters:
- title: Name shown in the auto-generated docs
- description: Longer description for the docs
- version: API version (e.g., "1.0.0")
- lifespan: The lifespan context manager for startup/shutdown

After creating the app, you add routes using decorators like:
- @app.get("/path")    - Handle GET requests
- @app.post("/path")   - Handle POST requests
- @app.put("/path")    - Handle PUT requests
- @app.delete("/path") - Handle DELETE requests
"""

app = FastAPI(
    title=settings.app_name,  # Shown in Swagger UI header
    lifespan=lifespan,        # Our startup/shutdown handler
)


# =============================================================================
# ROUTE HANDLERS (Endpoints)
# =============================================================================
"""
WHAT ARE ROUTE HANDLERS?
------------------------
Route handlers are functions that process incoming HTTP requests.
They are linked to URLs using decorators like @app.get("/path").

DECORATOR SYNTAX EXPLAINED:
---------------------------
@app.get("/")           - Handle GET requests to "/"
@app.post("/items")     - Handle POST requests to "/items"
@app.get("/items/{id}") - Handle GET requests with a path parameter

ASYNC FUNCTIONS IN FASTAPI:
---------------------------
- Use 'async def' for endpoints that do I/O (database, API calls, file ops)
- Use regular 'def' for CPU-bound operations
- FastAPI handles both correctly, but async is preferred for I/O
"""


@app.get("/")
async def root():
    """
    Root endpoint - Returns a welcome message.

    This is the simplest possible endpoint:
    - No parameters
    - Returns a dictionary (automatically converted to JSON)

    HTTP Request:
        GET /

    Response:
        {"message": "FastAPI with Redis, Elasticsearch, and Kafka"}

    TRY IT: Visit http://localhost:8000/ in your browser
    """
    # FastAPI automatically converts Python dicts to JSON responses
    # It also sets the Content-Type header to "application/json"
    return {"message": "FastAPI with Redis, Elasticsearch, and Kafka"}


@app.get("/health")
async def health_check():
    """
    Health check endpoint - Verify all services are running.

    This is a common pattern in production applications:
    - Load balancers use it to check if the service is healthy
    - Kubernetes uses it for liveness/readiness probes
    - Monitoring systems use it for alerting

    HTTP Request:
        GET /health

    Response:
        {
            "api": "healthy",
            "redis": "healthy",
            "elasticsearch": "healthy",
            "kafka": "healthy"
        }
    """
    # Start with default status
    health = {
        "api": "healthy",
        "redis": "unknown",
        "elasticsearch": "unknown",
        "kafka": "unknown",
    }

    # -------------------------------------------------------------------------
    # Check Redis connectivity
    # -------------------------------------------------------------------------
    try:
        # PING command returns PONG if Redis is responsive
        # 'await' because this is an async network operation
        await redis_client.ping()
        health["redis"] = "healthy"
    except Exception as e:
        # Catch any error (connection refused, timeout, etc.)
        health["redis"] = f"unhealthy: {str(e)}"

    # -------------------------------------------------------------------------
    # Check Elasticsearch connectivity
    # -------------------------------------------------------------------------
    try:
        # ping() returns True if ES cluster is reachable
        if await es_client.ping():
            health["elasticsearch"] = "healthy"
        else:
            health["elasticsearch"] = "unhealthy"
    except Exception as e:
        health["elasticsearch"] = f"unhealthy: {str(e)}"

    # -------------------------------------------------------------------------
    # Check Kafka connectivity
    # -------------------------------------------------------------------------
    # For Kafka, we check if the producer is connected and can reach brokers
    try:
        # The producer's client has a bootstrap method that checks broker connection
        # If the producer started successfully and isn't closed, it's healthy
        if kafka_producer and kafka_producer.client.cluster.brokers():
            health["kafka"] = "healthy"
        else:
            health["kafka"] = "unhealthy: no brokers available"
    except Exception as e:
        health["kafka"] = f"unhealthy: {str(e)}"

    return health


# =============================================================================
# REDIS ENDPOINTS
# =============================================================================
"""
REDIS OVERVIEW
--------------
Redis is an in-memory data store used for:
- Caching (store frequently accessed data)
- Session storage (user sessions)
- Rate limiting (track request counts)
- Pub/Sub messaging (real-time notifications)
- Queues (job processing)

Basic Redis operations:
- SET key value  -> Store a value
- GET key        -> Retrieve a value
- DEL key        -> Delete a key
- EXISTS key     -> Check if key exists
- EXPIRE key sec -> Set expiration time
"""


@app.post("/redis/set")
async def redis_set(item: Item):
    """
    Store a key-value pair in Redis.

    REQUEST BODY PARAMETER:
    ----------------------
    When you put a Pydantic model as a parameter (without path/query decorators),
    FastAPI treats it as a JSON request body.

    FastAPI will:
    1. Read the raw request body
    2. Parse it as JSON
    3. Validate against the Item model
    4. Create an Item instance
    5. Pass it to this function as 'item'

    If validation fails, FastAPI automatically returns a 422 error with details.

    HTTP Request:
        POST /redis/set
        Content-Type: application/json

        {"key": "username", "value": "john_doe"}

    Response:
        {"message": "Set username = john_doe"}
    """
    # redis_client.set(key, value) stores the value under the key
    # 'await' because this is an async network operation to Redis
    await redis_client.set(item.key, item.value)

    # Return confirmation message
    return {"message": f"Set {item.key} = {item.value}"}


@app.get("/redis/get/{key}")
async def redis_get(key: str):
    """
    Retrieve a value from Redis by its key.

    PATH PARAMETERS:
    ----------------
    The {key} in the URL path becomes a function parameter.
    FastAPI automatically:
    1. Extracts the value from the URL
    2. Converts it to the declared type (str in this case)
    3. Passes it to the function

    Example: GET /redis/get/username
    The 'key' parameter will be "username"

    HTTP Request:
        GET /redis/get/username

    Success Response:
        {"key": "username", "value": "john_doe"}

    Error Response (key not found):
        {"detail": "Key not found"}  (with 404 status)
    """
    # redis_client.get(key) returns the value or None if not found
    value = await redis_client.get(key)

    # -------------------------------------------------------------------------
    # ERROR HANDLING WITH HTTPException
    # -------------------------------------------------------------------------
    # HTTPException is FastAPI's way to return HTTP error responses.
    #
    # Common status codes:
    # - 400 Bad Request: Invalid input from client
    # - 401 Unauthorized: Authentication required
    # - 403 Forbidden: Not allowed to access resource
    # - 404 Not Found: Resource doesn't exist
    # - 500 Internal Server Error: Server-side error
    #
    # When you 'raise' HTTPException, FastAPI:
    # 1. Stops executing the function
    # 2. Returns an HTTP response with the status code
    # 3. Includes {"detail": "your message"} in the body
    # -------------------------------------------------------------------------

    if value is None:
        raise HTTPException(status_code=404, detail="Key not found")

    return {"key": key, "value": value}


# =============================================================================
# ELASTICSEARCH ENDPOINTS
# =============================================================================
"""
ELASTICSEARCH OVERVIEW
----------------------
Elasticsearch is a distributed search and analytics engine used for:
- Full-text search (search through documents)
- Log analytics (analyze application logs)
- Metrics and monitoring (time-series data)
- Security analytics (threat detection)

Key concepts:
- Index: Like a database table - a collection of documents
- Document: A JSON object stored in an index (like a row)
- Query: Search criteria to find documents
- Mapping: Schema defining field types (optional, can be auto-detected)

Basic operations:
- Index: Add a document to an index
- Search: Find documents matching criteria
- Get: Retrieve a document by ID
- Delete: Remove a document
"""


@app.post("/elasticsearch/index/{index_name}")
async def es_index_document(index_name: str, document: dict):
    """
    Add (index) a document to Elasticsearch.

    MULTIPLE PARAMETER TYPES:
    -------------------------
    This endpoint demonstrates two parameter types:

    1. Path parameter: index_name (from URL)
       - Extracted from /elasticsearch/index/{index_name}

    2. Body parameter: document (from request body)
       - Using 'dict' type instead of Pydantic model
       - Accepts any valid JSON object
       - Less validation, but more flexible

    HTTP Request:
        POST /elasticsearch/index/products
        Content-Type: application/json

        {
            "name": "Laptop",
            "price": 999.99,
            "description": "A powerful laptop"
        }

    Response:
        {
            "result": "created",
            "id": "abc123..."
        }

    WHAT HAPPENS INTERNALLY:
    ------------------------
    1. ES receives the document
    2. ES analyzes the text fields (tokenization, stemming, etc.)
    3. ES creates an inverted index for fast searching
    4. ES stores the original document
    5. ES returns the generated document ID
    """
    # es_client.index() adds a document to the specified index
    # If the index doesn't exist, ES creates it automatically
    result = await es_client.index(index=index_name, document=document)

    # result contains metadata about the operation:
    # - result["result"]: "created" or "updated"
    # - result["_id"]: The unique document ID
    # - result["_index"]: The index name
    # - result["_version"]: Document version (for optimistic locking)
    return {"result": result["result"], "id": result["_id"]}


@app.get("/elasticsearch/search/{index_name}")
async def es_search(index_name: str, q: str):
    """
    Search for documents in Elasticsearch.

    QUERY PARAMETERS:
    -----------------
    Parameters not in the path and not Pydantic models become query parameters.
    They're passed in the URL after '?' like: /search/products?q=laptop

    - Path parameter: index_name (from URL path)
    - Query parameter: q (from URL query string)

    HTTP Request:
        GET /elasticsearch/search/products?q=laptop

    Response:
        {
            "hits": [
                {
                    "_id": "abc123",
                    "_source": {"name": "Laptop", "price": 999.99}
                }
            ]
        }

    ELASTICSEARCH QUERY EXPLAINED:
    ------------------------------
    We use a "multi_match" query which:
    1. Searches the query text across ALL fields ("fields": ["*"])
    2. Uses full-text search (not exact matching)
    3. Returns documents ranked by relevance score

    Other query types:
    - match: Search in a specific field
    - term: Exact value matching
    - range: Numeric/date ranges
    - bool: Combine multiple conditions
    """
    # es_client.search() executes a search query
    result = await es_client.search(
        index=index_name,  # Which index to search
        query={
            # multi_match: Search across multiple fields
            "multi_match": {
                "query": q,         # The search text from the user
                "fields": ["*"],    # Search in ALL fields
            }
        },
    )

    # result["hits"]["hits"] contains the matching documents
    # Each hit includes:
    # - _id: Document ID
    # - _score: Relevance score
    # - _source: The original document
    return {"hits": result["hits"]["hits"]}


# =============================================================================
# KAFKA ENDPOINTS
# =============================================================================
"""
APACHE KAFKA OVERVIEW
---------------------
Kafka is a distributed event streaming platform used for:
- Real-time data pipelines (moving data between systems)
- Event-driven microservices (services communicate via events)
- Log aggregation (collecting logs from many services)
- Stream processing (real-time analytics and transformations)

Key concepts:
- Topic: A named feed/channel where messages are published
         Like a folder in a filesystem, or a table in a database
- Partition: Topics are split into partitions for parallelism
             Each partition is an ordered, immutable sequence of messages
- Producer: Sends/publishes messages to topics
- Consumer: Reads/subscribes to messages from topics
- Consumer Group: Multiple consumers that share the work of reading a topic
                  Each message goes to only ONE consumer in the group
- Offset: Position of a message in a partition (like an array index)
          Consumers track their offset to know where to resume reading
- Broker: A Kafka server that stores messages and serves clients

Message flow:
1. Producer sends message to a topic
2. Kafka stores message in a partition (with an offset)
3. Consumer reads messages from the partition
4. Consumer commits its offset (marks messages as processed)
"""


class KafkaMessage(BaseModel):
    """
    Pydantic model for Kafka messages.

    This model validates incoming messages before they're sent to Kafka.
    You can add more fields as needed for your use case.

    Example JSON:
    {
        "topic": "user-events",
        "message": {"user_id": 123, "action": "login"}
    }
    """
    # Optional topic - if not provided, uses the default from settings
    topic: str | None = None
    # The actual message payload - can be any JSON object
    message: dict


@app.post("/kafka/produce")
async def kafka_produce(kafka_message: KafkaMessage):
    """
    Send a message to a Kafka topic.

    KAFKA PRODUCER EXPLAINED:
    -------------------------
    The producer sends messages to Kafka topics. Key points:

    1. Messages are sent asynchronously (non-blocking)
    2. Messages are batched for efficiency (multiple messages per network call)
    3. Kafka returns metadata about where the message was stored

    The returned metadata includes:
    - topic: The topic the message was sent to
    - partition: Which partition stores this message
    - offset: The message's position in the partition

    HTTP Request:
        POST /kafka/produce
        Content-Type: application/json

        {
            "message": {"event": "user_signup", "user_id": 42}
        }

    Response:
        {
            "status": "sent",
            "topic": "demo-topic",
            "partition": 0,
            "offset": 5
        }

    PRACTICAL USE CASES:
    --------------------
    - User activity tracking (clicks, page views)
    - Order events (order_created, order_shipped)
    - IoT sensor data (temperature readings)
    - Audit logs (who did what, when)
    """
    # Use provided topic or fall back to default from settings
    topic = kafka_message.topic or settings.kafka_topic

    # send_and_wait() sends the message and waits for Kafka's acknowledgment
    # This returns a RecordMetadata object with details about where it was stored
    #
    # Alternative: send() returns immediately (doesn't wait for ack)
    # Use send() for higher throughput when you don't need confirmation
    result = await kafka_producer.send_and_wait(topic, kafka_message.message)

    return {
        "status": "sent",
        "topic": result.topic,
        "partition": result.partition,
        "offset": result.offset,
    }


@app.get("/kafka/consume")
async def kafka_consume(
    topic: str | None = None,
    timeout: float = 5.0,
    max_messages: int = 10,
):
    """
    Consume messages from a Kafka topic.

    KAFKA CONSUMER EXPLAINED:
    -------------------------
    The consumer reads messages from Kafka topics. Key points:

    1. Consumers belong to a "consumer group"
    2. Messages are distributed among consumers in the same group
    3. Each message is delivered to ONE consumer in the group
    4. Consumers track their position using "offsets"

    This endpoint creates a temporary consumer that:
    1. Connects to Kafka
    2. Subscribes to the topic
    3. Reads available messages (up to max_messages)
    4. Returns them and disconnects

    QUERY PARAMETERS:
    -----------------
    - topic: Kafka topic to consume from (default: demo-topic)
    - timeout: How long to wait for messages in seconds (default: 5)
    - max_messages: Maximum messages to return (default: 10)

    HTTP Request:
        GET /kafka/consume?timeout=3&max_messages=5

    Response:
        {
            "messages": [
                {"event": "user_signup", "user_id": 42},
                {"event": "user_login", "user_id": 42}
            ],
            "count": 2
        }

    NOTE ON CONSUMER BEHAVIOR:
    --------------------------
    This is a simplified demo consumer. In production, you'd typically:
    - Run a persistent consumer in a background task
    - Process messages as they arrive (not in an HTTP endpoint)
    - Use proper error handling and retry logic
    - Commit offsets after successful processing
    """
    # Use provided topic or fall back to default from settings
    consume_topic = topic or settings.kafka_topic

    # Create a new consumer instance
    # Each consumer needs its own instance (don't share between requests)
    consumer = AIOKafkaConsumer(
        consume_topic,  # Topic(s) to subscribe to
        bootstrap_servers=settings.kafka_bootstrap_servers,
        group_id=settings.kafka_consumer_group,
        # auto_offset_reset: What to do when there's no saved offset
        # - "earliest": Start from the beginning of the topic
        # - "latest": Only read new messages (default)
        auto_offset_reset="earliest",
        # value_deserializer: Converts bytes back to Python objects
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        # enable_auto_commit: Automatically mark messages as read
        # Set to False if you want to manually commit after processing
        enable_auto_commit=True,
    )

    messages = []

    try:
        # Start the consumer (connects to Kafka, joins consumer group)
        await consumer.start()

        # Set a deadline for how long we'll wait for messages
        deadline = asyncio.get_event_loop().time() + timeout

        # Keep reading until we hit the timeout or max_messages
        while len(messages) < max_messages:
            remaining_time = deadline - asyncio.get_event_loop().time()
            if remaining_time <= 0:
                break

            try:
                # getone() fetches a single message with a timeout
                # timeout_ms is in milliseconds
                msg = await asyncio.wait_for(
                    consumer.getone(),
                    timeout=min(remaining_time, 1.0),  # Check every second
                )
                messages.append(msg.value)
            except asyncio.TimeoutError:
                # No message available within timeout, check if we should continue
                continue

    finally:
        # Always stop the consumer to release resources
        # This also commits offsets if auto_commit is enabled
        await consumer.stop()

    return {"messages": messages, "count": len(messages)}


@app.get("/kafka/messages")
async def get_stored_messages():
    """
    Get messages that have been consumed and stored in memory.

    This is a helper endpoint for demonstration purposes.
    In a real application, consumed messages would be:
    - Stored in a database
    - Processed and transformed
    - Forwarded to another service

    HTTP Request:
        GET /kafka/messages

    Response:
        {
            "messages": [...],
            "count": 5
        }
    """
    return {"messages": consumed_messages, "count": len(consumed_messages)}
