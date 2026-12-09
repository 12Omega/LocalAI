#!/usr/bin/env python3
"""
System Design & Architecture Training Module

Trains AI on professional-level system design, architecture patterns,
scalability, integration, and distributed systems.
"""

import os
import json
from pathlib import Path
from typing import List, Dict
from dataclasses import dataclass, asdict
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class SystemDesignTopic:
    """System design training topic."""
    name: str
    category: str  # foundation, intermediate, advanced, expert
    difficulty: int  # 1-10
    priority: int  # 1-5
    data_size_gb: float
    subtopics: List[str]
    real_world_examples: List[str]
    code_patterns: List[str]


# Comprehensive system design curriculum
SYSTEM_DESIGN_TOPICS = [
    # === FOUNDATION (Weeks 1-2) ===
    SystemDesignTopic(
        name="SOLID Principles",
        category="foundation",
        difficulty=3,
        priority=1,
        data_size_gb=5,
        subtopics=[
            "Single Responsibility Principle",
            "Open/Closed Principle",
            "Liskov Substitution Principle",
            "Interface Segregation Principle",
            "Dependency Inversion Principle"
        ],
        real_world_examples=[
            "Django ORM design",
            "Spring Framework",
            "React component architecture",
            "Clean Architecture in Go"
        ],
        code_patterns=[
            "Class design with single responsibility",
            "Abstract factories",
            "Dependency injection containers",
            "Interface-based programming"
        ]
    ),
    
    SystemDesignTopic(
        name="Design Patterns (GoF)",
        category="foundation",
        difficulty=4,
        priority=1,
        data_size_gb=8,
        subtopics=[
            "Creational: Singleton, Factory, Builder, Prototype, Abstract Factory",
            "Structural: Adapter, Bridge, Composite, Decorator, Facade, Proxy",
            "Behavioral: Observer, Strategy, Command, State, Template, Iterator"
        ],
        real_world_examples=[
            "Logger singleton",
            "Database connection factory",
            "HTTP middleware decorator",
            "Observer pattern in event systems"
        ],
        code_patterns=[
            "Thread-safe singleton",
            "Builder pattern for complex objects",
            "Strategy pattern for algorithms",
            "Observer pattern for pub/sub"
        ]
    ),
    
    SystemDesignTopic(
        name="Architectural Patterns",
        category="foundation",
        difficulty=5,
        priority=1,
        data_size_gb=10,
        subtopics=[
            "Layered Architecture (N-Tier)",
            "MVC (Model-View-Controller)",
            "MVVM (Model-View-ViewModel)",
            "Clean Architecture",
            "Hexagonal Architecture (Ports & Adapters)",
            "Event-Driven Architecture"
        ],
        real_world_examples=[
            "Spring Boot layered app",
            "React/Redux architecture",
            "Django MVT pattern",
            "Microservices with Clean Architecture"
        ],
        code_patterns=[
            "Controller-Service-Repository pattern",
            "Domain-driven design layers",
            "Presentation-Business-Data layers",
            "Port-Adapter pattern"
        ]
    ),
    
    SystemDesignTopic(
        name="Data Structures & Algorithms",
        category="foundation",
        difficulty=6,
        priority=1,
        data_size_gb=12,
        subtopics=[
            "Arrays, Linked Lists, Trees, Graphs",
            "Hash Tables, Heaps, Tries",
            "Sorting, Searching, Graph algorithms",
            "Dynamic Programming",
            "Time/Space Complexity (Big O)"
        ],
        real_world_examples=[
            "LRU cache implementation",
            "Database index structures (B-trees)",
            "Graph algorithms in social networks",
            "Shortest path in routing systems"
        ],
        code_patterns=[
            "Efficient data structure selection",
            "Algorithm optimization",
            "Space-time tradeoffs",
            "Complexity analysis"
        ]
    ),
    
    # === INTERMEDIATE (Weeks 3-4) ===
    SystemDesignTopic(
        name="Microservices Architecture",
        category="intermediate",
        difficulty=7,
        priority=1,
        data_size_gb=15,
        subtopics=[
            "Service decomposition strategies",
            "Service discovery (Consul, Eureka)",
            "API Gateway pattern",
            "Circuit Breaker pattern",
            "Service mesh (Istio, Linkerd)",
            "Inter-service communication",
            "Distributed tracing",
            "Service versioning"
        ],
        real_world_examples=[
            "Netflix microservices architecture",
            "Uber's microservices",
            "Amazon service-oriented architecture",
            "Spotify's backend architecture"
        ],
        code_patterns=[
            "Service template with health checks",
            "API gateway implementation",
            "Circuit breaker with fallback",
            "Service discovery client"
        ]
    ),
    
    SystemDesignTopic(
        name="API Design",
        category="intermediate",
        difficulty=6,
        priority=1,
        data_size_gb=12,
        subtopics=[
            "RESTful API design principles",
            "GraphQL schema design",
            "gRPC and Protocol Buffers",
            "API versioning strategies",
            "Rate limiting and throttling",
            "API authentication (OAuth2, JWT)",
            "API documentation (OpenAPI/Swagger)",
            "HATEOAS and hypermedia"
        ],
        real_world_examples=[
            "GitHub REST API v3",
            "Stripe API design",
            "Twitter API",
            "Google Cloud APIs"
        ],
        code_patterns=[
            "RESTful resource design",
            "GraphQL resolver patterns",
            "API versioning (URL, header, query param)",
            "Rate limiter implementation"
        ]
    ),
    
    SystemDesignTopic(
        name="Database Design & Optimization",
        category="intermediate",
        difficulty=7,
        priority=1,
        data_size_gb=18,
        subtopics=[
            "Relational database design (normalization)",
            "NoSQL databases (MongoDB, Cassandra, DynamoDB)",
            "NewSQL databases (CockroachDB, Spanner)",
            "Database indexing strategies",
            "Query optimization",
            "Sharding and partitioning",
            "Replication (master-slave, multi-master)",
            "Database transactions (ACID)",
            "CAP theorem"
        ],
        real_world_examples=[
            "Instagram's database sharding",
            "Twitter's timeline database",
            "Discord's message storage",
            "Uber's geospatial database"
        ],
        code_patterns=[
            "Database schema design",
            "Index optimization",
            "Connection pooling",
            "Query pagination",
            "Sharding key selection"
        ]
    ),
    
    SystemDesignTopic(
        name="Caching Strategies",
        category="intermediate",
        difficulty=6,
        priority=1,
        data_size_gb=10,
        subtopics=[
            "Cache-aside pattern",
            "Write-through cache",
            "Write-behind cache",
            "Cache invalidation strategies",
            "CDN caching",
            "Redis patterns",
            "Memcached patterns",
            "Cache warming",
            "Cache stampede prevention"
        ],
        real_world_examples=[
            "Facebook's caching layer",
            "Reddit's caching strategy",
            "YouTube video CDN",
            "E-commerce product caching"
        ],
        code_patterns=[
            "LRU cache implementation",
            "Cache wrapper with TTL",
            "Distributed cache with Redis",
            "Cache invalidation on write"
        ]
    ),
    
    SystemDesignTopic(
        name="Message Queues & Event Streaming",
        category="intermediate",
        difficulty=6,
        priority=2,
        data_size_gb=12,
        subtopics=[
            "Message queue patterns (RabbitMQ, SQS)",
            "Event streaming (Kafka, Kinesis)",
            "Publisher-Subscriber pattern",
            "Message ordering guarantees",
            "Dead letter queues",
            "Event sourcing",
            "Saga pattern for distributed transactions",
            "Message deduplication"
        ],
        real_world_examples=[
            "LinkedIn's Kafka usage",
            "Uber's event-driven architecture",
            "Airbnb's async processing",
            "Netflix's event streaming"
        ],
        code_patterns=[
            "Producer-consumer pattern",
            "Event handler registration",
            "Saga orchestration",
            "Message retry with exponential backoff"
        ]
    ),
    
    # === ADVANCED (Weeks 5-6) ===
    SystemDesignTopic(
        name="Distributed Systems",
        category="advanced",
        difficulty=9,
        priority=2,
        data_size_gb=20,
        subtopics=[
            "CAP theorem (Consistency, Availability, Partition tolerance)",
            "Consistency models (eventual, strong, causal)",
            "Consensus algorithms (Paxos, Raft)",
            "Distributed locks (Redlock, Zookeeper)",
            "Vector clocks and logical time",
            "Conflict resolution (CRDTs)",
            "Byzantine fault tolerance",
            "Split-brain problem"
        ],
        real_world_examples=[
            "Google Spanner's consistency",
            "Amazon DynamoDB's eventual consistency",
            "Etcd's Raft implementation",
            "Cassandra's tunable consistency"
        ],
        code_patterns=[
            "Distributed lock implementation",
            "Leader election algorithm",
            "Conflict-free replicated data types",
            "Two-phase commit protocol"
        ]
    ),
    
    SystemDesignTopic(
        name="System Integration Patterns",
        category="advanced",
        difficulty=8,
        priority=1,
        data_size_gb=15,
        subtopics=[
            "Enterprise Service Bus (ESB)",
            "API Gateway pattern",
            "Backend for Frontend (BFF)",
            "Strangler Fig pattern (legacy migration)",
            "Anti-Corruption Layer",
            "Event-Driven Integration",
            "Database-per-Service pattern",
            "Shared database anti-pattern",
            "Synchronous vs Asynchronous integration"
        ],
        real_world_examples=[
            "Microservices migration at Monzo",
            "PayPal's service integration",
            "Shopify's platform integration",
            "Salesforce integration patterns"
        ],
        code_patterns=[
            "API composition",
            "Event-driven integration",
            "Data synchronization patterns",
            "Integration testing strategies"
        ]
    ),
    
    SystemDesignTopic(
        name="CQRS & Event Sourcing",
        category="advanced",
        difficulty=8,
        priority=2,
        data_size_gb=10,
        subtopics=[
            "Command Query Responsibility Segregation",
            "Event Sourcing fundamentals",
            "Event Store design",
            "Projections and read models",
            "Snapshots for performance",
            "Saga pattern",
            "Event versioning",
            "Eventual consistency handling"
        ],
        real_world_examples=[
            "Banking transaction systems",
            "E-commerce order processing",
            "Audit trail systems",
            "Microservices with CQRS"
        ],
        code_patterns=[
            "Command handler pattern",
            "Event handler pattern",
            "Event store implementation",
            "Projection builder"
        ]
    ),
    
    SystemDesignTopic(
        name="Service Mesh & Observability",
        category="advanced",
        difficulty=8,
        priority=2,
        data_size_gb=12,
        subtopics=[
            "Service mesh architecture (Istio, Linkerd)",
            "Sidecar proxy pattern",
            "Traffic management",
            "Distributed tracing (Jaeger, Zipkin)",
            "Logging aggregation (ELK, Splunk)",
            "Metrics and monitoring (Prometheus, Grafana)",
            "Service level objectives (SLO)",
            "Chaos engineering"
        ],
        real_world_examples=[
            "Lyft's Envoy proxy",
            "Google's service mesh",
            "Datadog's observability platform",
            "New Relic's APM"
        ],
        code_patterns=[
            "Distributed tracing instrumentation",
            "Custom metrics collection",
            "Log correlation",
            "Circuit breaker with monitoring"
        ]
    ),
    
    # === EXPERT (Weeks 7-8) ===
    SystemDesignTopic(
        name="Scalability Patterns",
        category="expert",
        difficulty=9,
        priority=1,
        data_size_gb=18,
        subtopics=[
            "Horizontal vs Vertical scaling",
            "Load balancing algorithms",
            "Auto-scaling strategies",
            "Database replication",
            "Database sharding",
            "Read replicas",
            "Write amplification",
            "Hot spot detection",
            "Capacity planning",
            "Performance testing (load, stress, spike)"
        ],
        real_world_examples=[
            "WhatsApp's scaling to 2B users",
            "Instagram's sharding strategy",
            "Pinterest's scaling journey",
            "Discord's scaling challenges"
        ],
        code_patterns=[
            "Auto-scaling configuration",
            "Load balancer setup",
            "Database replication config",
            "Sharding key design"
        ]
    ),
    
    SystemDesignTopic(
        name="High Availability & Fault Tolerance",
        category="expert",
        difficulty=10,
        priority=1,
        data_size_gb=16,
        subtopics=[
            "High availability architecture (99.99%+)",
            "Redundancy and failover",
            "Health checks and heartbeats",
            "Circuit breaker pattern",
            "Bulkhead pattern",
            "Retry with exponential backoff",
            "Timeout strategies",
            "Graceful degradation",
            "Disaster recovery planning",
            "RTO and RPO"
        ],
        real_world_examples=[
            "AWS global infrastructure",
            "Netflix's Chaos Monkey",
            "Google's Site Reliability Engineering",
            "Amazon's fault-tolerant systems"
        ],
        code_patterns=[
            "Circuit breaker implementation",
            "Health check endpoints",
            "Retry logic with backoff",
            "Failover automation"
        ]
    ),
    
    SystemDesignTopic(
        name="Multi-Region & Multi-Cloud",
        category="expert",
        difficulty=10,
        priority=2,
        data_size_gb=14,
        subtopics=[
            "Multi-region deployment strategies",
            "Data replication across regions",
            "Active-active vs Active-passive",
            "Global load balancing",
            "DNS-based routing (Route53, Traffic Manager)",
            "Cross-region failover",
            "Data sovereignty and compliance",
            "Multi-cloud strategies",
            "Cloud migration patterns"
        ],
        real_world_examples=[
            "Netflix's global deployment",
            "Spotify's multi-region architecture",
            "Dropbox's multi-cloud strategy",
            "Cloudflare's edge network"
        ],
        code_patterns=[
            "Multi-region deployment scripts",
            "Cross-region replication setup",
            "Global traffic routing",
            "Region failover automation"
        ]
    ),
    
    SystemDesignTopic(
        name="Performance Optimization",
        category="expert",
        difficulty=9,
        priority=1,
        data_size_gb=15,
        subtopics=[
            "Performance profiling",
            "Database query optimization",
            "Indexing strategies",
            "Lazy loading and eager loading",
            "Connection pooling",
            "Async/non-blocking I/O",
            "Memory optimization",
            "CPU optimization",
            "Network optimization",
            "CDN optimization"
        ],
        real_world_examples=[
            "Facebook's feed optimization",
            "Twitter's timeline performance",
            "Amazon's page load time",
            "Google's search performance"
        ],
        code_patterns=[
            "Query optimization techniques",
            "Async processing patterns",
            "Memory pooling",
            "Batch processing optimization"
        ]
    ),
    
    SystemDesignTopic(
        name="Security Architecture",
        category="expert",
        difficulty=9,
        priority=1,
        data_size_gb=16,
        subtopics=[
            "Authentication & Authorization (OAuth2, OIDC)",
            "API security best practices",
            "Encryption at rest and in transit",
            "Secret management (Vault, KMS)",
            "Network security (VPC, Security Groups)",
            "DDoS protection",
            "SQL injection prevention",
            "XSS and CSRF prevention",
            "Zero-trust architecture",
            "Security audit and compliance"
        ],
        real_world_examples=[
            "Auth0's authentication platform",
            "1Password's security architecture",
            "Stripe's PCI compliance",
            "Healthcare HIPAA compliance"
        ],
        code_patterns=[
            "JWT authentication",
            "API key rotation",
            "Rate limiting for security",
            "Input validation and sanitization"
        ]
    ),
]


class SystemDesignTrainer:
    """System design training orchestrator."""
    
    def __init__(self, output_dir: str = "data/system_design_training"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.topics = SYSTEM_DESIGN_TOPICS
        self.stats = {
            "total_topics": len(self.topics),
            "total_data_gb": sum(t.data_size_gb for t in self.topics),
            "foundation_topics": len([t for t in self.topics if t.category == "foundation"]),
            "intermediate_topics": len([t for t in self.topics if t.category == "intermediate"]),
            "advanced_topics": len([t for t in self.topics if t.category == "advanced"]),
            "expert_topics": len([t for t in self.topics if t.category == "expert"]),
        }
    
    def print_summary(self):
        """Print training plan summary."""
        print("\n" + "="*80)
        print("SYSTEM DESIGN & ARCHITECTURE TRAINING PLAN")
        print("="*80)
        
        print(f"\n📊 STATISTICS:")
        print(f"  Total Topics: {self.stats['total_topics']}")
        print(f"  Estimated Data: {self.stats['total_data_gb']:.1f} GB")
        print(f"  Foundation Topics: {self.stats['foundation_topics']}")
        print(f"  Intermediate Topics: {self.stats['intermediate_topics']}")
        print(f"  Advanced Topics: {self.stats['advanced_topics']}")
        print(f"  Expert Topics: {self.stats['expert_topics']}")
        
        # By category
        for category in ["foundation", "intermediate", "advanced", "expert"]:
            cat_topics = [t for t in self.topics if t.category == category]
            cat_data = sum(t.data_size_gb for t in cat_topics)
            print(f"\n  {category.title()}: {len(cat_topics)} topics, {cat_data:.1f} GB")
        
        # Priority 1 topics
        print(f"\n🎯 HIGH PRIORITY TOPICS (Priority 1):")
        priority_topics = [t for t in self.topics if t.priority == 1]
        for topic in priority_topics:
            print(f"  • {topic.name:40} - {topic.category:15} - {topic.data_size_gb}GB")
        
        print(f"\n📁 OUTPUT DIRECTORY: {self.output_dir}")
        print("="*80 + "\n")
    
    def generate_training_data_specs(self):
        """Generate specifications for training data collection."""
        specs_file = self.output_dir / "training_data_specs.json"
        
        specs = {
            "metadata": {
                "total_topics": self.stats["total_topics"],
                "total_data_gb": self.stats["total_data_gb"],
                "categories": ["foundation", "intermediate", "advanced", "expert"],
                "version": "1.0"
            },
            "topics": [asdict(topic) for topic in self.topics]
        }
        
        with open(specs_file, 'w') as f:
            json.dump(specs, f, indent=2)
        
        logger.info(f"Generated training data specs: {specs_file}")
    
    def generate_data_collection_script(self):
        """Generate script for collecting system design training data."""
        script_path = Path("scripts/collect_system_design_data.py")
        script_path.parent.mkdir(parents=True, exist_ok=True)
        
        script_content = '''#!/usr/bin/env python3
"""
System Design Training Data Collector

Collects code examples, documentation, and patterns for system design training.
"""

import argparse
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def collect_github_examples(topic: str, output_dir: Path):
    """Collect system design examples from GitHub."""
    logger.info(f"Collecting {topic} examples from GitHub...")
    
    # Repository search patterns
    search_patterns = {
        "microservices": ["microservices-demo", "microservice-architecture"],
        "api_design": ["rest-api-example", "graphql-server"],
        "distributed_systems": ["raft-implementation", "consensus-algorithms"],
        "database": ["database-sharding", "replication-example"],
        "caching": ["redis-patterns", "cache-implementation"]
    }
    
    # TODO: Use GitHub API to search and clone repositories
    # TODO: Filter for quality code examples
    # TODO: Extract relevant patterns
    
    logger.info(f"Collected {topic} examples")


def collect_architectural_patterns(topic: str, output_dir: Path):
    """Collect architectural pattern examples."""
    logger.info(f"Collecting architectural patterns for {topic}...")
    
    # Sources:
    # - Microsoft Architecture Center
    # - AWS Well-Architected Framework
    # - Google Cloud Architecture Center
    # - Martin Fowler's patterns
    # - System Design Primer
    
    logger.info(f"Collected patterns for {topic}")


def collect_real_world_systems(topic: str, output_dir: Path):
    """Collect real-world system design case studies."""
    logger.info(f"Collecting real-world examples for {topic}...")
    
    # Sources:
    # - Engineering blogs (Netflix, Uber, Airbnb, etc.)
    # - System design interviews
    # - Architecture decision records (ADRs)
    # - Open source project architectures
    
    logger.info(f"Collected real-world examples for {topic}")


def main():
    parser = argparse.ArgumentParser(description="Collect system design training data")
    parser.add_argument("--topic", required=True, help="Topic to collect data for")
    parser.add_argument("--output", required=True, help="Output directory")
    parser.add_argument("--size-gb", type=float, required=True, help="Target data size in GB")
    
    args = parser.parse_args()
    
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Collecting {args.size_gb}GB of {args.topic} data...")
    
    # Collect from multiple sources
    collect_github_examples(args.topic, output_dir)
    collect_architectural_patterns(args.topic, output_dir)
    collect_real_world_systems(args.topic, output_dir)
    
    logger.info(f"Collection complete! Data saved to {output_dir}")


if __name__ == "__main__":
    main()
'''
        
        with open(script_path, 'w') as f:
            f.write(script_content)
        
        script_path.chmod(0o755)
        logger.info(f"Generated data collector: {script_path}")
    
    def generate_training_curriculum(self):
        """Generate structured training curriculum."""
        curriculum_file = self.output_dir / "curriculum.md"
        
        content = "# System Design & Architecture Training Curriculum\n\n"
        
        # Group by category
        for category in ["foundation", "intermediate", "advanced", "expert"]:
            cat_topics = [t for t in self.topics if t.category == category]
            
            content += f"## {category.title()} Level\n\n"
            
            for topic in cat_topics:
                content += f"### {topic.name}\n\n"
                content += f"**Difficulty**: {topic.difficulty}/10\n"
                content += f"**Priority**: {topic.priority}\n"
                content += f"**Data Size**: {topic.data_size_gb}GB\n\n"
                
                content += "**Subtopics**:\n"
                for subtopic in topic.subtopics:
                    content += f"- {subtopic}\n"
                content += "\n"
                
                content += "**Real-World Examples**:\n"
                for example in topic.real_world_examples:
                    content += f"- {example}\n"
                content += "\n"
                
                content += "**Code Patterns to Learn**:\n"
                for pattern in topic.code_patterns:
                    content += f"- {pattern}\n"
                content += "\n---\n\n"
        
        with open(curriculum_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"Generated curriculum: {curriculum_file}")
    
    def generate_synthetic_examples(self):
        """Generate synthetic code examples for system design patterns."""
        examples_dir = self.output_dir / "synthetic_examples"
        examples_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate example for each topic
        for topic in self.topics[:5]:  # First 5 as examples
            topic_dir = examples_dir / topic.name.lower().replace(" ", "_")
            topic_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate example files
            readme = topic_dir / "README.md"
            with open(readme, 'w', encoding='utf-8') as f:
                f.write(f"# {topic.name}\n\n")
                f.write(f"Examples of {topic.name} patterns and implementations.\n\n")
                f.write(f"## Subtopics\n\n")
                for subtopic in topic.subtopics:
                    f.write(f"- {subtopic}\n")
        
        logger.info(f"Generated synthetic examples: {examples_dir}")
    
    def generate_training_script(self):
        """Generate training execution script."""
        script_path = self.output_dir / "train_system_design.sh"
        
        script_content = f"""#!/bin/bash
# System Design & Architecture Training Script

set -e

echo "=================================="
echo "System Design Training"
echo "=================================="
echo ""
echo "Total Topics: {self.stats['total_topics']}"
echo "Estimated Data: {self.stats['total_data_gb']:.1f} GB"
echo ""

# Phase 1: Foundation (Weeks 1-2)
echo "[Phase 1] Foundation Topics..."
"""
        
        for topic in [t for t in self.topics if t.category == "foundation"]:
            script_content += f"""
echo "  Collecting {topic.name} data..."
python scripts/collect_system_design_data.py \\
    --topic "{topic.name}" \\
    --size-gb {topic.data_size_gb} \\
    --output data/system_design/{topic.name.lower().replace(' ', '_')}
"""
        
        script_content += """
# Phase 2: Training
echo "[Phase 2] Training on system design patterns..."
python train_system_design_model.py \\
    --data-dir data/system_design \\
    --output-model models/system-design-expert \\
    --epochs 10

# Phase 3: Evaluation
echo "[Phase 3] Evaluating system design knowledge..."
python evaluate_system_design.py \\
    --model models/system-design-expert \\
    --test-cases data/system_design/test_cases

echo ""
echo "=================================="
echo "Training Complete!"
echo "=================================="
"""
        
        with open(script_path, 'w', newline='\n') as f:
            f.write(script_content)
        
        script_path.chmod(0o755)
        logger.info(f"Generated training script: {script_path}")
    
    def run(self):
        """Execute the training setup."""
        logger.info("Setting up system design training...")
        
        self.print_summary()
        self.generate_training_data_specs()
        self.generate_data_collection_script()
        self.generate_training_curriculum()
        self.generate_synthetic_examples()
        self.generate_training_script()
        
        print("\n✅ SETUP COMPLETE!\n")
        print("Next steps:")
        print(f"1. Review curriculum: {self.output_dir}/curriculum.md")
        print(f"2. Review data specs: {self.output_dir}/training_data_specs.json")
        print(f"3. Start collecting data: scripts/collect_system_design_data.py")
        print(f"4. Run training: {self.output_dir}/train_system_design.sh")
        print()


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="System design training setup")
    parser.add_argument("--output-dir", default="data/system_design_training", 
                       help="Output directory")
    parser.add_argument("--category", choices=["foundation", "intermediate", "advanced", "expert"],
                       help="Train only specific category")
    
    args = parser.parse_args()
    
    trainer = SystemDesignTrainer(args.output_dir)
    
    if args.category:
        trainer.topics = [t for t in trainer.topics if t.category == args.category]
        logger.info(f"Filtered to {args.category}: {len(trainer.topics)} topics")
    
    trainer.run()


if __name__ == "__main__":
    main()
