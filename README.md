# Automated CI/CD Pipeline for Tests & Images (Render Ready)

FastAPI service with `pytest` CI, multi-event GitHub Actions workflow, Docker Hub image publishing, and Render Docker deployment support.

## Endpoints
- `GET /health` -> `{"status":"ok"}`

## Deploy on Render
1. Push this repository to GitHub (`github.com/suraj29112005/cicd-docker-pipeline`).
2. In Render Dashboard, choose **New + -> Blueprint** (or **Web Service** connected to the repo with **Docker** runtime).
3. Render reads `render.yaml` and checks `/health`.
4. Optional auto-trigger from GitHub Actions: add `RENDER_DEPLOY_HOOK` under **Repo Settings -> Secrets and variables -> Actions**.
