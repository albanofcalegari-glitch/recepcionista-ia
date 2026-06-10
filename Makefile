.PHONY: dev down build logs db-shell migrate seed test ngrok

# Levantar todos los servicios
dev:
	docker compose up --build

# Levantar en background
dev-bg:
	docker compose up --build -d

# Bajar todo
down:
	docker compose down

# Rebuild
build:
	docker compose build --no-cache

# Ver logs
logs:
	docker compose logs -f backend

# Shell de PostgreSQL
db-shell:
	docker compose exec db psql -U postgres -d recepcionista

# Generar nueva migración (usar: make migrate msg="descripcion")
migrate:
	docker compose exec backend alembic revision --autogenerate -m "$(msg)"

# Aplicar migraciones
migrate-up:
	docker compose exec backend alembic upgrade head

# Revertir última migración
migrate-down:
	docker compose exec backend alembic downgrade -1

# Seed data de prueba
seed:
	docker compose exec backend python -m scripts.seed

# Tests
test:
	docker compose exec backend python -m pytest tests/ -v

# Abrir ngrok (requiere ngrok instalado)
ngrok:
	ngrok http 8000
