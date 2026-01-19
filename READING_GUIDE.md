# 📖 READING GUIDE - Where to Start

## 🎯 IF YOU HAVE 5 MINUTES

Read: **START_HERE.md** ← You are here!

This gives you:
- What's included
- How to start (3 minutes)
- Architecture overview
- Quick API examples
- Key features

Then run:
```bash
docker-compose up
```

Open: http://localhost:5173

## 🎯 IF YOU HAVE 15 MINUTES

1. Read **START_HERE.md** (this file)
2. Read **README.md** (comprehensive overview)
3. Run `docker-compose up`
4. Create a test user via API
5. Try the frontend

## 🎯 IF YOU HAVE 30 MINUTES

1. **START_HERE.md** - Quick overview
2. **README.md** - Full overview + features
3. **INSTALL.md** - How to set up
4. `docker-compose up` - Start services
5. **API.md** - Try some API calls
6. Explore the code in `backend/` and `frontend/`

## 🎯 IF YOU WANT TO DEPLOY

1. **INSTALL.md** - See "Cloud Deployment" section
2. Choose: Fly.io, Railway, or Render
3. Follow deployment instructions
4. Set environment variables
5. Deploy!

## 🎯 IF YOU'RE CONTRIBUTING

1. **PROJECT_STRUCTURE.md** - Understand architecture
2. **INVENTORY.md** - See all components
3. Read the relevant service code:
   - Backend feature? Read `backend/services.py`
   - Frontend feature? Read `frontend/src/pages/`
   - API changes? Edit `backend/main.py`
4. Write tests in `backend/tests.py`
5. Run tests: `cd backend && pytest tests.py -v`

## 🎯 IF YOU'RE CUSTOMIZING

### Add a new decision field?
1. Update `backend/models.py` (add to Decision model)
2. Update `backend/schemas.py` (add to DecisionCreate/Update)
3. Update `backend/main.py` (handle in endpoints)
4. Update `frontend/src/store.ts` (update API call)
5. Update `frontend/src/pages/DecisionForm.tsx` (add form field)

### Add a new API endpoint?
1. Add to `backend/main.py`
2. Use existing services or add to `backend/services.py`
3. Update `frontend/src/store.ts` with new API call
4. Document in `API.md`

### Add assumption monitoring?
1. Extend `workers/assumption_watcher.py`
2. Add watcher type in `backend/models.py`
3. Test with background worker logs

## 📚 DOCUMENTATION MAP

```
START_HERE.md          ← Quick start & overview
    ↓
README.md              ← Feature details & architecture
    ↓
INSTALL.md             ← Setup for all platforms
    ↓
API.md                 ← Complete API reference with examples
    ↓
PROJECT_STRUCTURE.md   ← Code organization & architecture
    ↓
COMPLETE.md            ← Implementation summary
    ↓
INVENTORY.md           ← All files & components
```

## 🗂️ CODE MAP

```
Backend
  main.py          ← Start here to understand API
  services.py      ← Business logic
  models.py        ← Database schema
  schemas.py       ← Validation

Frontend
  src/App.tsx      ← Start here to understand routing
  src/store.ts     ← State management
  src/pages/       ← Features

Worker
  assumption_watcher.py ← Background jobs

Extension
  popup.js         ← UI logic
  content.js       ← Context detection
```

## 🚀 QUICK COMMANDS

```bash
# Get running
docker-compose up

# See logs
docker-compose logs -f
docker-compose logs backend

# Stop
docker-compose down

# Run tests
cd backend && pytest tests.py -v

# API docs
http://localhost:8000/docs

# Dashboard
http://localhost:5173
```

## ❓ FAQ

**Q: Where's the database?**
A: PostgreSQL in Docker, starts with `docker-compose up`

**Q: Where's the AI?**
A: OpenAI integration in `backend/ai_service.py`, needs `OPENAI_API_KEY` in `.env`

**Q: Where's the frontend?**
A: React in `frontend/`, runs on localhost:5173

**Q: How do I add a feature?**
A: Start in `PROJECT_STRUCTURE.md`, then edit relevant files

**Q: How do I deploy?**
A: See "Cloud Deployment" in `INSTALL.md`

**Q: How do I test?**
A: Run `pytest backend/tests.py -v`

**Q: Where's the extension code?**
A: In `extension/` folder, load in chrome://extensions/

**Q: How do I add a new API endpoint?**
A: Edit `backend/main.py`, test with curl or API docs

**Q: Can I change the database schema?**
A: Yes, edit `backend/models.py` then recreate Docker volume

## 📊 FILE SIZES

| File | Purpose | Size |
|------|---------|------|
| main.py | API endpoints | 600 lines |
| services.py | Business logic | 300 lines |
| models.py | Database schema | 200 lines |
| schemas.py | Validation | 200 lines |
| App.tsx | React app | 50 lines |
| store.ts | State mgmt | 150 lines |
| README.md | Main docs | 400 lines |
| API.md | API reference | 600 lines |

## ⭐ MOST IMPORTANT FILES

1. **backend/main.py** - All endpoints
2. **backend/services.py** - All business logic
3. **frontend/src/store.ts** - All API calls
4. **README.md** - Features & overview
5. **API.md** - Endpoint reference

## 🎓 LEARNING PATH

Beginner:
1. START_HERE.md
2. README.md
3. Try the UI at localhost:5173

Intermediate:
1. README.md
2. INSTALL.md
3. Play with the API (/docs)
4. Read backend/main.py

Advanced:
1. PROJECT_STRUCTURE.md
2. Read all Python/TypeScript code
3. Modify features
4. Deploy to cloud

Expert:
1. Study event sourcing pattern
2. Add new features
3. Deploy and scale
4. Integrate with external systems

---

**Start with START_HERE.md or run `docker-compose up`!**

Everything is ready to go. Pick a guide above based on your needs.
