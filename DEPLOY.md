# AI EVAL NeSyOps - Deployment Guide

## Prerequisites

- Python 3.12+
- CMake 3.15+
- C++20 compatible compiler
- Make

## Local Development

```bash
git clone https://github.com/rafaelcontente/AI-EVAL-NeSyOps.git
cd AI-EVAL-NeSyOps
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make all
make serve
```

Server: http://localhost:8000

## Docker Deployment

### Build Image

```bash
docker build -t ai-eval:latest .
```

### Run Container

```bash
docker run -p 8000:8000 \
  -e OPENAI_API_KEY=your-key \
  -e ANTHROPIC_API_KEY=your-key \
  ai-eval:latest
```

## Docker Compose

### Development Mode

```bash
docker-compose up ai-eval-dev
```

Server: http://localhost:8000 (with hot reload)

### Production Mode

```bash
docker-compose up -d ai-eval-prod
```

Server: http://localhost:8001

## Environment Variables

Create a `.env` file (never commit):

```
OPENAI_API_KEY=sk-your-key-here
ANTHROPIC_API_KEY=sk-ant-your-key-here
Ollama_BASE_URL=http://localhost:11434
AI_EVAL_DOMAIN=general
```

Then run:

```bash
docker-compose --env-file .env up -d ai-eval-prod
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/evaluate` | POST | Evaluate LLM response |
| `/api/audit` | GET | Audit trail |
| `/api/compliance` | GET | Compliance status |
| `/api/providers` | GET | List providers |

## Health Check

```bash
curl http://localhost:8000/api/health
```

Expected response:

```json
{modules: 7, audit_entries: 0, status: healthy}
```

## Cloud Deployment

### AWS ECS

1. Push image to ECR
2. Create task definition
3. Set environment variables in Secrets Manager

### Google Cloud Run

```bash
gcloud run deploy ai-eval \
  --image gcr.io/PROJECT/ai-eval:latest \
  --port 8000 \
  --allow-unauthenticated
```

### Azure Container Apps

```bash
az containerapp create \
  --name ai-eval \
  --image ai-eval:latest \
  --target-port 8000 \
  --ingress external
```

## Monitoring

### View Logs

```bash
docker-compose logs -f ai-eval-prod
```

### Restart

```bash
docker-compose restart ai-eval-prod
```

### Stop

```bash
docker-compose down
```

## Troubleshooting

**Container won't start:**
- Check `.env` file exists
- Verify API keys are valid
- Port 8000 not in use

**Health check failing:**
- Wait 30s after startup
- Check logs: `docker-compose logs`

**Import errors:**
- Rebuild: `docker-compose build --no-cache`

## Security

- Non-root user in container
- API keys via environment variables only
- HTTPS via reverse proxy (nginx/traefik)
- Immutable audit trail with SHA-256
