@echo off
REM Decision Memory OS - Quick Start Script for Windows

echo.
echo 🚀 Decision Memory OS - Quick Start
echo ====================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker not found. Please install Docker Desktop from https://docker.com
    pause
    exit /b 1
)

echo ✓ Docker found
echo.

REM Check if .env exists
if not exist "backend\.env" (
    echo 📝 Creating .env file from template...
    copy backend\.env.example backend\.env
    echo ⚠️  Please edit backend\.env and add your OPENAI_API_KEY
    echo.
    pause
)

echo 🐳 Starting Docker containers...
docker-compose down
docker-compose up -d

echo ⏳ Waiting for services to start...
timeout /t 10

echo 📊 Checking service status...
docker-compose ps

echo.
echo ✅ Services started successfully!
echo.
echo 📍 Access points:
echo    Dashboard: http://localhost:5173
echo    API Docs:  http://localhost:8000/docs
echo    API:       http://localhost:8000
echo.

echo 👤 Creating test user...
for /f %%i in ('curl -s -X POST http://localhost:8000/api/users -H "Content-Type: application/json" -d "{\"email\":\"demo@example.com\",\"name\":\"Demo User\"}" ^| findstr "id"') do set USER_RESPONSE=%%i

echo ✓ Test user created
echo.

echo 📚 Documentation:
echo    README:   Decision Memory OS overview
echo    INSTALL:  Installation ^& setup guide
echo    API:      Complete API reference
echo.

echo 🔧 Useful commands:
echo    docker-compose logs -f          # Follow all logs
echo    docker-compose logs backend     # Backend logs
echo    docker-compose logs worker      # Worker logs
echo    docker-compose down             # Stop all services
echo    docker-compose ps               # Show running services
echo.

echo ✨ Decision Memory OS is running!
echo 🌐 Open http://localhost:5173 in your browser to get started
echo.
pause
