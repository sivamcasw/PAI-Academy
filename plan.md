# PAI Academy — Delivery Plan & Status

Tracks progress against the delivery order defined in `spec.md` §10. Update this file as each step completes; it is the engineering team's running status doc, not a one-time plan.

## Delivery Order (from spec.md §10)

1. **Solution structure, database, migrations, role seed data** — ✅ done (this slice)
2. Identity and server-side authorization — not started
3. Public pages and institute content management — not started
4. Course, fee plan and batch management — not started
5. Enrolment and Razorpay integration — not started
6. Student dashboard and protected class resources — not started
7. Attendance, payments and reporting — not started
8. Notifications and acceptance testing — not started

## Step 1 — What was built

Backend-only skeleton under `backend/`, following the layered structure from spec.md §2.2 (`routers → services → repositories → models`):

- FastAPI app (`app/main.py`) with `GET /health` and `GET /courses`.
- SQLAlchemy models: `User`, `UserRole`, `Course` (`app/models/`), using the portable `sqlalchemy.Uuid` type (native UUID on Postgres, no Postgres-only dialect import — keeps models testable without weakening the Postgres choice in spec.md §2.1).
- Alembic migration `0001_initial` creating `users`, `user_roles`, `courses`.
- `scripts/seed.py` — idempotent; creates a Super Admin user and the four role rows (`student`, `trainer`, `admin`, `super_admin`), per spec.md §8.
- `docker-compose.yml` (repo root) + `backend/Dockerfile` — Postgres 16 + API, for real local/dev use.

## Step 1 — Verification performed

Docker is not installed on this machine, so the documented `docker compose up` path could not be exercised directly. Verified instead with a local Python 3.12 venv against a throwaway SQLite file (not committed), then deleted the venv/db/logs:

- `alembic upgrade head` — applied cleanly.
- `python -m scripts.seed` — run twice; second run added no duplicate rows (idempotent).
- `GET /health` → `{"status": "ok"}`.
- `GET /courses` → `[]`, 200 — confirms the full router→service→repository→DB path.
- Direct DB read confirmed all 4 role rows present.

**Not yet verified**: the actual `docker compose up` path against real Postgres. Before trusting this in CI/deploy, someone with Docker available should run:

```
docker compose up --build -d
docker compose exec api alembic upgrade head
docker compose exec api python -m scripts.seed
curl http://localhost:8000/health
curl http://localhost:8000/courses
```

## Known follow-ups

- Dockerfile `CMD`/exec users must invoke the seed script as `python -m scripts.seed`, not `python scripts/seed.py` — the latter fails with `ModuleNotFoundError: No module named 'app'` since `app` is only importable as a package from `backend/`.
- Frontend scaffold (Vite + React + TS) is not part of this slice — deferred per the plan approved for this round.
- Step 2 (auth/JWT, RBAC enforcement per spec.md §2.4) is the next slice.

## Open items carried from spec.md §9 (Areas of Concern)

Not resolved by this slice — still pending product/security sign-off before they affect later steps:
- GST rate must stay settings-driven, never hard-coded (affects step 4/5).
- Overdue-access admin override vs. a possible future no-bypass security policy (affects step 7).
- Confirm whether the requirement-ID gaps (PUB-09–11, STU-08/11/13, ADM-14/15/17/18) are intentional Phase 1 deferrals.
