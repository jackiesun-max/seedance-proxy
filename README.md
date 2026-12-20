# Seedance API Proxy

A small authenticated proxy for the Volcano Engine Ark video generation API.

## Endpoints

- `GET /health` — health check (no authentication)
- `POST /contents/generations/tasks` — create a generation task
- `GET /contents/generations/tasks/{task_id}` — query a task

Send `X-Proxy-Token: <PROXY_TOKEN>` with both API requests. The Ark API key stays on the server as `ARK_API_KEY`.

## Render environment

`render.yaml` configures the Docker web service. Set `ARK_API_KEY` in the Render dashboard after creating the service. Render generates `PROXY_TOKEN` during Blueprint sync.

## Create a task

POST `/contents/generations/tasks` with a JSON body accepted by the Ark API. If `model` is omitted, the configured `ARK_MODEL` endpoint is used.
