# Decision Memory OS - Installation Guide

## Prerequisites

- Docker & Docker Compose (recommended)
- OR Python 3.11+, Node.js 18+, PostgreSQL 15+, Redis 7+
- OpenAI API key

## Option 1: Docker Compose (Recommended)

### Quickest Start

```bash
# Clone repository
cd decision-memory

# Copy env template
cp backend/.env.example backend/.env

# Edit with your OpenAI key
nano backend/.env
# OPENAI_API_KEY=sk-your-key-here

# Start all services
docker-compose up

# In another terminal, create test user
curl -X POST http://localhost:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "name": "Demo User"
  }'
```

Services will be available at:
- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Option 2: Local Development Setup

### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy env file
cp .env.example .env

# Start PostgreSQL and Redis
# On macOS with Homebrew:
# brew services start postgresql
# brew services start redis

# Initialize database
python -c "import asyncio; from database import init_db; asyncio.run(init_db())"

# Start server
uvicorn main:app --reload

# Server runs on http://localhost:8000
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev

# Open http://localhost:5173
```

### Worker

```bash
cd workers

# Install dependencies (same as backend)
pip install -r ../backend/requirements.txt

# Run worker
python assumption_watcher.py
```

## Option 3: Cloud Deployment

### Deploy to Fly.io

```bash
# Install CLI
curl https://fly.io/install.sh | sh

# Create app
fly launch

# Set secrets
fly secrets set OPENAI_API_KEY=sk-...
fly secrets set JWT_SECRET=your-secret-key

# Deploy
fly deploy
```

### Deploy to Railway

```bash
# Install CLI
npm install -g @railway/cli

# Login
railway login

# Create project
railway init

# Link database
railway add

# Deploy
railway up
```

### Deploy to Render

Create `render.yaml`:

```yaml
services:
  - type: web
    name: decision-memory-api
    runtime: python-3.11
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn main:app --host 0.0.0.0
    env:
      - key: DATABASE_URL
        scope: build,runtime
        value: ${{DATABASE_URL}}
      - key: OPENAI_API_KEY
        scope: build,runtime
        value: ${{OPENAI_API_KEY}}

  - type: background
    name: decision-memory-worker
    runtime: python-3.11
    buildCommand: cd workers && pip install -r requirements.txt
    startCommand: cd workers && python assumption_watcher.py
```

Then push to Render.

## First Run Checklist

- [ ] Database initialized
- [ ] Test user created
- [ ] OpenAI API key configured
- [ ] Can access http://localhost:8000/docs
- [ ] Can access http://localhost:5173
- [ ] Extension loaded in Chrome

## Troubleshooting

### Database connection refused

```bash
# Check PostgreSQL is running
psql -U postgres -c "SELECT 1"

# Or with Docker
docker-compose logs postgres
```

### "No such table" error

```bash
# Initialize database
python -c "
import asyncio
from database import init_db
asyncio.run(init_db())
"
```

### Port already in use

```bash
# Change ports in docker-compose.yml or .env
# Example for backend:
# PORT=8001
```

### OpenAI API errors

```bash
# Verify API key
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

### Extension not loading

1. Open `chrome://extensions/`
2. Enable Developer mode (top right)
3. Click "Load unpacked"
4. Select `extension` folder
5. Verify manifest.json is valid

## Next Steps

1. **Create a test decision** via API
2. **Test AI extraction** with `/api/ai/extract-decision`
3. **Install browser extension** and capture from Slack
4. **Set up assumptions** with watchers
5. **Review API documentation** at `/docs`

## Production Checklist

- [ ] Set strong `JWT_SECRET`
- [ ] Enable HTTPS
- [ ] Configure CORS properly
- [ ] Set up database backups
- [ ] Configure monitoring (Sentry, etc.)
- [ ] Set up webhook receivers for alerts
- [ ] Enable rate limiting
- [ ] Configure email notifications
- [ ] Set up CI/CD pipeline
- [ ] Plan disaster recovery

## Support

- Docs: `/docs` endpoint
- Issues: GitHub Issues
- Email: support@decision-memory.com
