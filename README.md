# SmartGrid Energy Optimizer

Production-ready Streamlit application for smart energy forecasting, tariff simulation, and optimization insights.

## Stack

- Streamlit dashboard: `streamlit_app.py`
- Single dependency file: `requirements.txt`
- Single Docker image: `Dockerfile`
- Single compose stack: `docker-compose.yml`
- Single CI/CD pipeline: `.github/workflows/pipeline.yml`

## Local Run

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open http://localhost:8501

## Docker Run (Production Style)

```bash
docker compose up --build -d
```

Open http://localhost:8501

## Deploy to Streamlit Community Cloud

1. Push repository to GitHub.
2. Create a new app in Streamlit Community Cloud.
3. Main file path: `streamlit_app.py`.
4. Requirements file: `requirements.txt`.

## CI/CD Pipeline

Workflow: `.github/workflows/pipeline.yml`

- Runs tests on pull requests and pushes.
- Builds and publishes Docker image to GHCR on non-PR runs.
- Optional remote deploy via SSH if secrets are configured.

Required deploy secrets:

- `DEPLOY_HOST`
- `DEPLOY_USER`
- `DEPLOY_SSH_KEY`
- `DEPLOY_PATH`

## Optional Environment Variables

- `APP_PORT` (default: `8501`)
- `IMAGE_TAG` (default: `latest`)
