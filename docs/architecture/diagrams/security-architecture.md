# Security Architecture

## Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        User[User Browser]
        Frontend[Next.js Frontend]
    end

    subgraph "Authentication Layer"
        SupabaseAuth[Supabase Auth]
        JWTValidator[JWT Validator]
        SessionManager[Session Manager]
    end

    subgraph "API Security Layer"
        RateLimiter[Rate Limiter<br/>slowapi]
        CORS[CORS Middleware]
        SecurityHeaders[Security Headers]
        InputValidator[Input Validator<br/>Guardrails]
    end

    subgraph "Data Security Layer"
        RLS[Row Level Security<br/>RLS Policies]
        Encryption[Encryption<br/>At Rest & In Transit]
        APIKeyEncryption[API Key Encryption]
        DataIsolation[Data Isolation<br/>User-Scoped Queries]
    end

    subgraph "Guardrails Layer"
        PIIDetection[PII Detection<br/>Regex Patterns]
        ProfanityFilter[Profanity Filter<br/>Word List]
        OutputValidation[Output Validation<br/>Structure Check]
        FactualityCheck[Factuality Guardrails<br/>RAG Validation]
    end

    subgraph "Monitoring Layer"
        AuditLogs[Audit Logs]
        ViolationTracking[Violation Tracking]
        SecurityMetrics[Security Metrics]
    end

    User -->|1. Login Request| Frontend
    Frontend -->|2. Auth Request| SupabaseAuth
    SupabaseAuth -->|3. Validate Credentials| SupabaseAuth
    SupabaseAuth -->|4. Generate JWT| JWTValidator
    JWTValidator -->|5. JWT Token| Frontend
    Frontend -->|6. Store Token| User

    User -->|7. API Request| Frontend
    Frontend -->|8. Request with JWT| RateLimiter
    RateLimiter -->|9. Check Rate Limit| RateLimiter
    RateLimiter -->|10. Validate CORS| CORS
    CORS -->|11. Check Headers| SecurityHeaders
    SecurityHeaders -->|12. Validate JWT| JWTValidator
    JWTValidator -->|13. Extract User ID| SessionManager
    SessionManager -->|14. Validate Session| SessionManager
    SessionManager -->|15. Validate Input| InputValidator

    InputValidator -->|16. PII Check| PIIDetection
    PIIDetection -->|17. Pattern Match| PIIDetection
    InputValidator -->|18. Profanity Check| ProfanityFilter
    ProfanityFilter -->|19. Word List Check| ProfanityFilter
    InputValidator -->|20. Log Violations| ViolationTracking
    ViolationTracking -->|21. Track Metrics| SecurityMetrics

    InputValidator -->|22. Valid Request| RLS
    RLS -->|23. Apply RLS Policies| RLS
    RLS -->|24. User-Scoped Query| DataIsolation
    DataIsolation -->|25. Encrypted Query| Encryption
    Encryption -->|26. Encrypted Response| DataIsolation
    DataIsolation -->|27. User Data Only| RLS

    RLS -->|28. Process Request| OutputValidation
    OutputValidation -->|29. Validate Structure| OutputValidation
    OutputValidation -->|30. Factuality Check| FactualityCheck
    FactualityCheck -->|31. RAG Validation| FactualityCheck
    OutputValidation -->|32. Log Output| AuditLogs
    AuditLogs -->|33. Security Events| SecurityMetrics

    style SupabaseAuth fill:#3ecf8e
    style JWTValidator fill:#ffd93d
    style RateLimiter fill:#ff6b6b
    style RLS fill:#009688
    style Encryption fill:#00a8ff
    style PIIDetection fill:#ff6b6b
    style ProfanityFilter fill:#ff6b6b
```

## Security Layers

### 1. Authentication Layer

**Components**:
- **Supabase Auth**: User authentication, password hashing
- **JWT Validator**: JWT token validation, user extraction
- **Session Manager**: Session validation, expiration handling

**Features**:
- Secure password hashing (bcrypt)
- JWT token-based authentication
- Session management
- Token expiration
- Refresh token support

### 2. API Security Layer

**Components**:
- **Rate Limiter**: API rate limiting (slowapi)
- **CORS Middleware**: Cross-origin resource sharing
- **Security Headers**: Security headers (CSP, HSTS, etc.)
- **Input Validator**: Input validation (guardrails)

**Features**:
- Rate limiting (prevents abuse)
- CORS protection
- Security headers
- Input validation before processing

### 3. Data Security Layer

**Components**:
- **Row Level Security (RLS)**: Database-level access control
- **Encryption**: Data encryption at rest and in transit
- **API Key Encryption**: Encrypted storage of user API keys
- **Data Isolation**: User-scoped queries

**Features**:
- RLS policies ensure users can only access their own data
- Encryption at rest (Supabase)
- Encryption in transit (HTTPS/TLS)
- Encrypted API key storage
- User-scoped database queries

### 4. Guardrails Layer

**Components**:
- **PII Detection**: Regex-based PII detection
- **Profanity Filter**: Word list-based profanity filtering
- **Output Validation**: Structured output validation
- **Factuality Check**: RAG feedback factuality validation

**Features**:
- PII detection (email, phone, SSN, credit card)
- Profanity filtering
- Output structure validation
- Factuality checks for RAG responses

### 5. Monitoring Layer

**Components**:
- **Audit Logs**: Security event logging
- **Violation Tracking**: Guardrails violation tracking
- **Security Metrics**: Security metrics and statistics

**Features**:
- Comprehensive audit logging
- Violation tracking and statistics
- Security metrics monitoring
- Alerting for critical violations

## Security Features

### Authentication & Authorization

- **Supabase Auth**: Secure authentication with password hashing
- **JWT Tokens**: Stateless authentication tokens
- **RLS Policies**: Database-level access control
- **User-Scoped Queries**: All queries filtered by user_id

### Input Validation

- **Guardrails**: PII detection, profanity filtering
- **Input Sanitization**: Input cleaning and validation
- **Rate Limiting**: API abuse prevention
- **CORS Protection**: Cross-origin request protection

### Data Protection

- **Encryption**: At rest (Supabase) and in transit (HTTPS)
- **API Key Encryption**: Encrypted storage of user API keys
- **Data Isolation**: User data isolated at database level
- **Backup Encryption**: Encrypted backups

### Output Validation

- **Structure Validation**: Validates evaluation output structure
- **Factuality Checks**: Validates RAG feedback factuality
- **PII Detection**: Detects PII in output
- **Quality Checks**: Ensures output quality

### Monitoring & Auditing

- **Audit Logs**: All security events logged
- **Violation Tracking**: Guardrails violations tracked
- **Security Metrics**: Security statistics and monitoring
- **Alerting**: Alerts for critical security events

## Security Best Practices

1. **Defense in Depth**: Multiple security layers
2. **Least Privilege**: Users can only access their own data
3. **Input Validation**: All inputs validated
4. **Output Validation**: All outputs validated
5. **Encryption**: Data encrypted at rest and in transit
6. **Monitoring**: Comprehensive security monitoring
7. **Audit Logging**: All security events logged
8. **Regular Updates**: Security updates applied regularly

## Compliance Considerations

- **GDPR**: Data protection, user rights, encryption
- **CCPA**: Privacy rights, data protection
- **SOC 2**: Security controls, monitoring, auditing
- **HIPAA**: Healthcare data protection (if applicable)

