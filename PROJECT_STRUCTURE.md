# Decision Memory OS - Project Structure

```
decision-memory/
│
├── README.md                   # Main documentation
├── INSTALL.md                  # Installation guide
├── API.md                       # API reference
├── docker-compose.yml           # Complete local development setup
│
├── backend/                     # FastAPI Python backend
│   ├── main.py                  # FastAPI application + all endpoints
│   ├── config.py                # Configuration management
│   ├── database.py              # Database initialization and session
│   ├── models.py                # SQLAlchemy ORM models
│   ├── schemas.py               # Pydantic request/response schemas
│   ├── services.py              # Business logic (DecisionService)
│   ├── ai_service.py            # OpenAI integration for extraction
│   ├── utils.py                 # Utility functions
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example              # Environment variables template
│   ├── Dockerfile               # Docker image for backend
│   ├── init.sql                 # Database initialization script
│   ├── tests.py                 # API tests with pytest
│   └── tsconfig.json            # TypeScript config (for type hints)
│
├── frontend/                    # React TypeScript frontend
│   ├── src/
│   │   ├── main.tsx             # React entry point
│   │   ├── App.tsx              # Main application component
│   │   ├── App.css              # Global styles
│   │   ├── index.css            # Tailwind imports
│   │   ├── store.ts             # Zustand state management
│   │   ├── pages/
│   │   │   ├── DecisionsList.tsx # List/search decisions
│   │   │   ├── DecisionDetail.tsx # Show decision with Q&A
│   │   │   └── DecisionForm.tsx  # Create new decision
│   │   └── components/
│   │       └── DecisionCard.tsx # Decision card component
│   ├── index.html               # HTML entry point
│   ├── package.json             # Node dependencies
│   ├── vite.config.ts           # Vite configuration
│   ├── tsconfig.json            # TypeScript config
│   ├── tailwind.config.js       # Tailwind CSS config
│   ├── postcss.config.js        # PostCSS config
│   ├── Dockerfile               # Docker image for frontend
│   └── .gitignore
│
├── workers/                     # Background job worker
│   ├── assumption_watcher.py    # Background assumption monitoring
│   ├── Dockerfile               # Docker image for worker
│   └── requirements.txt         # Python dependencies (shared)
│
├── extension/                   # Chrome browser extension
│   ├── manifest.json            # Extension manifest
│   ├── background.js            # Service worker
│   ├── content.js               # Content script (Slack/GitHub detection)
│   ├── popup.html               # Popup UI
│   └── popup.js                 # Popup logic
│
└── .gitignore                   # Git ignore rules
```

## Key Files Explained

### Backend

**main.py** (500+ lines)
- FastAPI application with CORS setup
- All REST endpoints
- Request validation
- Response serialization

**models.py** (200+ lines)
- SQLAlchemy ORM models
- User, Decision, Assumption, DecisionEvent, AuditLog, VectorEmbedding
- Relationships and constraints
- Event sourcing tables

**schemas.py** (200+ lines)
- Pydantic schemas for validation
- Request/response models
- Enums for statuses
- Type safety

**services.py** (300+ lines)
- DecisionService with business logic
- CRUD operations
- Event sourcing
- Temporal queries
- Assumption health checks

**ai_service.py** (150+ lines)
- OpenAI integration
- Decision extraction with GPT-4
- Q&A generation
- Similar decision recommendation

### Frontend

**store.ts** (150+ lines)
- Zustand state management
- API client setup
- Decision store with actions

**App.tsx** (50+ lines)
- React Router setup
- Navigation
- Page layout

**pages/** (400+ lines combined)
- DecisionsList: Browse and search
- DecisionDetail: View with Q&A
- DecisionForm: Create new

**components/** (100+ lines combined)
- DecisionCard: Reusable list item

### Worker

**assumption_watcher.py** (300+ lines)
- Background async monitoring
- Metric checking
- Alert triggering
- Database updates

### Extension

**manifest.json**
- Chrome extension configuration

**popup.html/js**
- Simple capture UI
- AI extraction integration

**content.js**
- Context detection for Slack/GitHub
- Page content extraction

## Database Schema

```
Users
├── id (UUID)
├── email (string, unique)
├── name (string)
└── avatar_url (string)

Decisions
├── id (UUID)
├── title (string)
├── context (text)
├── chosen_option (JSON)
├── rejected_options (JSON array)
├── owner_id (FK → Users)
├── confidence (numeric 0-1)
├── status (enum)
├── created_at (timestamp)
├── review_at (timestamp)
├── tags (text array)
├── linked_artifacts (JSON)
└── Relationships:
    ├── owner (→ Users)
    ├── assumptions (→ Assumptions)
    └── events (→ DecisionEvents)

Assumptions
├── id (UUID)
├── decision_id (FK → Decisions)
├── statement (text)
├── conditions (JSON)
├── valid_until (timestamp)
├── status (enum: VALID, BROKEN, UNKNOWN)
├── watchers (JSON array)
└── Relationships:
    └── decision (→ Decisions)

DecisionEvents (Event Store)
├── id (UUID)
├── decision_id (FK → Decisions)
├── actor_id (FK → Users)
├── event_type (enum: CREATED, UPDATED, INVALIDATED, REVIEWED)
├── payload (JSON)
├── timestamp (timestamp, indexed)
└── Relationships:
    ├── decision (→ Decisions)
    └── actor (→ Users)

VectorEmbeddings
├── id (UUID)
├── decision_id (FK → Decisions, unique)
├── embedding (pgvector)
└── updated_at (timestamp)

AuditLogs
├── id (UUID)
├── user_id (FK → Users)
├── action (string)
├── resource_type (string)
├── resource_id (UUID)
├── details (JSON)
└── timestamp (timestamp)
```

## API Endpoints Summary

### Users
- `POST /api/users` - Create user
- `GET /api/users/{id}` - Get user

### Decisions
- `POST /api/decisions` - Create
- `GET /api/decisions` - List (with filtering)
- `GET /api/decisions/{id}` - Get detail
- `PUT /api/decisions/{id}` - Update
- `POST /api/decisions/{id}/invalidate` - Invalidate
- `GET /api/decisions/{id}/at-time` - Temporal query
- `GET /api/decisions/search` - Search
- `POST /api/decisions/{id}/question` - Ask question
- `GET /api/decisions/{id}/assumptions-health` - Assumption health

### AI
- `POST /api/ai/extract-decision` - Extract from text
- `POST /api/ai/extract-and-create-decision` - Extract + create

### Health
- `GET /health` - Health check

## Technology Stack Summary

| Layer | Technology | Version |
|-------|-----------|---------|
| API | FastAPI | 0.104+ |
| Database | PostgreSQL | 15+ |
| ORM | SQLAlchemy | 2.0+ |
| Cache | Redis | 7+ |
| Frontend | React | 18+ |
| State Mgmt | Zustand | 4.4+ |
| Styling | Tailwind CSS | 3.3+ |
| Frontend Build | Vite | 5+ |
| Extension | Chrome APIs | MV3 |
| AI | OpenAI | GPT-4 |
| Testing | pytest | 7.4+ |
| Async | asyncio/asyncpg | Built-in |

## Key Features Implemented

✅ Event Sourcing
- Complete audit trail with event store
- Temporal queries (decision state at time T)
- Event replay capability

✅ Decision Management
- CRUD operations
- Full context storage
- Status tracking

✅ Assumption Monitoring
- Background worker checking conditions
- Multiple watcher types (metric, date, event, manual)
- Alert triggering on breaks

✅ AI Integration
- Decision extraction from text
- Question answering
- Similar decision recommendation

✅ Search & Discovery
- Keyword search
- Tag filtering
- Status filtering

✅ Browser Extension
- One-click capture from web
- Slack integration detection
- GitHub issue extraction

✅ REST API
- Full CRUD
- Filtering and pagination
- Error handling

✅ Frontend Dashboard
- Decision list/search
- Decision detail view
- Q&A interface
- Responsive design

✅ Docker Setup
- Multi-container orchestration
- Development ready
- Production compatible

## Future Enhancements

- Vector embeddings for semantic search
- Advanced analytics dashboard
- Team collaboration features
- Slack bot integration
- Email notifications
- Webhook integrations
- Advanced RBAC
- Multi-tenant support
- Mobile app
- Graph visualization of decision relationships
- ML-powered decision recommendations
