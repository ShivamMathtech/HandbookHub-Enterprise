# HandbookHub Architecture

## Request flow

```text
Browser
  -> Next.js web app
  -> FastAPI REST API
       -> PostgreSQL (users, books, interactions, audit metadata)
       -> Redis (cache and future distributed rate limiting)
       -> Storage adapter (PDF binaries and covers)
```

## Bounded modules

- **Identity:** registration, login, token refresh, current user, RBAC
- **Catalog:** published handbooks, categories, search, details, PDF streaming
- **Library:** favorites, bookmarks, ratings, notes, progress, dashboard metrics
- **Publishing:** administrator CRUD, PDF upload, publish/unpublish lifecycle
- **Operations:** health probes, request IDs, migrations, seed data, CI

## Data model

- `users`
- `handbooks`
- `reading_progress`
- `ratings`
- `favorites`
- `bookmarks`
- `notes`

All interaction records use a unique `(user_id, handbook_id)` constraint. This makes writes idempotent and prevents duplicate favorites or ratings.

## Scaling path

1. Run stateless API replicas behind a load balancer.
2. Move PDF storage from the local adapter to S3-compatible storage and serve through a CDN.
3. Cache catalog and handbook detail reads in Redis.
4. Add a background worker for previews, page-count extraction, antivirus scanning, and email.
5. Add an OpenSearch/Elasticsearch index if PostgreSQL full-text search is no longer sufficient.
6. Partition analytics events into a separate event stream and warehouse.
