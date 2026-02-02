"""
Application Configuration using Pydantic Settings
==================================================

This module handles all application configuration using pydantic-settings.

WHY USE PYDANTIC-SETTINGS?
--------------------------
1. Type-safe configuration: Your config values are validated
2. Environment variables: Automatically reads from environment
3. .env file support: Can load from .env files for local development
4. Default values: Provide sensible defaults that can be overridden
5. IDE support: Get autocompletion and type checking

CONFIGURATION HIERARCHY (from lowest to highest priority):
----------------------------------------------------------
1. Default values in the class (lowest priority)
2. Values from .env file
3. Environment variables (highest priority)

Example: If redis_host = "redis" in code, REDIS_HOST=myserver in .env,
         and REDIS_HOST=production-redis in environment variables,
         the final value will be "production-redis"
"""

# BaseSettings is the foundation class for configuration management
# It extends Pydantic's BaseModel with environment variable support
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    HOW ENVIRONMENT VARIABLE MAPPING WORKS:
    ---------------------------------------
    Pydantic automatically maps settings to environment variables:
    - Field name is converted to UPPERCASE
    - Underscores are preserved

    Examples:
        app_name       -> APP_NAME
        redis_host     -> REDIS_HOST
        redis_port     -> REDIS_PORT

    USING THE SETTINGS:
    -------------------
    After creating an instance, access settings like attributes:

        from app.config import settings

        print(settings.redis_host)  # "redis" or value from env
        print(settings.redis_port)  # 6379 or value from env
    """

    # =========================================================================
    # Application Settings
    # =========================================================================

    # The name of your application (shown in API docs)
    # Override with: APP_NAME="My Custom App"
    app_name: str = "FastAPI Boilerplate"

    # =========================================================================
    # Redis Settings
    # =========================================================================
    # Redis is an in-memory data store, commonly used for:
    # - Caching frequently accessed data
    # - Session storage
    # - Rate limiting
    # - Real-time features (pub/sub)

    # The hostname where Redis is running
    # In Docker Compose, service names become hostnames (hence "redis")
    # Override with: REDIS_HOST="localhost" (for local development)
    redis_host: str = "redis"

    # The port Redis listens on (default is 6379)
    # Note: 'int' type means Pydantic will convert "6379" string to 6379 integer
    # Override with: REDIS_PORT=6380
    redis_port: int = 6379

    # Redis database number (0-15 by default)
    # Redis supports multiple databases, useful for separating concerns
    # db=0 for app data, db=1 for cache, db=2 for sessions, etc.
    # Override with: REDIS_DB=1
    redis_db: int = 0

    # =========================================================================
    # Elasticsearch Settings
    # =========================================================================
    # Elasticsearch is a search and analytics engine, commonly used for:
    # - Full-text search
    # - Log aggregation and analysis
    # - Metrics and monitoring
    # - Security analytics

    # The hostname where Elasticsearch is running
    # Override with: ELASTICSEARCH_HOST="localhost"
    elasticsearch_host: str = "elasticsearch"

    # The port Elasticsearch listens on (default HTTP port is 9200)
    # Override with: ELASTICSEARCH_PORT=9201
    elasticsearch_port: int = 9200

    # =========================================================================
    # Kafka Settings
    # =========================================================================
    # Apache Kafka is a distributed event streaming platform, commonly used for:
    # - Real-time data pipelines (moving data between systems)
    # - Event-driven architectures (microservices communication)
    # - Log aggregation (collecting logs from multiple services)
    # - Stream processing (real-time analytics)
    #
    # Key concepts:
    # - Producer: Sends messages to Kafka topics
    # - Consumer: Reads messages from Kafka topics
    # - Topic: A category/feed name to which messages are published
    # - Partition: Topics are split into partitions for parallelism
    # - Broker: A Kafka server that stores and serves messages

    # Kafka broker address (host:port)
    # In Docker Compose, we use the service name as hostname
    # Override with: KAFKA_BOOTSTRAP_SERVERS="localhost:9092"
    kafka_bootstrap_servers: str = "kafka:9092"

    # Default topic name for demo purposes
    # Topics are like channels where messages are published
    # Override with: KAFKA_TOPIC="my-custom-topic"
    kafka_topic: str = "demo-topic"

    # Consumer group ID
    # Consumers with the same group ID share the work of reading messages
    # Each message is delivered to only ONE consumer in the group
    # Override with: KAFKA_CONSUMER_GROUP="my-group"
    kafka_consumer_group: str = "fastapi-group"

    # =========================================================================
    # Pydantic Settings Configuration
    # =========================================================================
    class Config:
        """
        Inner Config class for Pydantic settings behavior.

        This is where you configure how Pydantic handles the settings,
        not the actual application settings values.
        """

        # Path to the .env file to load
        # Pydantic will look for this file and load variables from it
        # Great for local development without setting actual env vars
        #
        # .env file example:
        #     APP_NAME=My App
        #     REDIS_HOST=localhost
        #     REDIS_PORT=6379
        env_file = ".env"

        # Other useful Config options (not used here, but good to know):
        #
        # env_file_encoding = "utf-8"     # Encoding for .env file
        # case_sensitive = False          # ENV_VAR = env_var (default)
        # env_prefix = "MYAPP_"           # All vars must start with MYAPP_
        #                                 # (e.g., MYAPP_REDIS_HOST)


# =============================================================================
# CREATE SETTINGS INSTANCE
# =============================================================================
"""
WHY CREATE A GLOBAL INSTANCE?
-----------------------------
We create a single settings instance that's imported throughout the app.
This is a common pattern called the "Singleton pattern":

1. Settings are loaded once when the module is imported
2. All parts of the app share the same settings instance
3. Consistent configuration across the entire application

Usage in other files:
    from app.config import settings

    print(settings.redis_host)
"""

# Create the settings instance
# This triggers environment variable loading immediately
settings = Settings()
