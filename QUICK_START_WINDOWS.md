# Windows Quick Start

## Recommended: Docker Desktop

1. Install and open Docker Desktop.
2. Extract the project ZIP.
3. Open PowerShell in the extracted `handbookhub-enterprise` folder.
4. Run:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

5. Wait until the frontend and backend show as started.
6. Open `http://localhost:3000`.

## Demo accounts

- Reader: `reader@handbookhub.local` / `Reader@12345`
- Admin: `admin@handbookhub.local` / `Admin@12345`

The reader account can open books, save progress, add notes, bookmark, favorite, and rate. The admin account also sees **Admin Studio**, where you can create records and upload your own PDFs.

## Stop the application

```powershell
docker compose down
```

## Reset all local data

```powershell
docker compose down -v
docker compose up --build
```

## Common issue

When port `3000`, `8000`, `5432`, or `6379` is already in use, stop the application using that port or change the host-side port in `docker-compose.yml`.
