# Deployment Architecture

## Diagram

```mermaid
graph TB
    subgraph "CDN & Edge"
        CDN[Vercel CDN<br/>Static Assets]
        Edge[Edge Functions<br/>Serverless]
    end

    subgraph "Frontend Layer"
        Vercel[Vercel<br/>Next.js Frontend]
        FrontendLB[Load Balancer<br/>Optional]
    end

    subgraph "Backend Layer"
        BackendLB[Load Balancer<br/>nginx/Cloud LB]
        Backend1[Backend Instance 1<br/>FastAPI Docker]
        Backend2[Backend Instance 2<br/>FastAPI Docker]
        Backend3[Backend Instance N<br/>FastAPI Docker]
    end

    subgraph "Database Layer"
        Supabase[(Supabase PostgreSQL<br/>Primary)]
        SupabaseReplica[(Supabase Read Replica<br/>Optional)]
        ConnectionPool[Connection Pool<br/>PgBouncer]
    end

    subgraph "Vector Store Layer"
        QdrantCloud[Qdrant Cloud<br/>Managed]
        QdrantCluster[Qdrant Cluster<br/>Self-Hosted Optional]
    end

    subgraph "Storage Layer"
        CloudStorage[Cloud Storage<br/>S3/GCS/Azure Blob]
        LocalStorage[Local Storage<br/>Development]
    end

    subgraph "Cache Layer"
        Redis[Redis Cluster<br/>Distributed Cache]
        SQLite[SQLite Cache<br/>Local/Per Instance]
    end

    subgraph "Monitoring Layer"
        Monitoring[Monitoring Service<br/>LangSmith/Datadog]
        Logging[Logging Service<br/>Structured Logs]
        Alerts[Alerting Service<br/>PagerDuty/etc]
    end

    User[Users] -->|HTTPS| CDN
    CDN -->|Static Assets| Vercel
    CDN -->|API Calls| Edge
    Edge -->|API Calls| BackendLB
    Vercel -->|API Calls| BackendLB
    FrontendLB -->|Load Balance| Vercel

    BackendLB -->|Route| Backend1
    BackendLB -->|Route| Backend2
    BackendLB -->|Route| Backend3

    Backend1 -->|Queries| ConnectionPool
    Backend2 -->|Queries| ConnectionPool
    Backend3 -->|Queries| ConnectionPool
    ConnectionPool -->|Read/Write| Supabase
    ConnectionPool -->|Read Only| SupabaseReplica

    Backend1 -->|Vector Search| QdrantCloud
    Backend2 -->|Vector Search| QdrantCloud
    Backend3 -->|Vector Search| QdrantCloud
    QdrantCloud -->|Backup| QdrantCluster

    Backend1 -->|Read/Write| CloudStorage
    Backend2 -->|Read/Write| CloudStorage
    Backend3 -->|Read/Write| CloudStorage

    Backend1 -->|Cache| Redis
    Backend2 -->|Cache| Redis
    Backend3 -->|Cache| Redis
    Backend1 -->|Local Cache| SQLite
    Backend2 -->|Local Cache| SQLite
    Backend3 -->|Local Cache| SQLite

    Backend1 -->|Metrics| Monitoring
    Backend2 -->|Metrics| Monitoring
    Backend3 -->|Metrics| Monitoring
    Backend1 -->|Logs| Logging
    Backend2 -->|Logs| Logging
    Backend3 -->|Logs| Logging
    Monitoring -->|Alerts| Alerts

    style Vercel fill:#000000
    style BackendLB fill:#009688
    style Supabase fill:#3ecf8e
    style QdrantCloud fill:#00a8ff
    style CloudStorage fill:#ff9900
    style Redis fill:#dc382d
    style Monitoring fill:#ff6b6b
```

## Deployment Components

### Frontend Layer

**Vercel (Recommended)**:
- **Service**: Vercel for Next.js deployment
- **Features**: Zero-config, automatic HTTPS, CDN, edge functions
- **Cost**: $0-20/month (free tier for small scale)
- **Scaling**: Automatic scaling
- **CDN**: Global CDN included

**Alternative**: Netlify, AWS Amplify, self-hosted

### Backend Layer

**Docker Containers**:
- **Service**: FastAPI backend in Docker containers
- **Hosting**: VPS (DigitalOcean, Linode) or Cloud (AWS, GCP, Azure)
- **Instances**: 2-3 instances for redundancy
- **Cost**: $50-200/month (depending on scale)
- **Scaling**: Horizontal scaling (add more instances)

**Load Balancer**:
- **Service**: nginx or cloud load balancer (AWS ALB, GCP LB)
- **Purpose**: Distribute traffic across backend instances
- **Features**: Health checks, SSL termination, routing

### Database Layer

**Supabase (Primary)**:
- **Service**: Supabase cloud PostgreSQL
- **Tier**: Pro ($25/month) to Team ($599/month)
- **Features**: Automatic backups, read replicas, connection pooling
- **Scaling**: Vertical and horizontal (read replicas)

**Connection Pooling**:
- **Service**: PgBouncer or Supabase connection pooling
- **Purpose**: Manage database connections efficiently
- **Benefits**: Reduced connection overhead, better performance

### Vector Store Layer

**Qdrant Cloud (Recommended)**:
- **Service**: Managed Qdrant cloud service
- **Tier**: Starter ($25/month) to Production (custom)
- **Features**: Auto-scaling, managed infrastructure
- **Scaling**: Automatic scaling

**Alternative**: Self-hosted Qdrant cluster (Docker/Kubernetes)

### Storage Layer

**Cloud Storage**:
- **Service**: AWS S3, GCS, Azure Blob Storage
- **Purpose**: User files (audio, text answers)
- **Cost**: $10-50/month (depending on storage)
- **Features**: CDN integration, backup, versioning

**Alternative**: Local storage (development only)

### Cache Layer

**Redis Cluster (Production)**:
- **Service**: Redis Cloud or self-hosted Redis cluster
- **Purpose**: Distributed caching
- **Cost**: $20-100/month
- **Features**: High availability, distributed caching

**SQLite Cache (Development)**:
- **Service**: Local SQLite cache per instance
- **Purpose**: LLM response caching
- **Cost**: $0 (local)
- **Features**: Simple, no infrastructure needed

### Monitoring Layer

**Monitoring Service**:
- **Service**: LangSmith, Datadog, New Relic, etc.
- **Purpose**: Application performance monitoring
- **Cost**: $20-100/month
- **Features**: Metrics, traces, alerts

**Logging Service**:
- **Service**: Structured logging (local or cloud)
- **Purpose**: Application logs, audit logs
- **Cost**: $0-50/month
- **Features**: Log aggregation, search, retention

**Alerting Service**:
- **Service**: PagerDuty, Opsgenie, etc.
- **Purpose**: Critical alerts and notifications
- **Cost**: $0-50/month
- **Features**: On-call management, escalation

## Deployment Scenarios

### Small Scale (100 users)

**Architecture**:
- Frontend: Vercel (free tier)
- Backend: 1 Docker instance on VPS ($10/month)
- Database: Supabase (free tier)
- Vector Store: Qdrant local Docker (free)
- Storage: Local storage (free)
- Cache: SQLite (local, free)

**Total Cost**: $10/month

### Medium Scale (1,000 users)

**Architecture**:
- Frontend: Vercel (free tier)
- Backend: 2-3 Docker instances on VPS ($50-100/month)
- Database: Supabase Pro ($25/month)
- Vector Store: Qdrant Cloud ($25/month)
- Storage: Cloud storage ($10/month)
- Cache: Redis Cloud ($20/month)
- Monitoring: Basic monitoring ($10/month)

**Total Cost**: $140-190/month

### Large Scale (10,000 users)

**Architecture**:
- Frontend: Vercel Pro ($20/month)
- Backend: 5-10 Docker instances on cloud ($200-500/month)
- Database: Supabase Team ($599/month)
- Vector Store: Qdrant Cloud Production ($100/month)
- Storage: Cloud storage ($50/month)
- Cache: Redis Cluster ($50/month)
- Monitoring: Full monitoring ($50/month)
- Load Balancer: Cloud load balancer ($20/month)

**Total Cost**: $1,089-1,389/month

## Deployment Steps

1. **Setup Infrastructure**:
   - Create Vercel account, deploy frontend
   - Setup VPS or cloud instances for backend
   - Create Supabase project
   - Setup Qdrant Cloud account
   - Setup cloud storage

2. **Configure Backend**:
   - Build Docker images
   - Deploy to VPS/cloud
   - Setup load balancer
   - Configure environment variables
   - Setup health checks

3. **Configure Database**:
   - Run database schema
   - Setup RLS policies
   - Configure connection pooling
   - Setup read replicas (if needed)

4. **Configure Monitoring**:
   - Setup monitoring service
   - Configure logging
   - Setup alerting
   - Configure dashboards

5. **Testing**:
   - Load testing
   - Security testing
   - Performance testing
   - Disaster recovery testing

## Key Features

- **Scalable Architecture**: Horizontal scaling support
- **High Availability**: Multiple instances, redundancy
- **Cost-Effective**: Optimized for cost at each scale
- **Monitoring**: Comprehensive monitoring and alerting
- **Security**: HTTPS, encryption, security headers
- **Performance**: CDN, caching, connection pooling

