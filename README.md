# Decision Memory OS

Event-sourced decision capture and reasoning system with assumption tracking and AI-powered insights.

## 🎯 Overview

Decision Memory OS is a comprehensive system for capturing, storing, and analyzing organizational decisions as first-class objects. It tracks:

- **Decisions**: The choices made and their context
- **Assumptions**: What needs to be true for the decision to remain valid
- **Events**: Complete audit trail of all changes
- **Confidence**: How certain we are about the decision
- **Status**: Whether the decision is active, invalidated, or superseded

## 🏗️ Architecture

### Components

1. **Backend (FastAPI)**: REST API with event sourcing and temporal queries
2. **Frontend (React)**: Timeline view, search, and decision details dashboard
3. **Extension**: One-click capture from Slack, GitHub, and web pages
4. **Worker**: Background assumption monitoring and alerting
5. **Database (PostgreSQL)**: Event store with temporal tables and pgvector for semantic search
6. **Cache (Redis)**: Session and rate limit caching

### Tech Stack

- **Backend**: Python 3.11, FastAPI, SQLAlchemy, PostgreSQL 15+
- **Frontend**: React 18, TypeScript, TailwindCSS, Recharts
- **Extension**: Chrome Extension API
- **Workers**: Async Python with asyncpg
- **AI**: OpenAI GPT-4 with structured output
- **Infrastructure**: Docker, Docker Compose

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11 (for local development)
- Node.js 18+ (for frontend development)
- OpenAI API key

### 1. Clone and Setup

```bash
cd decision-memory
cp backend/.env.example backend/.env
```

Edit `backend/.env` and add your OpenAI API key:

```
OPENAI_API_KEY=sk-your-key-here
```

### 2. Start Services

```bash
docker-compose up
```

This starts:
- PostgreSQL database (port 5432)
- Redis cache (port 6379)
- FastAPI backend (port 8000)
- React frontend (port 5173)
- Background worker for assumption monitoring

### 3. Initialize Database

```bash
docker-compose exec backend python -c "
from database import init_db
import asyncio
asyncio.run(init_db())
"
```

### 4. Create a Test User

```bash
curl -X POST http://localhost:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "name": "Test User",
    "avatar_url": "https://example.com/avatar.jpg"
  }'
```

Save the returned `id` as your `USER_ID`.

### 5. Access the Application

- **Dashboard**: http://localhost:5173
- **API Docs**: http://localhost:8000/docs
- **API**: http://localhost:8000

## 📖 Usage Examples

### 1. Create a Decision

```bash
curl -X POST "http://localhost:8000/api/decisions?user_id=YOUR_USER_ID" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Choose pricing tier",
    "context": "Our new product launch requires a pricing decision",
    "chosen_option": {
      "description": "$99/month tier",
      "pros": ["Accessible to SMBs", "High margin"],
      "cons": ["Lower LTV potential"],
      "reasoning": "Maximizes market penetration"
    },
    "rejected_options": [
      {
        "description": "$149/month tier",
        "pros": ["Higher margin"],
        "cons": ["Reduced market reach"]
      }
    ],
    "assumptions": [
      {
        "statement": "Customer LTV will exceed $500",
        "conditions": {},
        "watchers": [
          {
            "type": "METRIC",
            "metric_id": "ltv_usd",
            "threshold": 500
          }
        ]
      },
      {
        "statement": "Churn will stay below 5%",
        "conditions": {},
        "watchers": [
          {
            "type": "METRIC",
            "metric_id": "churn_rate",
            "threshold": 0.05
          }
        ]
      }
    ],
    "confidence": 0.75,
    "tags": ["pricing", "launch", "product"]
  }'
```

### 2. Get Decision with History

```bash
curl http://localhost:8000/api/decisions/DECISION_ID
```

Response includes full event history showing who changed what and when.

### 3. Ask About a Decision

```bash
curl -X POST "http://localhost:8000/api/decisions/DECISION_ID/question?question=Why+did+we+choose+this+pricing" \
  -H "Content-Type: application/json"
```

Returns AI-generated explanation based on the decision context.

### 4. Search Decisions

```bash
curl "http://localhost:8000/api/decisions/search?query=pricing&limit=10"
```

### 5. Get Decision at Specific Time

```bash
curl "http://localhost:8000/api/decisions/DECISION_ID/at-time?timestamp=2024-01-15T10:00:00Z"
```

Returns what the decision looked like at that specific point in time.

### 6. Check Assumption Health

```bash
curl http://localhost:8000/api/decisions/DECISION_ID/assumptions-health
```

Returns count of valid/broken/unknown assumptions.

## 🧠 AI Extraction

Extract decisions from unstructured conversation:

```bash
curl -X POST http://localhost:8000/api/ai/extract-decision \
  -H "Content-Type: application/json" \
  -d '{
    "context": "In our standup, we discussed pricing. We decided to go with $99/month after considering $149/month. Main concern was market reach. We assume LTV > $500 and churn < 5%",
    "hint": "This is a pricing decision"
  }'
```

Or extract and immediately create:

```bash
curl -X POST "http://localhost:8000/api/ai/extract-and-create-decision?user_id=YOUR_USER_ID" \
  -H "Content-Type: application/json" \
  -d '{
    "context": "..."
  }'
```

## 🔍 Browser Extension

### Install Extension

1. Open `chrome://extensions/`
2. Enable "Developer mode"
3. Click "Load unpacked"
4. Select the `extension` folder

### Usage

1. Highlight text in Slack, GitHub, or any webpage
2. Right-click → "Capture as Decision"
3. Edit context if needed
4. Click "Extract with AI" to parse the decision
5. Click "Capture Decision" to save

## 👷 Assumption Monitoring

The background worker continuously monitors assumptions:

```bash
docker-compose logs worker
```

When an assumption breaks (metric threshold exceeded or date passed):
1. Worker marks assumption as BROKEN
2. Creates event on the decision
3. Logs alert (ready to integrate with Slack/email)

## 📊 Dashboard Features

### Timeline View
Chronological view of all decisions with filtering

### Decision Details
- Full context and options
- Assumption health indicators
- Event history
- Related decisions

### Search
Natural language search across decisions

### Ask Questions
"Why did we choose X?" - Get AI-generated explanation

## 🔧 Development

### Backend Development

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Frontend Development

```bash
cd frontend
npm install
npm run dev
```

### Run Tests

```bash
cd backend
pytest
```

## 🌐 API Endpoints

### Decisions
- `POST /api/decisions` - Create decision
- `GET /api/decisions` - List decisions
- `GET /api/decisions/{id}` - Get decision detail
- `PUT /api/decisions/{id}` - Update decision
- `POST /api/decisions/{id}/invalidate` - Mark as invalidated
- `GET /api/decisions/{id}/at-time` - Temporal query
- `POST /api/decisions/{id}/question` - Ask about decision
- `GET /api/decisions/search` - Search

### AI
- `POST /api/ai/extract-decision` - Extract from text
- `POST /api/ai/extract-and-create-decision` - Extract and create

### Users
- `POST /api/users` - Create user
- `GET /api/users/{id}` - Get user

## 📈 Metrics & Success Measures

Track these KPIs:

- **Decisions captured per team per week**: Volume of decision tracking
- **Time to answer "why" questions**: Before/after comparison
- **Assumption alert accuracy**: % of alerts that correctly identify broken assumptions
- **User adoption rate**: % of team engaging with system
- **Decisions reviewed after assumption breaks**: % responding to alerts

## 🔐 Security Considerations

- Add JWT authentication (currently disabled for dev)
- Use environment variables for secrets
- Implement RBAC (role-based access control)
- Add rate limiting
- Encrypt sensitive assumption data
- Add audit logging for compliance

## 🚀 Deployment

### Docker Compose (Development)

Already configured in `docker-compose.yml`

### Production Deployment

1. Set strong JWT_SECRET
2. Use managed PostgreSQL/Redis
3. Enable HTTPS
4. Configure CORS properly
5. Set up monitoring (Sentry, DataDog)
6. Configure webhooks for alerts

### Deploy to Fly.io

```bash
flyctl launch
flyctl secrets set OPENAI_API_KEY=sk-...
flyctl deploy
```

### Deploy to Railway

```bash
railway link
railway up
```

## 📝 Event Sourcing

Every change creates an event:

```json
{
  "id": "event-uuid",
  "decision_id": "decision-uuid",
  "timestamp": "2024-01-15T10:00:00Z",
  "actor_id": "user-uuid",
  "event_type": "CREATED|UPDATED|INVALIDATED|REVIEWED",
  "payload": { ... }
}
```

This provides:
- Complete audit trail
- Temporal queries ("what did we know then?")
- Decision replay
- Compliance reporting

## 🤝 Contributing

1. Create feature branch
2. Make changes
3. Run tests
4. Commit with clear messages
5. Open PR

## 📚 Further Reading

- [Event Sourcing Pattern](https://martinfowler.com/eaaDev/EventSourcing.html)
- [OpenAI Function Calling](https://platform.openai.com/docs/guides/function-calling)
- [PostgreSQL Temporal Tables](https://www.postgresql.org/docs/15/sql-createtable.html)

## 🆘 Troubleshooting

### Database won't start

```bash
docker-compose down -v
docker-compose up
```

### CORS errors

Check `CORS_ORIGINS` in `backend/config.py`

### Extension not capturing

Check browser console (F12) and extension error logs

### AI extraction failing

Verify `OPENAI_API_KEY` is set correctly

## 📞 Support

- Issues: GitHub Issues
- Documentation: See docs/ folder
- API Docs: http://localhost:8000/docs

---

**Made with ❤️ for better organizational decision-making**
