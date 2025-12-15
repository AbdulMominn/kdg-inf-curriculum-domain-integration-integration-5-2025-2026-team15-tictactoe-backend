# TicTacToe Backend & Frontend

A full-stack TicTacToe application with AI player capabilities, game logging, and machine learning dataset generation.

## 🎯 Project Overview

This project consists of:
- **Backend**: FastAPI-based REST API for TicTacToe game logic
- **Frontend**: React + TypeScript + Vite user interface
- **Database**: PostgreSQL for game logging and analytics
- **ML Pipeline**: DVC-managed datasets for training AI models
- **Storage**: MinIO for dataset versioning

## 📋 Table of Contents

- [Prerequisites](#prerequisites)
- [Project Structure](#project-structure)
- [Setup Instructions](#setup-instructions)
- [Running the Application](#running-the-application)
- [Working with Datasets](#working-with-datasets)
- [Development](#development)
- [Testing](#testing)
- [API Documentation](#api-documentation)
- [Docker Services](#docker-services)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

## 🔧 Prerequisites

- **Python**: 3.11 or higher
- **Node.js**: 16.x or higher
- **Docker**: 20.x or higher
- **Docker Compose**: 2.x or higher
- **Git**: Latest version

## 📁 Project Structure

Project follows a modular architecture with clear separation of concerns:

- `backend/api/` - FastAPI routes and schemas
- `backend/core/` - Core game logic
- `backend/domain/` - Domain models (players, strategies)
- `backend/services/` - Business logic orchestration
- `backend/data/` - Database access, dataset management, DVC tracking
- `backend/tests/` - Comprehensive test suite
- `frontend/frontend-vite/` - React + TypeScript UI
- `docker/` - Docker Compose configuration for all services

## 🚀 Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd tictactoe-backend
```

### 2. Backend Setup

#### Create Python Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment:

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux/Mac:**
```bash
source .venv/bin/activate
```

#### Install Python Dependencies

```bash
pip install -r requirements.txt
```

#### Install DVC with S3 Support

```bash
pip install dvc[s3]
```

### 3. Frontend Setup

```bash
cd frontend/frontend-vite
npm install
cd ../..
```

### 4. Docker Services Setup

Start all required services (PostgreSQL, MinIO, Nginx):

```bash
docker-compose -f docker/docker-compose.yaml up -d
```

This starts:
- **PostgreSQL**: Database on port `5434`
- **MinIO**: Object storage on ports `9000` (API) and `9001` (Console)
- **Nginx**: Reverse proxy on port `3000`

#### Initialize Database

```bash
# Connect to PostgreSQL and run schema
docker exec -i tictactoe-postgres psql -U postgres -d tictactoe < backend/data/schema.sql
```

Or manually:
```bash
docker exec -it tictactoe-postgres psql -U postgres -d tictactoe
# Then paste contents of backend/data/schema.sql
```

### 5. Configure MinIO for DVC

#### Access MinIO Console

1. Open `http://localhost:9001`
2. Login with:
   - **Username**: `minioadmin`
   - **Password**: `minioadmin`

#### Create DVC Bucket

1. Click **Buckets** → **Create Bucket**
2. Name: `tictactoe-dvc`
3. Click **Create Bucket**

#### Configure DVC Remote

```bash
# Add MinIO as default remote
dvc remote add -d minio s3://tictactoe-dvc/datasets
dvc remote modify minio endpointurl http://localhost:9000
dvc remote modify minio access_key_id minioadmin
dvc remote modify minio secret_access_key minioadmin
```

### 6. Pull Datasets

```bash
dvc pull
```

This downloads all versioned datasets from MinIO to `backend/data/datasets/`.

## ▶️ Running the Application

### Option 1: Using Docker Compose (Recommended)

```bash
cd docker
docker-compose up -d
```

**⏳ Wait ~1 minute** for the frontend to compile and start.

Access the application at: **http://localhost:3000/tictactoe**

### Option 2: Manual Development Mode

#### Start Backend

```bash
# Activate virtual environment first
.venv\Scripts\activate  # Windows
# or
source .venv/bin/activate  # Linux/Mac

# Start FastAPI server
cd backend
uvicorn api.app:app --reload --host 0.0.0.0 --port 8000
```

Backend API available at: **http://localhost:8000**

#### Start Frontend

```bash
cd frontend/frontend-vite
npm run dev
```

Frontend available at: **http://localhost:5173**

## 📊 Working with Datasets

### Generate New Game Data

```bash
cd backend/data
python self_play_collect.py
```

This runs AI vs AI games and logs them to PostgreSQL.

### Export Dataset from Database

```bash
cd backend/data
python export_dataset.py
```

This exports games from PostgreSQL to Parquet format.

### Track New Dataset with DVC

```bash
cd backend/data/datasets

# Track the file
dvc add v3_games.parquet

# Push to MinIO
dvc push

# Commit DVC metadata
git add v3_games.parquet.dvc .gitignore
git commit -m "Add v3 games dataset"
```

### Verify Dataset Integrity

```bash
cd backend/data
python verify_dataset.py
```

## 🔨 Development

### Environment Variables

Create `.env` file in project root:

```env
# Database
DATABASE_URL=postgresql://postgres:postgres@localhost:5434/tictactoe

# MinIO
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET=tictactoe-dvc

# API
API_HOST=0.0.0.0
API_PORT=8000
```

### Code Style

**Python**: PEP 8
```bash
# Install formatters
pip install black flake8

# Format code
black backend/

# Lint
flake8 backend/
```

**TypeScript**: ESLint + Prettier
```bash
cd frontend/frontend-vite

# Lint
npm run lint

# Format
npm run format
```

## 🧪 Testing

### Run Backend Tests

```bash
# Activate virtual environment
.venv\Scripts\activate

# Run all tests
pytest backend/tests/

# Run with coverage
pytest --cov=backend backend/tests/

# Run specific test file
pytest backend/tests/test_core_tictactoe.py
```

### Run Frontend Tests

```bash
cd frontend/frontend-vite
npm test
```

### View Logs

```bash
# All services
docker-compose -f docker/docker-compose.yaml logs -f

# Specific service
docker-compose -f docker/docker-compose.yaml logs -f postgres
docker-compose -f docker/docker-compose.yaml logs -f minio
docker-compose -f docker/docker-compose.yaml logs -f frontend
```

### Stop Services

```bash
docker-compose -f docker/docker-compose.yaml down
```

### Reset Everything

```bash
# Stop and remove containers, networks, volumes
docker-compose -f docker/docker-compose.yaml down -v

# Remove all data
rm -rf backend/data/datasets/*.parquet
```

## 🔍 Troubleshooting

### Frontend doesn't load
- Wait 1-2 minutes after starting containers
- Check logs: `docker-compose -f docker/docker-compose.yaml logs -f frontend`
- Verify Nginx is running: `docker ps | grep nginx`

### Database connection errors
- Verify PostgreSQL is running: `docker ps | grep postgres`
- Check credentials in `docker-compose.yaml`
- Ensure schema is initialized: `docker exec -it tictactoe-postgres psql -U postgres -d tictactoe -c "\dt"`

### DVC push fails
- Verify MinIO is running: `docker ps | grep minio`
- Check bucket exists in MinIO console at `http://localhost:9001`
- Verify DVC remote configuration: `dvc remote list -v`

### Dataset not found after `dvc pull`
- Ensure you've run `dvc push` at least once from a machine with the dataset
- Check MinIO console for uploaded files
- Verify DVC remote URL is correct: `dvc remote list -v`

### Port conflicts
- If ports 3000, 5432, 8000, 9000, or 9001 are in use, modify them in `docker/docker-compose.yaml`
