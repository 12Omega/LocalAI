"""
Advanced Scalability & Integration Patterns

Expert-level patterns for building compatible, scalable systems without
losing functionality or speed.
"""

# ============================================================================
# 1. HORIZONTAL SCALING WITH LOAD BALANCING
# ============================================================================

class LoadBalancer:
    """
    Load balancer with multiple algorithms for horizontal scaling.
    
    Ensures multiple systems work together without losing functionality.
    """
    
    def __init__(self, algorithm: str = "round_robin"):
        self.algorithm = algorithm
        self.servers = []
        self.current_index = 0
        self.server_health = {}
        self.server_weights = {}
    
    def add_server(self, server_address: str, weight: int = 1):
        """Add server to the pool."""
        self.servers.append(server_address)
        self.server_health[server_address] = True
        self.server_weights[server_address] = weight
    
    def remove_server(self, server_address: str):
        """Remove server from pool (for maintenance)."""
        if server_address in self.servers:
            self.servers.remove(server_address)
            del self.server_health[server_address]
            del self.server_weights[server_address]
    
    def get_next_server(self, request_context: dict = None):
        """
        Get next server based on load balancing algorithm.
        
        Algorithms:
        - round_robin: Rotate through servers
        - least_connections: Send to server with fewest connections
        - ip_hash: Consistent hashing based on client IP
        - weighted: Distribute based on server capacity
        """
        if self.algorithm == "round_robin":
            return self._round_robin()
        
        elif self.algorithm == "least_connections":
            return self._least_connections()
        
        elif self.algorithm == "ip_hash":
            return self._ip_hash(request_context.get('client_ip'))
        
        elif self.algorithm == "weighted":
            return self._weighted_round_robin()
        
        else:
            return self._round_robin()
    
    def _round_robin(self) -> str:
        """Round-robin algorithm."""
        healthy_servers = [s for s in self.servers if self.server_health[s]]
        
        if not healthy_servers:
            raise Exception("No healthy servers available")
        
        server = healthy_servers[self.current_index % len(healthy_servers)]
        self.current_index += 1
        return server
    
    def _least_connections(self) -> str:
        """Route to server with fewest active connections."""
        # In production, track active connections per server
        connection_counts = {
            server: self._get_connection_count(server)
            for server in self.servers
            if self.server_health[server]
        }
        
        return min(connection_counts, key=connection_counts.get)
    
    def _ip_hash(self, client_ip: str) -> str:
        """Consistent hashing based on client IP."""
        import hashlib
        
        healthy_servers = [s for s in self.servers if self.server_health[s]]
        
        if not healthy_servers:
            raise Exception("No healthy servers available")
        
        # Hash client IP to consistent server
        hash_value = int(hashlib.md5(client_ip.encode()).hexdigest(), 16)
        server_index = hash_value % len(healthy_servers)
        
        return healthy_servers[server_index]
    
    def _weighted_round_robin(self) -> str:
        """Distribute based on server weights (capacity)."""
        # Build weighted server list
        weighted_servers = []
        for server in self.servers:
            if self.server_health[server]:
                weight = self.server_weights[server]
                weighted_servers.extend([server] * weight)
        
        if not weighted_servers:
            raise Exception("No healthy servers available")
        
        server = weighted_servers[self.current_index % len(weighted_servers)]
        self.current_index += 1
        return server
    
    def mark_server_unhealthy(self, server_address: str):
        """Mark server as unhealthy after failed health check."""
        self.server_health[server_address] = False
        # Schedule health check retry
    
    def mark_server_healthy(self, server_address: str):
        """Mark server as healthy after successful health check."""
        self.server_health[server_address] = True
    
    def _get_connection_count(self, server: str) -> int:
        """Get active connection count for server."""
        # In production, query monitoring system
        return 0


# ============================================================================
# 2. DATABASE REPLICATION FOR HIGH AVAILABILITY
# ============================================================================

class DatabaseReplication:
    """
    Database replication pattern for read scalability and high availability.
    
    Patterns:
    - Master-Slave (Read replicas)
    - Multi-Master (Active-Active)
    - Synchronous vs Asynchronous replication
    """
    
    def __init__(self, master_connection: str):
        self.master = master_connection
        self.read_replicas = []
        self.replica_lag = {}  # Track replication lag
        self.replica_index = 0
    
    def add_read_replica(self, replica_connection: str):
        """Add read replica for scaling reads."""
        self.read_replicas.append(replica_connection)
        self.replica_lag[replica_connection] = 0.0  # seconds
    
    def write_query(self, query: str, params: tuple):
        """
        Execute write query on master.
        
        All writes go to master to maintain consistency.
        """
        # Execute on master
        result = self._execute_on_master(query, params)
        
        # Wait for replication if synchronous
        if self.is_synchronous_replication():
            self._wait_for_replication(query)
        
        return result
    
    def read_query(self, query: str, params: tuple, consistency: str = "eventual"):
        """
        Execute read query with configurable consistency.
        
        consistency options:
        - "eventual": Can read from any replica (fastest)
        - "strong": Must read from master (slowest but consistent)
        - "bounded": Read from replica with lag < threshold
        """
        if consistency == "strong":
            # Read from master for strong consistency
            return self._execute_on_master(query, params)
        
        elif consistency == "bounded":
            # Read from replica with acceptable lag
            replica = self._get_low_lag_replica(max_lag_seconds=1.0)
            return self._execute_on_replica(replica, query, params)
        
        else:  # eventual consistency
            # Round-robin across replicas
            replica = self._get_next_replica()
            return self._execute_on_replica(replica, query, params)
    
    def failover_to_replica(self, promoted_replica: str):
        """
        Promote replica to master in case of master failure.
        
        Steps:
        1. Stop writes to old master
        2. Promote replica to master
        3. Update application configuration
        4. Resume writes
        """
        # 1. Drain connections to old master
        self._drain_master_connections()
        
        # 2. Promote replica
        self._promote_replica_to_master(promoted_replica)
        
        # 3. Update master connection
        self.master = promoted_replica
        
        # 4. Remove from replicas list
        if promoted_replica in self.read_replicas:
            self.read_replicas.remove(promoted_replica)
        
        # 5. Resume operations
        return True
    
    def check_replication_lag(self):
        """
        Monitor replication lag on all replicas.
        
        Returns lag in seconds for each replica.
        """
        lag_report = {}
        
        for replica in self.read_replicas:
            # Query replica for replication status
            lag_seconds = self._query_replica_lag(replica)
            lag_report[replica] = lag_seconds
            self.replica_lag[replica] = lag_seconds
        
        return lag_report
    
    def _get_next_replica(self) -> str:
        """Get next replica using round-robin."""
        if not self.read_replicas:
            return self.master  # Fallback to master
        
        replica = self.read_replicas[self.replica_index % len(self.read_replicas)]
        self.replica_index += 1
        return replica
    
    def _get_low_lag_replica(self, max_lag_seconds: float) -> str:
        """Get replica with lag below threshold."""
        for replica in self.read_replicas:
            if self.replica_lag[replica] <= max_lag_seconds:
                return replica
        
        # If no replica meets criteria, use master
        return self.master
    
    def is_synchronous_replication(self) -> bool:
        """Check if using synchronous replication."""
        # Configuration-based
        return False
    
    def _wait_for_replication(self, query: str):
        """Wait for query to replicate to all replicas."""
        # Check replication status
        pass
    
    def _execute_on_master(self, query: str, params: tuple):
        """Execute query on master database."""
        pass
    
    def _execute_on_replica(self, replica: str, query: str, params: tuple):
        """Execute query on read replica."""
        pass
    
    def _query_replica_lag(self, replica: str) -> float:
        """Query replica for replication lag in seconds."""
        # PostgreSQL: SELECT EXTRACT(EPOCH FROM (now() - pg_last_xact_replay_timestamp()))
        # MySQL: SHOW SLAVE STATUS
        return 0.0
    
    def _drain_master_connections(self):
        """Gracefully drain connections from master."""
        pass
    
    def _promote_replica_to_master(self, replica: str):
        """Promote replica to master role."""
        # PostgreSQL: pg_ctl promote
        # MySQL: STOP SLAVE; RESET SLAVE ALL;
        pass


# ============================================================================
# 3. MESSAGE QUEUE FOR SYSTEM DECOUPLING
# ============================================================================

class MessageQueue:
    """
    Message queue for decoupling systems while maintaining compatibility.
    
    Patterns:
    - Asynchronous processing
    - Load leveling
    - Guaranteed delivery
    - Dead letter queue
    """
    
    def __init__(self, queue_name: str):
        self.queue_name = queue_name
        self.messages = []
        self.dead_letter_queue = []
        self.max_retries = 3
        self.visibility_timeout = 30  # seconds
        self.message_retention = 86400  # 24 hours
    
    def send_message(self, message: dict):
        """
        Send message to queue.
        
        Message structure:
        {
            "id": "unique-id",
            "body": {...},
            "attributes": {...},
            "timestamp": "2024-01-01T00:00:00Z"
        }
        """
        import time
        import uuid
        
        message_wrapper = {
            "id": str(uuid.uuid4()),
            "body": message,
            "timestamp": time.time(),
            "receive_count": 0,
            "visible_after": 0
        }
        
        self.messages.append(message_wrapper)
        return message_wrapper["id"]
    
    def receive_messages(self, max_messages: int = 1) -> list:
        """
        Receive messages from queue.
        
        Messages are hidden from other consumers during processing
        (visibility timeout).
        """
        import time
        
        now = time.time()
        available_messages = []
        
        for message in self.messages:
            if message["visible_after"] <= now:
                # Make message invisible to other consumers
                message["visible_after"] = now + self.visibility_timeout
                message["receive_count"] += 1
                
                available_messages.append(message)
                
                if len(available_messages) >= max_messages:
                    break
        
        return available_messages
    
    def delete_message(self, message_id: str):
        """
        Delete message after successful processing.
        
        This acknowledges that message was processed successfully.
        """
        self.messages = [m for m in self.messages if m["id"] != message_id]
    
    def change_message_visibility(self, message_id: str, timeout: int):
        """
        Extend or reduce message visibility timeout.
        
        Use when processing takes longer than expected.
        """
        import time
        
        for message in self.messages:
            if message["id"] == message_id:
                message["visible_after"] = time.time() + timeout
                break
    
    def handle_failed_message(self, message: dict):
        """
        Handle message that failed processing.
        
        After max retries, move to dead letter queue for manual inspection.
        """
        if message["receive_count"] >= self.max_retries:
            # Move to dead letter queue
            self.dead_letter_queue.append(message)
            self.messages = [m for m in self.messages if m["id"] != message["id"]]
        
        else:
            # Make visible again for retry
            message["visible_after"] = 0
    
    def get_queue_metrics(self) -> dict:
        """Get queue metrics for monitoring."""
        import time
        
        now = time.time()
        
        return {
            "total_messages": len(self.messages),
            "visible_messages": len([m for m in self.messages if m["visible_after"] <= now]),
            "in_flight_messages": len([m for m in self.messages if m["visible_after"] > now]),
            "dead_letter_messages": len(self.dead_letter_queue),
            "oldest_message_age": now - min([m["timestamp"] for m in self.messages]) if self.messages else 0
        }


# Worker pattern for processing messages
class MessageWorker:
    """Worker that processes messages from queue."""
    
    def __init__(self, queue: MessageQueue):
        self.queue = queue
        self.running = False
    
    def start(self):
        """Start processing messages."""
        self.running = True
        
        while self.running:
            # Receive batch of messages
            messages = self.queue.receive_messages(max_messages=10)
            
            for message in messages:
                try:
                    # Process message
                    self.process_message(message["body"])
                    
                    # Delete on success
                    self.queue.delete_message(message["id"])
                
                except Exception as e:
                    # Handle failure
                    self.queue.handle_failed_message(message)
            
            # Sleep briefly if no messages
            if not messages:
                import time
                time.sleep(1)
    
    def stop(self):
        """Stop processing messages."""
        self.running = False
    
    def process_message(self, message_body: dict):
        """Process message - implement business logic here."""
        # Example: Send email, process payment, generate report, etc.
        pass


# ============================================================================
# 4. VERSIONED API FOR BACKWARD COMPATIBILITY
# ============================================================================

class VersionedAPI:
    """
    API versioning strategy for maintaining compatibility across system updates.
    
    Strategies:
    - URL versioning: /v1/users, /v2/users
    - Header versioning: Accept: application/vnd.api+json;version=1
    - Query param versioning: /users?version=1
    """
    
    def __init__(self):
        self.handlers = {}  # version -> handler mapping
        self.transformers = {}  # version -> data transformer
    
    def register_version(self, version: str, handler: callable, transformer: callable = None):
        """Register handler for API version."""
        self.handlers[version] = handler
        if transformer:
            self.transformers[version] = transformer
    
    def handle_request(self, request: dict) -> dict:
        """
        Handle versioned API request.
        
        Steps:
        1. Detect requested version
        2. Transform request to internal format
        3. Process with appropriate handler
        4. Transform response to requested version format
        """
        # Detect version
        version = self._detect_version(request)
        
        # Get handler
        handler = self.handlers.get(version)
        if not handler:
            return {"error": f"Unsupported API version: {version}", "status": 400}
        
        # Transform request if needed
        internal_request = self._transform_request(request, version)
        
        # Process request
        internal_response = handler(internal_request)
        
        # Transform response to client format
        client_response = self._transform_response(internal_response, version)
        
        return client_response
    
    def _detect_version(self, request: dict) -> str:
        """Detect API version from request."""
        # Try URL path
        if '/v1/' in request.get('path', ''):
            return 'v1'
        elif '/v2/' in request.get('path', ''):
            return 'v2'
        
        # Try header
        accept_header = request.get('headers', {}).get('Accept', '')
        if 'version=1' in accept_header:
            return 'v1'
        elif 'version=2' in accept_header:
            return 'v2'
        
        # Try query param
        version_param = request.get('query_params', {}).get('version')
        if version_param:
            return f'v{version_param}'
        
        # Default to latest
        return 'v2'
    
    def _transform_request(self, request: dict, version: str) -> dict:
        """Transform request from client format to internal format."""
        transformer = self.transformers.get(version)
        if transformer:
            return transformer.transform_request(request)
        return request
    
    def _transform_response(self, response: dict, version: str) -> dict:
        """Transform response from internal format to client format."""
        transformer = self.transformers.get(version)
        if transformer:
            return transformer.transform_response(response)
        return response


class APITransformer:
    """Transform data between API versions."""
    
    def transform_request(self, request: dict) -> dict:
        """Transform request to internal format."""
        # Example: v1 uses "user_name", internal uses "username"
        if "user_name" in request:
            request["username"] = request.pop("user_name")
        return request
    
    def transform_response(self, response: dict) -> dict:
        """Transform response to client format."""
        # Example: internal uses "username", v1 expects "user_name"
        if "username" in response:
            response["user_name"] = response.pop("username")
        return response


# Example usage
def example_api_v1_handler(request: dict) -> dict:
    """Handler for API v1."""
    return {"user_name": "John", "email": "john@example.com"}


def example_api_v2_handler(request: dict) -> dict:
    """Handler for API v2 with new fields."""
    return {
        "username": "John",
        "email": "john@example.com",
        "created_at": "2024-01-01T00:00:00Z",  # New field
        "profile_url": "/users/john"  # New field
    }


# ============================================================================
# 5. SAGA PATTERN FOR DISTRIBUTED TRANSACTIONS
# ============================================================================

class SagaOrchestrator:
    """
    Saga pattern for distributed transactions across multiple services.
    
    Ensures data consistency without distributed locks.
    When one step fails, compensating transactions rollback previous steps.
    """
    
    def __init__(self):
        self.saga_log = []  # Log all saga steps
    
    def execute_saga(self, saga_definition: list) -> dict:
        """
        Execute saga with automatic compensation on failure.
        
        saga_definition: [
            {
                "step": "reserve_inventory",
                "service": "inventory-service",
                "compensate": "release_inventory"
            },
            {
                "step": "charge_payment",
                "service": "payment-service",
                "compensate": "refund_payment"
            },
            {
                "step": "create_order",
                "service": "order-service",
                "compensate": "cancel_order"
            }
        ]
        """
        completed_steps = []
        
        try:
            # Execute forward steps
            for step_def in saga_definition:
                result = self._execute_step(step_def)
                
                if not result["success"]:
                    raise Exception(f"Step {step_def['step']} failed")
                
                completed_steps.append(step_def)
                self.saga_log.append({
                    "step": step_def["step"],
                    "status": "completed",
                    "result": result
                })
            
            return {"success": True, "message": "Saga completed successfully"}
        
        except Exception as e:
            # Execute compensating transactions in reverse order
            for step_def in reversed(completed_steps):
                self._compensate_step(step_def)
                
                self.saga_log.append({
                    "step": step_def["compensate"],
                    "status": "compensated"
                })
            
            return {
                "success": False,
                "message": f"Saga failed: {str(e)}",
                "compensated": True
            }
    
    def _execute_step(self, step_def: dict) -> dict:
        """Execute saga step."""
        service = step_def["service"]
        step = step_def["step"]
        
        # Call service to execute step
        # In production, make HTTP call to service
        
        return {"success": True, "data": {}}
    
    def _compensate_step(self, step_def: dict):
        """Execute compensating transaction."""
        service = step_def["service"]
        compensate_action = step_def["compensate"]
        
        # Call service to compensate
        # In production, make HTTP call to service


if __name__ == "__main__":
    print("Advanced Scalability & Integration Patterns")
    print("=" * 60)
    print()
    print("1. Load Balancing (horizontal scaling)")
    print("2. Database Replication (high availability)")
    print("3. Message Queues (system decoupling)")
    print("4. API Versioning (backward compatibility)")
    print("5. Saga Pattern (distributed transactions)")
    print()
    print("These patterns enable multiple systems to work together")
    print("while maintaining compatibility, scalability, and performance.")
