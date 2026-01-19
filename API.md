# Decision Memory OS - API Documentation

## Base URL

Development: `http://localhost:8000`
Production: `https://api.decision-memory.com` (when deployed)

## Authentication

Currently disabled for development. For production:

```
Authorization: Bearer <JWT_TOKEN>
```

## Response Format

All responses are JSON:

```json
{
  "data": {},
  "error": null,
  "timestamp": "2024-01-15T10:00:00Z"
}
```

## Endpoints

### Health Check

**GET** `/health`

Check API status.

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy"
}
```

---

### Users

#### Create User

**POST** `/api/users`

Create a new user.

```bash
curl -X POST http://localhost:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "name": "John Doe",
    "avatar_url": "https://example.com/avatar.jpg"
  }'
```

Request body:
- `email` (string, required): User email
- `name` (string, required): User name
- `avatar_url` (string, optional): Avatar URL

Response (200):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "john@example.com",
  "name": "John Doe",
  "avatar_url": "https://example.com/avatar.jpg",
  "created_at": "2024-01-15T10:00:00Z"
}
```

#### Get User

**GET** `/api/users/{user_id}`

Get user by ID.

```bash
curl http://localhost:8000/api/users/550e8400-e29b-41d4-a716-446655440000
```

Response (200):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "john@example.com",
  "name": "John Doe",
  "created_at": "2024-01-15T10:00:00Z"
}
```

---

### Decisions

#### Create Decision

**POST** `/api/decisions?user_id={user_id}`

Create a new decision.

```bash
curl -X POST "http://localhost:8000/api/decisions?user_id=550e8400-e29b-41d4-a716-446655440000" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Migrate to Kubernetes",
    "context": "Our infrastructure is scaling rapidly and we need better orchestration",
    "chosen_option": {
      "description": "Adopt Kubernetes with managed EKS",
      "pros": [
        "Excellent auto-scaling",
        "Large community",
        "AWS-native integration"
      ],
      "cons": [
        "Steep learning curve",
        "Operational complexity"
      ],
      "reasoning": "Best balance of power and managed service"
    },
    "rejected_options": [
      {
        "description": "Stay with Docker Compose",
        "pros": ["Simple", "Known"],
        "cons": ["No auto-scaling", "Limited networking"]
      }
    ],
    "confidence": 0.85,
    "tags": ["infrastructure", "devops", "2024"],
    "assumptions": [
      {
        "statement": "Team can learn Kubernetes in 2 months",
        "conditions": {},
        "valid_until": "2024-03-15T00:00:00Z",
        "watchers": [
          {
            "type": "DATE",
            "check_date": "2024-03-15T00:00:00Z"
          }
        ]
      }
    ]
  }'
```

Request body:
- `title` (string, required)
- `context` (string, required)
- `chosen_option` (object, required)
- `rejected_options` (array, optional)
- `confidence` (number 0-1, optional, default: 0.5)
- `tags` (array, optional)
- `assumptions` (array, optional)

Response (200): Decision object

#### List Decisions

**GET** `/api/decisions?skip=0&limit=20&status=ACTIVE&tags=infrastructure`

List decisions with optional filtering.

```bash
curl "http://localhost:8000/api/decisions?limit=10&status=ACTIVE"
```

Query parameters:
- `user_id` (UUID, optional): Filter by owner
- `status` (string array, optional): ACTIVE, INVALIDATED, SUPERSEDED
- `tags` (string array, optional): Filter by tags
- `skip` (integer, optional, default: 0)
- `limit` (integer, optional, default: 20, max: 100)

Response (200):
```json
{
  "total": 42,
  "items": [...],
  "skip": 0,
  "limit": 20
}
```

#### Get Decision

**GET** `/api/decisions/{decision_id}`

Get decision with full history.

```bash
curl http://localhost:8000/api/decisions/550e8400-e29b-41d4-a716-446655440000
```

Response (200):
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "title": "Migrate to Kubernetes",
  "context": "...",
  "chosen_option": {...},
  "rejected_options": [...],
  "confidence": 0.85,
  "status": "ACTIVE",
  "created_at": "2024-01-15T10:00:00Z",
  "owner": {...},
  "assumptions": [...],
  "events": [...]
}
```

#### Update Decision

**PUT** `/api/decisions/{decision_id}?user_id={user_id}`

Update a decision.

```bash
curl -X PUT "http://localhost:8000/api/decisions/550e8400-e29b-41d4-a716-446655440000?user_id=user-123" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Migrate to EKS - Updated",
    "confidence": 0.9,
    "status": "ACTIVE"
  }'
```

Request body: Any fields to update (all optional)

Response (200): Updated decision object

#### Invalidate Decision

**POST** `/api/decisions/{decision_id}/invalidate?user_id={user_id}&reason=Market+changed`

Mark a decision as invalidated.

```bash
curl -X POST "http://localhost:8000/api/decisions/550e8400-e29b-41d4-a716-446655440000/invalidate?user_id=user-123&reason=We%20chose%20Docker%20Swarm%20instead"
```

Query parameters:
- `reason` (string, optional)

Response (200): Updated decision object

#### Get Decision at Time

**GET** `/api/decisions/{decision_id}/at-time?timestamp=2024-01-01T00:00:00Z`

Get decision state at a specific point in time (temporal query).

```bash
curl "http://localhost:8000/api/decisions/550e8400-e29b-41d4-a716-446655440000/at-time?timestamp=2024-01-01T00:00:00Z"
```

Response (200):
```json
{
  "decision_id": "550e8400-e29b-41d4-a716-446655440000",
  "timestamp": "2024-01-01T00:00:00Z",
  "state": {
    "title": "Migrate to Kubernetes",
    "status": "ACTIVE",
    "confidence": 0.75
  }
}
```

#### Ask About Decision

**POST** `/api/decisions/{decision_id}/question?question=Why%20did%20we%20choose%20EKS`

Get AI-generated explanation about why a decision was made.

```bash
curl -X POST "http://localhost:8000/api/decisions/550e8400-e29b-41d4-a716-446655440000/question?question=Why%20did%20we%20choose%20Kubernetes"
```

Response (200):
```json
{
  "decision_id": "550e8400-e29b-41d4-a716-446655440000",
  "question": "Why did we choose Kubernetes?",
  "answer": "Based on the decision context, you chose Kubernetes (specifically EKS) because..."
}
```

#### Search Decisions

**GET** `/api/decisions/search?query=kubernetes&limit=10`

Search decisions by keyword.

```bash
curl "http://localhost:8000/api/decisions/search?query=kubernetes"
```

Query parameters:
- `query` (string, required, min length: 1)
- `limit` (integer, optional, default: 10, max: 50)
- `skip` (integer, optional, default: 0)

Response (200):
```json
{
  "query": "kubernetes",
  "total": 3,
  "results": [...]
}
```

#### Get Assumptions Health

**GET** `/api/decisions/{decision_id}/assumptions-health`

Get health status of all assumptions.

```bash
curl http://localhost:8000/api/decisions/550e8400-e29b-41d4-a716-446655440000/assumptions-health
```

Response (200):
```json
{
  "decision_id": "550e8400-e29b-41d4-a716-446655440000",
  "assumptions_health": {
    "total": 3,
    "valid": 2,
    "broken": 1,
    "unknown": 0
  }
}
```

---

### AI Features

#### Extract Decision

**POST** `/api/ai/extract-decision`

Extract decision from unstructured text.

```bash
curl -X POST http://localhost:8000/api/ai/extract-decision \
  -H "Content-Type: application/json" \
  -d '{
    "context": "In our engineering standup, we decided to migrate from our current infrastructure to Kubernetes. We chose EKS over Docker Swarm because it has better auto-scaling. We assume the team can learn it in 2 months and that churn will stay below 5%.",
    "hint": "This is an infrastructure decision"
  }'
```

Request body:
- `context` (string, required): Text to extract from
- `hint` (string, optional): Additional context for extraction

Response (200):
```json
{
  "title": "Migrate to Kubernetes",
  "chosen_option": {...},
  "rejected_options": [...],
  "assumptions": [...],
  "confidence": 0.85,
  "reasoning": "..."
}
```

#### Extract and Create Decision

**POST** `/api/ai/extract-and-create-decision?user_id={user_id}`

Extract decision and immediately create it.

```bash
curl -X POST "http://localhost:8000/api/ai/extract-and-create-decision?user_id=550e8400-e29b-41d4-a716-446655440000" \
  -H "Content-Type: application/json" \
  -d '{
    "context": "In our standup..."
  }'
```

Response (200): Created decision object

---

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request format"
}
```

### 404 Not Found
```json
{
  "detail": "Decision not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting

- 100 requests per minute per IP
- 1000 AI extraction requests per day per API key

---

## Pagination

Use `skip` and `limit` query parameters:

```bash
# Get items 20-40
curl "http://localhost:8000/api/decisions?skip=20&limit=20"
```

---

## Filtering Examples

```bash
# Active decisions only
curl "http://localhost:8000/api/decisions?status=ACTIVE"

# Multiple statuses
curl "http://localhost:8000/api/decisions?status=ACTIVE&status=INVALIDATED"

# By tag
curl "http://localhost:8000/api/decisions?tags=pricing"

# By owner
curl "http://localhost:8000/api/decisions?user_id=550e8400-e29b-41d4-a716-446655440000"

# Combined
curl "http://localhost:8000/api/decisions?status=ACTIVE&tags=pricing&user_id=550e8400-e29b-41d4-a716-446655440000&limit=50"
```

---

## Webhooks

To receive alerts when assumptions break, configure webhooks:

```bash
curl -X POST http://localhost:8000/api/webhooks \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://your-domain.com/webhook",
    "events": ["assumption.broken"],
    "active": true
  }'
```

Webhook payload when assumption breaks:
```json
{
  "event": "assumption.broken",
  "decision_id": "...",
  "assumption_id": "...",
  "reason": "Metric exceeded threshold",
  "timestamp": "2024-01-15T10:00:00Z"
}
```

---

## Changelog

### v1.0.0 (2024-01-15)
- Initial release
- Decision CRUD operations
- Assumption monitoring
- AI extraction
- Event sourcing
- Temporal queries
