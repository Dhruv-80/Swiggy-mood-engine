#!/bin/bash

# Swiggy Mood Engine - Start Script
# This script starts the MCP Proxy, Flask Backend, and Vite Frontend cleanly in the background.

echo "🧹 Cleaning up old processes..."
lsof -ti :3000,5001,5173 | xargs kill -9 2>/dev/null
sleep 1

# Start MCP Proxy (Port 3000)
echo "🚀 Starting MCP Proxy on port 3000..."
nohup node server.js > /tmp/swiggy_mcp.log 2>&1 &

# Start Flask Backend (Port 5001)
echo "🐍 Starting Flask Backend on port 5001..."
cd backend
source venv/bin/activate
nohup python run.py > /tmp/swiggy_backend.log 2>&1 &
cd ..

# Start Vite Frontend (Port 5173)
echo "⚛️  Starting Vite Frontend on port 5173..."
cd frontend
nohup npm run dev > /tmp/swiggy_frontend.log 2>&1 &
cd ..

echo ""
echo "⏳ Waiting for services to spin up..."
sleep 4

echo ""
echo "=== Service Status ==="
echo "MCP Proxy (3000):  $(if lsof -i :3000 >/dev/null; then echo '✅ Running'; else echo '❌ Failed'; fi)"
echo "Flask API (5001):  $(if lsof -i :5001 >/dev/null; then echo '✅ Running'; else echo '❌ Failed'; fi)"
echo "Frontend  (5173):  $(if lsof -i :5173 >/dev/null; then echo '✅ Running'; else echo '❌ Failed'; fi)"

echo ""
echo "🎉 App is ready! Open your browser to: http://localhost:5173"
echo "To stop the app, run: ./stop.sh"
