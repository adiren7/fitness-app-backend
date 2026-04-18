# Fitness Tracking Agents 🏋️

AI-powered fitness tracking system with multi-agent architecture using **Agno** and **Groq**.

## Quick Start with Docker

```bash
# Clone and enter the project
cd fitness_app

# Create .env file with your Groq API key
echo "GROQ_API_KEY=your_groq_api_key_here" > .env

# Build and run with Docker Compose
docker-compose up --build

# Access the app:
# - Frontend: http://localhost:3030
# - Backend API: http://localhost:9999
# - API Docs: http://localhost:9999/docs
```

## Overview

This system uses a team of specialized AI agents to track your:
- 🍎 **Meals & Nutrition** - Log food intake with calorie/macro estimates
- 🌟 **Lifestyle** - Track sleep, mood, stress, hydration, and habits
- 💪 **Training** - Record workouts, exercises, and physical activities
- 📊 **Daily Reports** - Generate comprehensive daily summaries

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Endpoints                         │
│         /input/text    /input/audio    /report              │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                 Team Leader (Coordinator)                    │
│           Routes requests to specialized agents              │
└───────┬─────────┬─────────────┬─────────────┬───────────────┘
        │         │             │             │
        ▼         ▼             ▼             ▼
   ┌─────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
   │  Meal   │ │ Lifestyle│ │ Training │ │  Report  │
   │ Tracker │ │  Tracker │ │  Tracker │ │Generator │
   └────┬────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘
        │           │            │            │
        ▼           ▼            ▼            ▼
   ┌─────────────────────────────────────────────────┐
   │               Tools & Storage                    │
   │     log_meal, log_lifestyle, log_training       │
   │              save_daily_report                   │
   └─────────────────────────────────────────────────┘
```

## Tech Stack

- **Framework**: [Agno](https://docs.agno.com) - Multi-agent orchestration
- **LLM**: Groq with `moonshotai/kimi-k2-instruct-0905` model
- **Audio**: Groq Whisper `whisper-large-v3-turbo` for transcription
- **API**: FastAPI
- **Package Manager**: Poetry

## Setup

### 1. Prerequisites

- Python 3.11+
- [Poetry](https://python-poetry.org/docs/#installation)
- Groq API key ([Get one here](https://console.groq.com))

### 2. Install Dependencies

```bash
# Clone and enter the project
cd fitness_app

# Install dependencies with Poetry
poetry install

# Activate the virtual environment
poetry shell
```

### 3. Configure Environment

Create a `.env` file in the project root:

```bash
# Groq API Key (required)
GROQ_API_KEY=your_groq_api_key_here

# Optional: Override default models
GROQ_TEXT_MODEL=moonshotai/kimi-k2-instruct-0905
GROQ_AUDIO_MODEL=whisper-large-v3-turbo

# Optional: Custom reports path
REPORTS_PATH=./reports
```

### 4. Run the Server

```bash
# Using Poetry
poetry run python main.py

# Or with uvicorn directly
poetry run uvicorn src.api.app:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Health Check
```bash
GET /api/v1/health
```

### Text Input
```bash
POST /api/v1/input/text
Content-Type: application/json

{
  "user_id": "john_doe",
  "message": "I had eggs and toast for breakfast, then went for a 30 minute run"
}
```

### Audio Input
```bash
POST /api/v1/input/audio
Content-Type: multipart/form-data

user_id: john_doe
audio_file: <audio file>
```

### Generate Report
```bash
POST /api/v1/report/generate
Content-Type: application/json

{
  "user_id": "john_doe",
  "date": "2026-02-03"  # optional, defaults to today
}
```

### Get Report
```bash
GET /api/v1/report/{user_id}?date=2026-02-03
```

## Example Usage

### Log a Meal (Text)
```bash
curl -X POST http://localhost:8000/api/v1/input/text \
  -H "Content-Type: application/json" \
  -d '{"user_id": "john", "message": "I had a chicken salad for lunch, about 500 calories"}'
```

### Log Training (Text)
```bash
curl -X POST http://localhost:8000/api/v1/input/text \
  -H "Content-Type: application/json" \
  -d '{"user_id": "john", "message": "Did 45 minutes of weight training at the gym, felt great!"}'
```

### Log via Audio
```bash
curl -X POST http://localhost:8000/api/v1/input/audio \
  -F "user_id=john" \
  -F "audio_file=@recording.wav"
```

### Generate Daily Report
```bash
curl -X POST http://localhost:8000/api/v1/report/generate \
  -H "Content-Type: application/json" \
  -d '{"user_id": "john"}'
```

## Reports

Daily reports are saved in user-specific folders:

```
reports/
├── john_doe/
│   ├── report_2026-02-03.json
│   └── report_2026-02-03.md
├── jane_smith/
│   ├── report_2026-02-03.json
│   └── report_2026-02-03.md
```

Each report contains:
- AI-generated summary of the day
- Detailed meal logs with nutrition estimates
- Lifestyle activities and wellness data
- Training sessions with duration and intensity

## Project Structure

```
fitness_app/
├── main.py                 # Entry point
├── pyproject.toml          # Poetry dependencies
├── Dockerfile              # Backend Docker image
├── docker-compose.yml      # Production compose
├── docker-compose.dev.yml  # Development compose
├── .env                    # Environment variables
├── data/                   # SQLite database storage
│   └── fitness_agents.db   # Chat history database
├── reports/                # User reports storage
│   └── {user_id}/          # Per-user folder
│       └── {user_id}_{date}.txt  # Daily reports
├── frontend/               # React frontend
│   ├── Dockerfile
│   ├── package.json
│   └── src/
│       └── app/
│           └── page.tsx    # Main chat interface
└── src/
    ├── config.py           # App configuration
    ├── agents/             # Agent definitions
    │   ├── meal_agent.py
    │   ├── lifestyle_agent.py
    │   ├── training_agent.py
    │   ├── report_agent.py
    │   └── team.py         # Team orchestration with SQLite storage
    ├── api/                # FastAPI routes
    │   ├── app.py
    │   ├── routes.py
    │   └── schemas.py
    ├── services/           # External services
    │   └── transcription.py
    └── tools/              # Agent tools
        ├── meal_tools.py
        ├── lifestyle_tools.py
        ├── training_tools.py
        └── report_tools.py
```

## Docker Volumes

The docker-compose setup includes two persistent volumes:

| Volume | Path in Container | Purpose |
|--------|------------------|---------|
| `fitness_db` | `/app/data` | SQLite database for chat history |
| `fitness_reports` | `/app/reports` | User reports organized by user_id |

### Reports Structure
```
/app/reports/
├── john_doe/
│   ├── john_doe_2026-02-03.txt
│   ├── john_doe_2026-02-03.json
│   └── john_doe_2026-02-02.txt
├── jane_smith/
│   └── jane_smith_2026-02-03.txt
```

## Extending the System

### Add a New Agent

1. Create agent file in `src/agents/`
2. Define system prompt and tools
3. Add to team in `src/agents/team.py`

### Add New Tools

1. Create tools in `src/tools/`
2. Import in agent that will use them
3. Add to agent's `tools` list

## License

MIT
