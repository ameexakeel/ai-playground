# Run code
`py -m uv run uvicorn app.main:app --reload` => [app is the name of the FastAPI variable]

# Start a embedding worker to create embeddings  
`uv run python -m app.worker.embedding_worker`

# Docker
`docker compose start`

- start dev containers
`docker compose --profile dev start`

# Migration
- Initiate the alembic for first time
`py -m uv run alembic init migrations`

- Run after creating/updating models
`py -m uv run alembic revision --autogenerate -m "Message"`

- implement the changes in db
`py -m uv run alembic upgrade head`