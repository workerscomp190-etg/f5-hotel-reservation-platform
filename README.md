# F5 Hotel Reservation Platform — Backend Scaffold

This is the first backend foundation for the **agent-only** F5 hotel reservation platform. It is a development scaffold, not a production reservation system.

## Included

- FastAPI service with liveness and database-readiness endpoints.
- PostgreSQL-ready SQLAlchemy 2.x data model and Alembic migration setup.
- Multi-agency structure: agencies, branches, agent accounts and role field.
- Password hashing with Argon2 and short-lived JWT bearer access tokens.
- Agent authentication endpoints; there is no public customer booking portal.
- Audit log, offer snapshot, guest and reservation records.
- Idempotency record structure for safe future write operations.
- Separate Expedia Rapid and RateHawk adapter interfaces.
- Render Blueprint for a starter API + PostgreSQL deployment in Ohio.

## Explicitly not included

- No production-ready UI, user invitation/reset flow, MFA, refresh-token rotation, or full authorization matrix.
- No live Expedia Rapid API calls.
- No live RateHawk API calls.
- No live hotel search, quote revalidation, reservation, change, retrieval, or cancellation.
- No card processing, payment collection, email sending, property messaging, or customer portal.
- No production data, supplier credentials, or customer data.

The supplier adapters always report `implemented=false` and raise an error if a call is attempted. Merely setting environment variables cannot activate them.

## Local development

1. Use Python 3.11 or newer.
2. Create and activate a virtual environment.
3. Install the package and development dependencies:

   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   pip install -e ".[dev]"
   ```

4. Copy `.env.example` to `.env`. Replace `JWT_SECRET_KEY` with a random value of at least 32 characters.
5. Create the local schema:

   ```bash
   alembic upgrade head
   ```

6. Create the first agency administrator:

   ```bash
   python -m app.bootstrap_admin
   ```

7. Start the API:

   ```bash
   uvicorn app.main:app --reload
   ```

8. Open `http://127.0.0.1:8000/docs` for the development OpenAPI page.

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health/live` | Process liveness |
| GET | `/health/ready` | Database readiness |
| POST | `/api/v1/auth/token` | Agent login; OAuth2 form fields `username` (email) and `password` |
| GET | `/api/v1/auth/me` | Current authenticated agent |
| GET | `/api/v1/suppliers` | Supplier integration readiness |

## Initial roles

The model includes `admin`, `manager`, `agent`, and `read_only` role values. The initial scaffold only uses authentication and basic role primitives; enforce and test the full role matrix before a production launch.

## Supplier integration rules

Expedia Rapid and RateHawk must remain separate adapters. Before either goes live:

1. Obtain supplier approval and current API documentation.
2. Configure credentials through Render's secret/environment controls, not Git, Notion, or source files.
3. Implement supplier-specific request signing/authentication, rate mapping, error mapping and response parsing.
4. Store supplier IDs, quote timestamps, full price breakdowns and cancellation terms without collapsing supplier-specific policy.
5. Revalidate the offer immediately before a booking.
6. Require explicit agent approval if price, availability, room, board or cancellation terms materially change.
7. Use idempotency where the supplier supports it. When a booking request times out, retrieve/reconcile its state before attempting another booking.
8. Record all quote, booking, modification and cancellation actions in the audit trail.
9. Run contract tests against supplier sandbox/test environments before production access.

## Reservation safety and data protection

- Do not store card numbers or CVV.
- Do not use real guest data in development or tests.
- Guest contact information is personal data. Before production, add field-level encryption or a managed encryption design, access logging, retention/deletion rules, backups, and a privacy review.
- Restrict each query by agency and, where applicable, branch. The schema contains tenant identifiers, but full tenant isolation is not complete in this scaffold.
- Add MFA, invitation and password reset, login throttling, session revocation, security monitoring, and a reviewed permissions matrix.
- Do not rely on the scaffold's bootstrap script once an agency exists.

## Database and migration note

The initial Alembic revision bootstraps the current SQLAlchemy metadata to establish a first schema. Treat subsequent schema changes as reviewed Alembic migrations; do not edit an already-applied migration. Replace the initial metadata-bootstrap pattern with a fully explicit migration before production hardening.

## Render deployment

`render.yaml` declares:
- one Python API web service,
- one PostgreSQL database,
- Ohio region,
- free starter plans,
- generated JWT secret,
- automatic deploys turned off.

This Blueprint is not applied. Render will need to validate the pushed file and display a resource plan for review. Free plans are suitable only for early smoke tests; evaluate uptime, capacity, backups, database lifetime and cost before using real business traffic or guest data.

## Suggested next engineering milestones

1. Expand the permission model and add tenant-isolation tests.
2. Add explicit Alembic migrations and automated CI.
3. Implement supplier contract adapters separately for Expedia Rapid and RateHawk.
4. Add quote revalidation and draft/approve/submit booking orchestration with durable idempotency.
5. Add secure guest data handling, notifications, property servicing and operational reconciliation.
6. Connect the agent dashboard to the API only after authentication and workflows are complete.
