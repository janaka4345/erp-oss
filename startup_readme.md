# Starting Odoo (local)

## Prerequisites

- Docker (for PostgreSQL)
- Python 3.12+ and the project `.venv`
- Dependencies from `requirements.txt`

## 1. Start PostgreSQL

```bash
cd ~/odoo
docker compose up -d
```

This starts:

| Service  | URL / port              | Credentials              |
|----------|-------------------------|--------------------------|
| Postgres | `localhost:5432`        | user `odoo` / password `odoo` |
| pgAdmin  | http://localhost:5050   | `admin@local.dev` / `admin` |

## 2. Activate the venv and install deps

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Start Odoo

```bash
./odoo-bin -d odoo_dev --addons-path=addons --db-filter=odoo_dev --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo
```

Then open **http://localhost:8069**.

First run creates the `odoo_dev` database and loads base modules.

### Command breakdown

| Part | Meaning |
|------|---------|
| `./odoo-bin` | Runs the Odoo server from this repo |
| `-d odoo_dev` | Use (or create) the database named `odoo_dev` |
| `--addons-path=addons` | Load modules from the `addons/` folder |
| `--db-filter=odoo_dev` | Only show/allow databases matching `odoo_dev` |
| `--db_host=127.0.0.1` | Connect to Postgres on localhost |
| `--db_port=5432` | Postgres port |
| `--db_user=odoo` | DB username (matches `docker-compose.yml`) |
| `--db_password=odoo` | DB password (matches `docker-compose.yml`) |

### Useful optional flags

| Goal | Flag |
|------|------|
| Install apps on first DB create | `-i base,sale,crm` |
| Update modules after code changes | `-u module_name` |
| Dev mode (assets not minified) | `--dev=all` |
