#!/bin/bash

# Swiggy Mood Engine - Stop Script
# Kills the background processes for the MCP Proxy, Backend, and Frontend.

echo "🛑 Stopping Swiggy Mood Engine..."

# Find and kill any processes on ports 3000, 5001, 5173
lsof -ti :3000,5001,5173 | xargs kill -9 2>/dev/null
pkill -f "node.*server.js" 2>/dev/null
pkill -f "python.*run.py" 2>/dev/null
pkill -f "vite" 2>/dev/null

echo "✅ All services stopped successfully."
