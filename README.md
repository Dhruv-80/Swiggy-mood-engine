# Swiggy Mood Engine 🍔🧠

The **Swiggy Mood Engine** is an intelligent food recommendation layer built on top of Swiggy's MCP (Model Context Protocol). It uses LLMs (Gemini/OpenAI) to analyze your current mood and intelligently scores Swiggy's restaurant catalog to recommend exactly what you need to eat right now.

## 🌟 Key Features

- **Mood-Based Recommender:** Type in how you feel ("I'm super stressed about a deadline" or "Feeling celebratory!"). The engine analyzes emotional impact and binge-eating risk.
- **Smart Food Scoring:** Ranks Swiggy menu items based on your mood. Comfort food ranks higher when you're stressed; light, energizing food ranks higher when you're tired.
- **Behavioral Nudges:** If the LLM detects a high "binge risk" based on your mood, the UI displays gentle, mindful nudges before you order.
- **Seamless Login:** Built-in Swiggy OAuth2 integration (via the MCP proxy).
- **Personalized:** Uses your actual Swiggy delivery addresses and local restaurant catalog.

---

## 🏗️ Architecture Stack

This project requires **three separate servers** to run simultaneously:

1. **Swiggy MCP Proxy (HTTP: 3000)**
   - Node.js server that handles Swiggy OAuth2 login and proxies API requests to Swiggy's backend.
   - Located in the root directory.
2. **Mood Engine Backend (HTTP: 5001)**
   - Python Flask application.
   - Handles LLM integrations, food scoring algorithms, and behavioral nudges.
   - Located in `/backend`.
3. **Frontend Application (HTTP: 5173)**
   - Vite + React + Tailwind CSS.
   - Client-facing dashboard to log moods and order food.
   - Located in `/frontend`.

---

## 🚀 How to Run the Application

The easiest way to run the application is to use the provided `start.sh` script, which will launch all three servers in the background and gracefully handle port conflicts.

### 1. Prerequisites Setup

Before running it for the first time, ensure you have your API keys set up:

```bash
# 1. Provide your LLM key in the backend
cd backend
cp .env.example .env
# Edit backend/.env and add your GEMINI_API_KEY or OPENAI_API_KEY
```

### 2. Starting Everything (The Easy Way)

From the root directory (`swiggy-mcp`), simply run:

```bash
chmod +x start.sh
./start.sh
```

This will cleanly kill any old processes on ports 3000, 5001, and 5173, and then start the proxy, backend, and frontend in the background.

Once the terminal says **"App is ready!"**, open your browser to:
👉 **[http://localhost:5173](http://localhost:5173)**

### 3. Stopping the Application

If you use `start.sh`, the servers run in the background. To stop them, run:

```bash
./stop.sh
```

---

## 🔧 Manual Starting (Development Mode)

If you prefer to run them manually in separate terminal tabs to see the live logs:

**Tab 1: MCP Proxy**
```bash
node server.js
```

**Tab 2: Python Backend**
```bash
cd backend
source venv/bin/activate
python run.py
```

**Tab 3: React Frontend**
```bash
cd frontend
npm run dev
```
