# Starting Odoo (local)

## Prerequisites

- Docker (for PostgreSQL, pgAdmin, MailHog, and nginx)
- Python 3.12+ and the project `.venv`
- Dependencies from `requirements.txt` (includes `gevent` / `greenlet` for websockets when using workers)
- Linux/WSL for `--workers` and the gevent websocket process (not supported on native Windows)

## 1. Start Docker services

```bash
cd ~/odoo
docker compose up -d
```

This starts:

| Service  | URL / port              | Credentials              |
|----------|-------------------------|--------------------------|
| Postgres | `localhost:5432`        | user `odoo` / password `odoo` |
| pgAdmin  | http://localhost:5050   | `admin@local.dev` / `admin` |
| MailHog  | http://localhost:8025   | (SMTP on `1025`)         |
| nginx    | http://localhost **or** http://localhost:8069 | Proxies Odoo HTTP + websockets |

nginx binds host ports **80** and **8069**. For classic Dev (Odoo on 8069 directly), stop nginx first: `docker compose stop nginx`.

## 2. Activate the venv and install deps

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

Confirm gevent is installed (needed for websockets with workers):

```bash
python -c "import gevent; print(gevent.__version__)"
```

## 3. Start Odoo (dev)

With `--workers` omitted (default `0`), HTTP and websockets share one port — no reverse proxy needed.

Stop nginx so port 8069 is free, then:

```bash
docker compose stop nginx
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

## 4. Update a module

After changing Python/XML for a module, update it (replace `module_name` with the technical name, e.g. `aarealstate`):

```bash
./odoo-bin -d odoo_dev --addons-path=addons --db-filter=odoo_dev --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo -u module_name
```

Update several modules at once:

```bash
./odoo-bin -d odoo_dev --addons-path=addons --db-filter=odoo_dev --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo -u module_a,module_b
```

## 5. Production-like run

No `--dev` (assets minified), no demo data, multiprocess workers.

Odoo listens on **8070** (HTTP workers) and **8072** (gevent websockets). nginx on **80** / **8069** proxies browsers to those ports so `/websocket` never hits a prefork worker.

1. Stop any Odoo still bound to 8069.
2. Start nginx (and the rest):

```bash
docker compose up -d
```

3. Start Odoo:

```bash
./odoo-bin \
  -d odoo_prod \
  --addons-path=addons \
  --db-filter=^odoo_prod$ \
  --db_host=127.0.0.1 \
  --db_port=5432 \
  --db_user=odoo \
  --db_password=odoo \
  --without-demo=all \
  --http-port=8070 \
  --workers=2 \
  --max-cron-threads=1 \
  --gevent-port=8072 \
  --proxy-mode
```

4. Open **http://localhost:8069** or **http://localhost** (nginx). Do **not** open `:8070` in the browser.

| Flag | Meaning |
|------|---------|
| `-d odoo_prod` | Separate production-like database |
| `--without-demo=all` | Do not load demo data |
| `--http-port=8070` | HTTP workers (internal; nginx proxies to this) |
| `--workers=2` | Multi-process HTTP workers (Linux/WSL); also enables the gevent websocket worker |
| `--max-cron-threads=1` | Cron jobs in a dedicated process |
| `--gevent-port=8072` | Port for the gevent / websocket worker |
| `--proxy-mode` | Trust `X-Forwarded-*` headers from nginx |

Update a module on the prod DB:

```bash
./odoo-bin -d odoo_prod --addons-path=addons --db-filter=^odoo_prod$ --db_host=127.0.0.1 --db_port=5432 --db_user=odoo --db_password=odoo --without-demo=all --http-port=8070 -u module_name
```

## 6. Websockets

Real-time features (Discuss, bus notifications, live updates) use `/websocket`.

| Mode | Ports | What to do |
|------|-------|------------|
| Dev (`workers=0`) | Odoo on `8069` | Stop nginx; open `:8069` directly |
| Prod (`workers>0`) | Odoo `8070` + gevent `8072`; nginx `80`/`8069` | Open nginx URL only |

If the browser talks to a prefork worker for `/websocket`, you get:

`Couldn't bind the websocket. Is the connection opened on the evented port (8072)?`

### Requirements

- `gevent` and `greenlet` from `requirements.txt` (`pip install -r requirements.txt`)
- `--workers` ≥ 1 so the gevent worker starts
- nginx from `docker compose` (config: [`nginx/odoo.conf`](nginx/odoo.conf))
- `--proxy-mode` when Odoo sits behind that proxy

### Apply with nginx (docker compose)

[`nginx/odoo.conf`](nginx/odoo.conf) proxies:

- `/` → host Odoo on **8070**
- `/websocket` → host gevent on **8072**

```bash
docker compose up -d
# run the production-like odoo-bin command (--http-port=8070 --workers --gevent-port --proxy-mode)
# browse http://localhost:8069  (or http://localhost)
```

Official reference: [Odoo 19 deploy / websocket](https://www.odoo.com/documentation/19.0/administration/on_premise/deploy.html).
