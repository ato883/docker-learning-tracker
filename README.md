# Docker Learning Tracker

A practical learning app using NGINX (web server), Flask (API) and MySQL (database).

## Start on Windows 11 / Docker Desktop

1. Copy `.env.example` to `.env` and change both passwords:
   ```powershell
   Copy-Item .env.example .env
   notepad .env
   ```
2. From this project folder, build and start:
   ```bash
   docker compose up -d --build
   docker compose ps
   ```
3. Open **http://localhost:8080**.

The first run downloads MySQL and NGINX images and builds the Flask API image.

## Test the app

Add commands such as `docker pull nginx`, `docker container ps -a` and `docker container inspect learning-mysql`. Save explanations, mark commands complete, and delete practice entries.

## Practise commands from Sessions 1–4

```bash
docker image ls
docker container ps
docker container ps -a
docker container inspect learning-nginx
docker container inspect learning-mysql
docker container logs learning-nginx
docker container logs learning-api
docker container logs learning-mysql
docker container exec -it learning-mysql bash
```

Inside MySQL:
```bash
mysql -u root -p
```
Enter the root password from `.env`, then:
```sql
SHOW DATABASES;
USE learning_tracker;
SHOW TABLES;
SELECT * FROM lessons;
exit;
```
Then exit the container shell with `exit`.

Try an interactive temporary container too:
```bash
docker run --rm -it ubuntu:20.04 bash
date
ls -l
apt update
apt install -y iproute2
ip a
exit
```

## Lifecycle

```bash
docker compose stop
docker compose start
docker compose down
```

`docker compose down` removes containers and the project network but keeps the MySQL named volume. To also delete all saved lesson data, run `docker compose down -v` (destructive).

## How your course commands are used

| Course concept | Project practice |
|---|---|
| `docker pull` | Images are pulled automatically on first start; inspect using `docker image ls` |
| `docker image ls` | List NGINX and MySQL images |
| `docker container run -d` | Compose runs long-lived services in background |
| `docker container ps` / `-a` | List running and all containers |
| `docker container inspect` | Inspect service configuration and IPs |
| `docker container exec -it` | Open a shell inside MySQL, API or NGINX |
| `docker container logs` | Read service logs |
| `--name` | Explicit service container names |
| `-e` | MySQL and backend environment configuration |
| `stop` / `start` / `rm` | Practise lifecycle with Compose stop/start/down |
| `--rm` | Run a disposable Ubuntu practice container |

## Architecture

Browser → NGINX (port 8080) → Flask API → MySQL (internal Docker network).

The browser never connects directly to MySQL. MySQL port 3306 is not published to the host. The database uses a named volume so lessons survive container recreation.

## Troubleshooting

```bash
docker compose ps
docker compose logs --tail=100
docker compose logs -f
```
If port 8080 is occupied, change `"8080:80"` in `docker-compose.yml` to `"8081:80"` and run `docker compose up -d` again.

This is a learning project, not a production-hardened deployment. Keep `.env` private and use strong passwords.
