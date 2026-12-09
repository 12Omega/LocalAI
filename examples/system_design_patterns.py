"""
System Design Patterns - Comprehensive Examples

Professional-level examples of system design patterns for AI training.
"""

# ============================================================================
# 1. MICROSERVICES ARCHITECTURE
# ============================================================================

class MicroserviceExample:
    """
    Microservice design pattern with:
    - Service discovery
    - Circuit breaker
    - Health checks
    - API gateway integration
    """
    
    def __init__(self, service_name: str, port: int):
        self.service_name = service_name
        self.port = port
        self.health_status = "healthy"
        self.circuit_breaker_open = False
        self.failure_count = 0
        self.failure_threshold = 5
    
    def register_with_service_discovery(self, registry_url: str):
        """Register service with service discovery (Consul/Eureka)."""
        registration = {
            "name": self.service_name,
            "id": f"{self.service_name}-{self.port}",
            "address": "localhost",
            "port": self.port,
            "health_check": {
                "http": f"http://localhost:{self.port}/health",
                "interval": "10s"
            },
            "tags": ["api", "v1"]
        }
        # POST to registry_url/v1/agent/service/register
        return registration
    
    def health_check(self) -> dict:
        """Health check endpoint for load balancer."""
        return {
            "status": self.health_status,
            "service": self.service_name,
            "checks": {
                "database": self._check_database(),
                "cache": self._check_cache(),
                "disk_space": self._check_disk_space()
            }
        }
    
    def call_external_service(self, service_name: str, endpoint: str):
        """Call another microservice with circuit breaker pattern."""
        if self.circuit_breaker_open:
            return self._fallback_response()
        
        try:
            # Make HTTP call to service
            response = self._make_service_call(service_name, endpoint)
            self.failure_count = 0  # Reset on success
            return response
        
        except Exception as e:
            self.failure_count += 1
            
            if self.failure_count >= self.failure_threshold:
                self.circuit_breaker_open = True
                # Schedule circuit breaker reset after timeout
            
            return self._fallback_response()
    
    def _fallback_response(self):
        """Fallback when service is unavailable."""
        return {"status": "degraded", "message": "Using cached data"}
    
    def _check_database(self) -> bool:
        """Check database connection."""
        # Try to execute simple query
        return True
    
    def _check_cache(self) -> bool:
        """Check cache connection."""
        # Try to ping Redis/Memcached
        return True
    
    def _check_disk_space(self) -> bool:
        """Check available disk space."""
        # Check if > 10% free
        return True
    
    def _make_service_call(self, service_name: str, endpoint: str):
        """Make HTTP call to another service."""
        # 1. Discover service from registry
        # 2. Load balance across instances
        # 3. Add distributed tracing headers
        # 4. Set timeout
        # 5. Retry with exponential backoff
        pass


# ============================================================================
# 2. DATABASE SHARDING STRATEGY
# ============================================================================

class DatabaseSharding:
    """
    Database sharding implementation for horizontal scalability.
    
    Example: Sharding user data across multiple database instances.
    """
    
    def __init__(self, num_shards: int):
        self.num_shards = num_shards
        self.shard_map = self._initialize_shard_map()
    
    def _initialize_shard_map(self) -> dict:
        """Map shard IDs to database connection strings."""
        return {
            i: f"postgresql://db-shard-{i}:5432/users"
            for i in range(self.num_shards)
        }
    
    def get_shard_id(self, user_id: int) -> int:
        """
        Determine shard for a user using consistent hashing.
        
        This ensures:
        - Even distribution across shards
        - Minimal data movement when adding shards
        """
        return user_id % self.num_shards
    
    def get_connection(self, user_id: int):
        """Get database connection for a user."""
        shard_id = self.get_shard_id(user_id)
        connection_string = self.shard_map[shard_id]
        # Return connection from pool
        return self._get_pooled_connection(connection_string)
    
    def insert_user(self, user_data: dict) -> bool:
        """Insert user into appropriate shard."""
        user_id = user_data['id']
        conn = self.get_connection(user_id)
        
        # Execute insert
        query = """
            INSERT INTO users (id, name, email, created_at)
            VALUES (%s, %s, %s, %s)
        """
        # Execute with connection
        return True
    
    def get_user(self, user_id: int) -> dict:
        """Retrieve user from appropriate shard."""
        conn = self.get_connection(user_id)
        
        query = "SELECT * FROM users WHERE id = %s"
        # Execute and return result
        return {}
    
    def cross_shard_query(self, filter_condition: str):
        """
        Execute query across all shards (expensive operation).
        
        Use cases:
        - Analytics queries
        - Admin dashboards
        - Batch processing
        """
        results = []
        
        for shard_id in range(self.num_shards):
            conn_string = self.shard_map[shard_id]
            conn = self._get_pooled_connection(conn_string)
            
            # Execute query on this shard
            shard_results = self._execute_query(conn, filter_condition)
            results.extend(shard_results)
        
        return results
    
    def add_shard(self, new_shard_id: int, connection_string: str):
        """
        Add new shard and rebalance data.
        
        Process:
        1. Add new shard to shard map
        2. Identify data that should move to new shard
        3. Copy data to new shard
        4. Update shard map
        5. Remove old data
        """
        self.shard_map[new_shard_id] = connection_string
        self.num_shards += 1
        
        # Trigger data rebalancing
        self._rebalance_shards()
    
    def _rebalance_shards(self):
        """Rebalance data across shards after adding new shard."""
        # Complex operation - usually done offline
        pass
    
    def _get_pooled_connection(self, connection_string: str):
        """Get connection from connection pool."""
        # Return from connection pool to avoid creating new connections
        pass
    
    def _execute_query(self, conn, query: str):
        """Execute query on connection."""
        pass


# ============================================================================
# 3. CACHING STRATEGY (MULTI-LAYER)
# ============================================================================

class MultiLayerCache:
    """
    Multi-layer caching strategy:
    - L1: In-memory (LRU cache)
    - L2: Redis (distributed cache)
    - L3: Database
    """
    
    def __init__(self, l1_size: int = 1000):
        self.l1_cache = LRUCache(capacity=l1_size)
        self.l2_cache_client = None  # Redis client
        self.database = None  # Database connection
    
    def get(self, key: str):
        """
        Get value with multi-layer fallback.
        
        Strategy (Cache-Aside Pattern):
        1. Check L1 cache (in-memory)
        2. If miss, check L2 cache (Redis)
        3. If miss, query database
        4. Populate cache on way back up
        """
        # L1 cache check
        value = self.l1_cache.get(key)
        if value is not None:
            return value
        
        # L2 cache check (Redis)
        value = self._get_from_redis(key)
        if value is not None:
            self.l1_cache.put(key, value)  # Populate L1
            return value
        
        # Database query
        value = self._get_from_database(key)
        if value is not None:
            self._put_to_redis(key, value, ttl=3600)  # 1 hour TTL
            self.l1_cache.put(key, value)  # Populate L1
        
        return value
    
    def put(self, key: str, value: any, ttl: int = 3600):
        """
        Write value to cache.
        
        Strategy (Write-Through):
        1. Write to database first
        2. Then invalidate/update cache
        """
        # Write to database
        self._write_to_database(key, value)
        
        # Update caches
        self.l1_cache.put(key, value)
        self._put_to_redis(key, value, ttl)
    
    def invalidate(self, key: str):
        """Invalidate cache entry across all layers."""
        self.l1_cache.delete(key)
        self._delete_from_redis(key)
    
    def warm_cache(self, keys: list):
        """Pre-populate cache with frequently accessed data."""
        for key in keys:
            value = self._get_from_database(key)
            if value:
                self._put_to_redis(key, value, ttl=3600)
                self.l1_cache.put(key, value)
    
    def _get_from_redis(self, key: str):
        """Get from Redis with error handling."""
        try:
            return self.l2_cache_client.get(key)
        except Exception as e:
            # Log error but don't fail - fall through to database
            return None
    
    def _put_to_redis(self, key: str, value: any, ttl: int):
        """Put to Redis with TTL."""
        try:
            self.l2_cache_client.setex(key, ttl, value)
        except Exception as e:
            # Log error but don't fail
            pass
    
    def _delete_from_redis(self, key: str):
        """Delete from Redis."""
        try:
            self.l2_cache_client.delete(key)
        except Exception as e:
            pass
    
    def _get_from_database(self, key: str):
        """Get from database."""
        # Execute SELECT query
        pass
    
    def _write_to_database(self, key: str, value: any):
        """Write to database."""
        # Execute INSERT/UPDATE query
        pass


class LRUCache:
    """Least Recently Used cache implementation."""
    
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = {}
        self.order = []  # Track access order
    
    def get(self, key: str):
        """Get value and mark as recently used."""
        if key not in self.cache:
            return None
        
        # Move to end (most recently used)
        self.order.remove(key)
        self.order.append(key)
        
        return self.cache[key]
    
    def put(self, key: str, value: any):
        """Put value and evict LRU if necessary."""
        if key in self.cache:
            self.order.remove(key)
        
        elif len(self.cache) >= self.capacity:
            # Evict least recently used
            lru_key = self.order.pop(0)
            del self.cache[lru_key]
        
        self.cache[key] = value
        self.order.append(key)
    
    def delete(self, key: str):
        """Delete key from cache."""
        if key in self.cache:
            del self.cache[key]
            self.order.remove(key)


# ============================================================================
# 4. API GATEWAY PATTERN
# ============================================================================

class APIGateway:
    """
    API Gateway implementation with:
    - Rate limiting
    - Authentication
    - Request routing
    - Response aggregation
    - Circuit breaking
    """
    
    def __init__(self):
        self.rate_limiter = RateLimiter()
        self.service_registry = ServiceRegistry()
        self.circuit_breakers = {}
    
    def handle_request(self, request: dict) -> dict:
        """
        Handle incoming API request.
        
        Flow:
        1. Authenticate
        2. Rate limit
        3. Route to service(s)
        4. Aggregate responses
        5. Transform response
        """
        # Authentication
        if not self._authenticate(request):
            return {"error": "Unauthorized", "status": 401}
        
        user_id = request['user_id']
        
        # Rate limiting
        if not self.rate_limiter.allow_request(user_id):
            return {"error": "Rate limit exceeded", "status": 429}
        
        # Route to appropriate service
        service_name = self._determine_service(request['path'])
        
        # Check circuit breaker
        if self._is_circuit_open(service_name):
            return self._fallback_response(service_name)
        
        # Forward request to service
        try:
            response = self._forward_to_service(service_name, request)
            self._record_success(service_name)
            return response
        
        except Exception as e:
            self._record_failure(service_name)
            return {"error": "Service unavailable", "status": 503}
    
    def handle_aggregation_request(self, request: dict) -> dict:
        """
        Handle request that requires aggregating multiple services.
        
        Example: User profile page needs:
        - User service (profile data)
        - Post service (user posts)
        - Friend service (friend list)
        """
        user_id = request['user_id']
        
        # Call services in parallel
        import concurrent.futures
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            future_profile = executor.submit(
                self._forward_to_service, 'user-service', 
                {'user_id': user_id, 'action': 'get_profile'}
            )
            future_posts = executor.submit(
                self._forward_to_service, 'post-service',
                {'user_id': user_id, 'action': 'list_posts'}
            )
            future_friends = executor.submit(
                self._forward_to_service, 'friend-service',
                {'user_id': user_id, 'action': 'list_friends'}
            )
            
            # Collect results
            profile = future_profile.result(timeout=1.0)
            posts = future_posts.result(timeout=1.0)
            friends = future_friends.result(timeout=1.0)
        
        # Aggregate response
        return {
            "profile": profile,
            "posts": posts,
            "friends": friends
        }
    
    def _authenticate(self, request: dict) -> bool:
        """Validate JWT token or API key."""
        token = request.get('auth_token')
        # Validate JWT signature
        # Check expiration
        # Verify permissions
        return True
    
    def _determine_service(self, path: str) -> str:
        """Route request to appropriate service based on path."""
        routing_table = {
            '/api/users': 'user-service',
            '/api/posts': 'post-service',
            '/api/comments': 'comment-service'
        }
        return routing_table.get(path, 'default-service')
    
    def _forward_to_service(self, service_name: str, request: dict):
        """Forward request to backend service."""
        # 1. Discover service instances from registry
        # 2. Load balance across instances
        # 3. Add tracing headers
        # 4. Set timeout
        # 5. Make HTTP call
        pass
    
    def _is_circuit_open(self, service_name: str) -> bool:
        """Check if circuit breaker is open for service."""
        return self.circuit_breakers.get(service_name, {}).get('open', False)
    
    def _record_success(self, service_name: str):
        """Record successful service call."""
        if service_name not in self.circuit_breakers:
            self.circuit_breakers[service_name] = {'failures': 0, 'open': False}
        
        self.circuit_breakers[service_name]['failures'] = 0
    
    def _record_failure(self, service_name: str):
        """Record failed service call and open circuit if threshold reached."""
        if service_name not in self.circuit_breakers:
            self.circuit_breakers[service_name] = {'failures': 0, 'open': False}
        
        self.circuit_breakers[service_name]['failures'] += 1
        
        if self.circuit_breakers[service_name]['failures'] >= 5:
            self.circuit_breakers[service_name]['open'] = True
    
    def _fallback_response(self, service_name: str):
        """Return fallback response when circuit is open."""
        return {
            "status": "degraded",
            "message": f"{service_name} temporarily unavailable"
        }


class RateLimiter:
    """Token bucket rate limiter."""
    
    def __init__(self, rate: int = 100, per_seconds: int = 60):
        self.rate = rate  # Requests per period
        self.per_seconds = per_seconds
        self.buckets = {}  # user_id -> bucket
    
    def allow_request(self, user_id: str) -> bool:
        """Check if request is allowed under rate limit."""
        import time
        
        now = time.time()
        
        if user_id not in self.buckets:
            self.buckets[user_id] = {
                'tokens': self.rate,
                'last_refill': now
            }
        
        bucket = self.buckets[user_id]
        
        # Refill tokens based on time passed
        time_passed = now - bucket['last_refill']
        refill_amount = (time_passed / self.per_seconds) * self.rate
        bucket['tokens'] = min(self.rate, bucket['tokens'] + refill_amount)
        bucket['last_refill'] = now
        
        # Check if request is allowed
        if bucket['tokens'] >= 1:
            bucket['tokens'] -= 1
            return True
        
        return False


class ServiceRegistry:
    """Service discovery registry."""
    
    def __init__(self):
        self.services = {}
    
    def register(self, service_name: str, instance: dict):
        """Register service instance."""
        if service_name not in self.services:
            self.services[service_name] = []
        self.services[service_name].append(instance)
    
    def discover(self, service_name: str) -> list:
        """Get all healthy instances of a service."""
        instances = self.services.get(service_name, [])
        # Filter for healthy instances
        return [i for i in instances if i.get('healthy', True)]


# ============================================================================
# 5. EVENT-DRIVEN ARCHITECTURE
# ============================================================================

class EventBus:
    """
    Event bus for event-driven architecture.
    
    Patterns:
    - Publisher-Subscriber
    - Event Sourcing
    - CQRS
    """
    
    def __init__(self):
        self.subscribers = {}  # event_type -> list of handlers
        self.event_store = []  # For event sourcing
    
    def subscribe(self, event_type: str, handler: callable):
        """Subscribe to an event type."""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)
    
    def publish(self, event: dict):
        """
        Publish event to all subscribers.
        
        Event structure:
        {
            "type": "user.created",
            "timestamp": "2024-01-01T00:00:00Z",
            "data": {...},
            "metadata": {...}
        }
        """
        event_type = event['type']
        
        # Store event (event sourcing)
        self.event_store.append(event)
        
        # Notify all subscribers
        handlers = self.subscribers.get(event_type, [])
        
        for handler in handlers:
            try:
                handler(event)
            except Exception as e:
                # Log error but continue notifying other handlers
                print(f"Handler error: {e}")
    
    def replay_events(self, aggregate_id: str):
        """
        Replay events to rebuild state (event sourcing).
        
        Use case: Rebuild aggregate from event history
        """
        relevant_events = [
            e for e in self.event_store 
            if e.get('aggregate_id') == aggregate_id
        ]
        
        state = {}
        for event in relevant_events:
            state = self._apply_event(state, event)
        
        return state
    
    def _apply_event(self, state: dict, event: dict) -> dict:
        """Apply event to state."""
        # Implement state transition based on event type
        return state


# Example: User service with event-driven architecture
class UserService:
    """User service that publishes events."""
    
    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.users = {}
    
    def create_user(self, user_data: dict):
        """Create user and publish event."""
        user_id = user_data['id']
        self.users[user_id] = user_data
        
        # Publish event
        self.event_bus.publish({
            "type": "user.created",
            "aggregate_id": user_id,
            "timestamp": "2024-01-01T00:00:00Z",
            "data": user_data
        })
    
    def update_user(self, user_id: str, updates: dict):
        """Update user and publish event."""
        self.users[user_id].update(updates)
        
        self.event_bus.publish({
            "type": "user.updated",
            "aggregate_id": user_id,
            "timestamp": "2024-01-01T00:00:00Z",
            "data": {"user_id": user_id, "updates": updates}
        })


class EmailService:
    """Email service that subscribes to user events."""
    
    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        
        # Subscribe to user events
        self.event_bus.subscribe("user.created", self.on_user_created)
        self.event_bus.subscribe("user.updated", self.on_user_updated)
    
    def on_user_created(self, event: dict):
        """Handle user created event."""
        user_data = event['data']
        email = user_data.get('email')
        
        # Send welcome email
        self.send_email(email, "Welcome!", "Welcome to our platform!")
    
    def on_user_updated(self, event: dict):
        """Handle user updated event."""
        updates = event['data']['updates']
        
        if 'email' in updates:
            # Send email verification
            pass
    
    def send_email(self, to: str, subject: str, body: str):
        """Send email via email provider."""
        pass


if __name__ == "__main__":
    print("System Design Patterns - Examples")
    print("=" * 60)
    print()
    print("1. Microservices Architecture")
    print("2. Database Sharding")
    print("3. Multi-Layer Caching")
    print("4. API Gateway")
    print("5. Event-Driven Architecture")
    print()
    print("These patterns demonstrate professional-level system design.")
