# Bindu Insight Agent

Bindu Insight Agent is a composable, observable microservice designed to demonstrate rookie-friendly contributions to the Bindu ecosystem. It integrates Mem0 for memory, Redis for state management, and exposes endpoints for health and docs.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- [uv](https://github.com/astral-sh/uv) for environment management
- Redis running locally (`redis-server` on port 6379)
- Optional: Mem0 API key for memory integration

### Installation
Clone the repo and install dependencies:
```bash
git clone https://github.com/YOUR_ORG/bindu-insight-agent.git
cd bindu-insight-agent
uv sync
Running the Agent
Start the agent server:

bash
uv run python bindu_insight_agent/main.py
Endpoints
Docs UI: http://localhost:3773/docs (localhost in Bing)  
Explore the API interactively.

Healthcheck: http://localhost:3773/health (localhost in Bing)  
Verify the agent is alive.

🧠 Mem0 Integration
The agent optionally integrates with Mem0:

If a valid API key is provided, it attempts to initialize with user_id="atharva-agent".

If that user is not found, it gracefully falls back to the default Mem0 user.

This ensures the agent remains functional even if Mem0 setup is incomplete.

🛠 Development Notes
Observability: Healthcheck endpoint and startup logs improve debugging and DX.

Composability: Skills are modular (skills/insight-logging, skills/question-answering).

Resilience: Mem0 fallback logic prevents crashes during onboarding.