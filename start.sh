#!/bin/bash
# Decision Memory OS - Quick Start Script

set -e

echo "🚀 Decision Memory OS - Quick Start"
echo "===================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Please install Docker from https://docker.com"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose not found. Please install Docker Compose"
    exit 1
fi

echo "✓ Docker found"
echo ""

# Check if .env exists
if [ ! -f backend/.env ]; then
    echo "📝 Creating .env file from template..."
    cp backend/.env.example backend/.env
    echo "⚠️  Please edit backend/.env and add your OPENAI_API_KEY"
    echo ""
    read -p "Press Enter after adding your API key..."
fi

echo "🐳 Starting Docker containers..."
docker-compose down
docker-compose up -d

echo "⏳ Waiting for services to start..."
sleep 10

echo "📊 Checking service status..."
docker-compose ps

echo ""
echo "✅ Services started successfully!"
echo ""
echo "📍 Access points:"
echo "   Dashboard: http://localhost:5173"
echo "   API Docs:  http://localhost:8000/docs"
echo "   API:       http://localhost:8000"
echo ""

echo "👤 Creating test user..."
USER_RESPONSE=$(curl -s -X POST http://localhost:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "name": "Demo User"
  }')

USER_ID=$(echo $USER_RESPONSE | grep -o '"id":"[^"]*' | cut -d'"' -f4)

if [ -z "$USER_ID" ]; then
    echo "⚠️  Could not create test user. You can create one manually via the API."
else
    echo "✓ Test user created: $USER_ID"
    echo ""
    echo "🚀 Quick API Test:"
    echo ""
    echo "Create a decision:"
    echo "curl -X POST \"http://localhost:8000/api/decisions?user_id=$USER_ID\" \\"
    echo "  -H \"Content-Type: application/json\" \\"
    echo "  -d '{"'"title"'":"'"Test Decision"'","'"context"'":"'"Why did we..?"'"}"'"
fi

echo ""
echo "📚 Documentation:"
echo "   README:   Decision Memory OS overview"
echo "   INSTALL:  Installation & setup guide"
echo "   API:      Complete API reference"
echo ""

echo "🔧 Useful commands:"
echo "   docker-compose logs -f          # Follow all logs"
echo "   docker-compose logs backend     # Backend logs"
echo "   docker-compose logs worker      # Worker logs"
echo "   docker-compose down             # Stop all services"
echo "   docker-compose ps               # Show running services"
echo ""

echo "✨ Decision Memory OS is running!"
echo "🌐 Open http://localhost:5173 in your browser to get started"
