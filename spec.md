# PAI Academy — Phase 1 Requirements & Design Spec

Status: **Draft for engineering review — brand/security/UX baselines below are proposed defaults, not yet signed off (see §0).**
Source: derived from `intend.md` (project intent, committed 238949d).
Audience: engineering team implementing Phase 1 from an empty repository (no existing code).

---

## 0. Important caveats before you read this

This spec was written against a **greenfield repository** — at the time of writing, the repo contains only `intend.md` and no application code, no design system, no documented brand guidelines, and no written security policy. Where `intend.md` doesn't specify something, this document proposes a default and marks it **[PROPOSED]**. Treat every `[PROPOSED]` item as a decision the product/design/security owners must confirm or override before engineering treats it as final — do not let it silently calcify into "the standard" without sign-off.

Where defaults could plausibly conflict with a real policy once one exists (e.g. a future brand guide mandating a non-WCAG-compliant color, or a future security policy requiring something stricter/looser than below), **flag the conflict instead of guessing** — see §9 "Areas of Concern" for the ones already visible from `intend.md` itself.

---

## 1. Purpose and Scope

Build PAI Academy Phase 1: a public training-institute website plus student, trainer and admin portals, as scoped in `intend.md` §3. This spec translates that intent into:

- a concrete system architecture,
- a module-by-module requirements breakdown (requirement IDs preserved from `intend.md` for traceability),
- security, privacy and accessibility baselines,
- API and data model shape,
- and a list of open risks/contradictions engineering should not silently resolve on their own.

Out of scope for Phase 1 (explicitly deferred per `intend.md` §3): PUB-09 through PUB-11, STU-08, STU-11, STU-13, ADM-14, ADM-15, ADM-17, ADM-18 (not enumerated in intend.md, assumed deferred since not listed in the "build" ranges — **[PROPOSED] confirm with product owner that gaps in the ID ranges are intentional deferrals, not omissions**).

---

## 2. Architecture

### 2.1 Stack (per intend.md §4, made concrete)

| Layer | Choice | Notes |
|---|---|---|
| Frontend | React 18 + TypeScript, Vite | SPA, no SSR needed for Phase 1 |
| Styling | Tailwind CSS | Utility-first; pairs with a shared design-token file (§4) |
| Backend | Python, FastAPI | Chosen over Django REST Framework for lighter footprint and native async support (needed for webhook handling under load) — **[PROPOSED] confirm with backend lead** |
| DB | PostgreSQL | Chosen over MySQL for native JSON columns (useful for flexible settings/content blocks) and stronger constraint support — **[PROPOSED]** |
| ORM/migrations | SQLAlchemy 2.0 + Alembic | |
| Auth | JWT (short-lived access + rotating refresh token), server-side RBAC | |
| Charts | Recharts | Admin dashboards only |
| Payments | Razorpay hosted checkout | India-first GST/INR support |
| File storage | S3-compatible (e.g. Wasabi/AWS S3) or Azure Blob | Recordings and materials behind signed, time-limited URLs — never public ACLs |
| Email | Brevo or SendGrid | Transactional only in Phase 1 (no marketing sends) |
| PDF | WeasyPrint | Invoices and certificates |

### 2.2 Backend layering

```
app/
  routers/        # HTTP boundary only: request/response schemas, status codes
  services/       # business rules (fee calc, GST, attendance, access control)
  repositories/    # data access, no business logic
  models/          # SQLAlchemy ORM models
  schemas/         # Pydantic request/response contracts
  core/            # auth, settings, security utilities
  tasks/           # background jobs (seat-hold expiry, reminder emails)
```

Rule: routers never call repositories directly, and services never import from routers. This keeps authorization checks centralized in services, not scattered across endpoints.

### 2.3 Frontend structure

```
src/
  app/            # routing, layout shells per role (public/student/trainer/admin)
  features/       # one folder per domain (courses, batches, payments, attendance, ...)
  components/     # shared, brand-token-driven UI primitives
  lib/            # api client, auth context, formatting (UTC->IST)
```

### 2.4 Role-based access control

- Roles: `visitor` (unauthenticated), `student`, `trainer`, `admin`, `super_admin`.
- A single account may hold multiple roles (per intend.md §2) — model as a join table `user_roles(user_id, role)`, not a single enum column.
- Every protected endpoint re-derives the resource owner server-side (e.g. "is this enrolment's `student_id` == the authenticated user's id") — **never trust a role claim alone to authorize access to a specific record.** This directly implements intend.md's acceptance criterion #10 (§6).

---

## 3. Data Model (high-level)

Core entities, Phase 1 scope only:

- `users`, `user_roles`
- `courses`, `fee_plans`, `batches`, `sessions`
- `enrolments` (student ↔ batch, with status: `pending_payment`, `waitlisted`, `confirmed`, `dropped`, `moved`)
- `payments`, `invoices`, `coupons`
- `attendance_records` (session ↔ student, status: `present`, `late`, `absent`)
- `recordings`, `materials` (batch-scoped, access gated by enrolment status)
- `announcements`
- `audit_log` (actor, action, entity, before/after, timestamp) — required by intend.md §3 "record audit context"
- `settings` (key/value, admin-editable — GST rate, grace period, join-window minutes, etc., per intend.md §5)

All timestamps stored in UTC (`timestamptz`), converted to IST at the presentation layer only — never store IST directly (intend.md §5).

---

## 4. Brand, Design & UX Baseline — **[PROPOSED, pending design sign-off]**

No brand guideline document exists yet. Until one is supplied, engineering should build against a **neutral, swappable token layer**, not hard-coded colors/fonts, so a real brand pass later is a token-file change, not a rewrite.

- Define all color, spacing, radius, and type-scale values as CSS variables / Tailwind theme tokens in one file (`tailwind.config.ts`), never inline hex values in components.
- Placeholder palette: neutral grays + one accent (indigo) at WCAG AA contrast (≥4.5:1 for text) in both a light and a dark theme. Swap when the real brand guide (colors, "pi symbol" logo, trainer photography style — intend.md §8) arrives.
- Typography: system font stack until a brand font is specified.
- Accessibility: WCAG 2.1 AA minimum — keyboard navigable, visible focus states, alt text on all content images, form fields with associated labels and error text tied via `aria-describedby`.
- Responsive baseline: mobile-first, verified at 375px width per intend.md acceptance criterion #11, then up through tablet/desktop breakpoints.
- Content editability (intend.md §3 "all public text... editable from admin without code changes"): model public page copy as structured content blocks in the DB (not hard-coded JSX strings), with an admin content editor. This is a real architectural requirement, not just a UX nicety — flag early, it affects how every public page component is built.

**Open item:** intend.md §8 lists brand colors, logo, and trainer profiles as unresolved "Open Decisions." Phase 1 UI work can proceed against placeholder tokens, but public launch should not ship until that decision lands — swapping tokens late is cheap, but photography/content that assumes a particular brand voice is not.

---

## 5. Security Baseline — **[PROPOSED defaults layered on intend.md §7, pending security sign-off]**

Intend.md §7 already states firm rules; this section makes them concrete and adds standard controls it doesn't mention.

### 5.1 From intend.md (authoritative, not proposed)
- Hash passwords (bcrypt/argon2), lock account after 5 failed logins.
- Verify Razorpay payment signatures and webhook signatures server-side; never trust client-side redirect state as proof of payment.
- Never store card details (Razorpay hosted checkout keeps PAN out of our systems entirely — confirm checkout integration never touches raw card fields, only tokens/order IDs).
- Parameterized DB access via ORM only — no raw string-interpolated SQL.
- Meeting/recording links must never appear in any public API response, including for authenticated-but-unauthorized users (e.g. a student should get a 403, not a 200 with the link omitted — omission-only is an easy bug class to introduce accidentally).
- Automated DB backups, 30-day retention.

### 5.2 [PROPOSED] standard controls not mentioned in intend.md
- CSRF protection on any cookie-based session flows (if JWTs are stored in `httpOnly` cookies rather than passed via `Authorization` header — pick one and state it explicitly; mixing is a common source of token-leak bugs).
- Rate limiting on auth endpoints (login, password reset, signup) independent of the 5-failed-login lockout, to blunt credential-stuffing and enumeration.
- Input validation at the API boundary via Pydantic schemas with explicit max lengths — not just "ORM prevents SQLi," since XSS/stored-HTML injection into content blocks (§4) is a separate risk given admin-editable public content.
- Signed, short-TTL URLs for recordings/materials in object storage (not long-lived public links), re-issued per request after an authorization check.
- Webhook endpoints (Razorpay) must be idempotent — a replayed or duplicate webhook must not double-apply a payment or double-create an invoice.
- Secrets (DB creds, Razorpay keys, JWT signing key, email provider keys) via environment variables / a secrets manager, never committed — add a pre-commit check or `.gitignore` discipline for `.env`.
- Dependency and container image scanning in CI before deploy (not stated in intend.md, but "security policy" was named explicitly in the request, so flagging it as a gap).

### 5.3 Conflict watch
No actual written security policy exists to conflict with yet. The item to watch: if/when one is supplied, re-check it against the JWT-vs-session choice above and against the "never store card details" + "hosted checkout" combination, since some stricter PCI-adjacent policies forbid any client-side payment SDK at all (Razorpay's checkout.js runs client-side) — confirm that's acceptable once a real policy exists.

---

## 6. Module Requirements

Requirement IDs retained from intend.md for traceability. Each gets: what it does, data touched, and the one or two non-obvious design decisions engineering needs, not a restatement of the one-line intend.md description.

### 6.1 Public Website (PUB-01–08, PUB-12)
- All copy, fees, dates, and policy text are DB-backed content blocks editable from admin (§4) — not hard-coded.
- Course listing/search/filter (PUB-04) must be server-paginated; do not ship a client-side filter over an unbounded course list.
- Signup/login/password recovery (PUB-07) issues a verification email before activating a student account; password reset tokens are single-use and time-limited (e.g. 30 min).
- Enquiry/contact (PUB-06) form is rate-limited and validated server-side (spam/abuse surface, since it's the one unauthenticated write endpoint on the public site).

### 6.2 Student Portal (STU-01–07, 09, 10, 12, 14)
- Dashboard/upcoming class (STU-01) queries the *next* session across all the student's confirmed enrolments — define "next" as nearest future session start in UTC, surfaced in IST.
- Join-live-class (STU-04) and protected recordings (STU-05): both re-check enrolment status and payment/overdue state server-side at request time, not just at page load — a status can change (e.g. payment becomes overdue) between page load and click.
- Attendance (STU-06): read-only to the student; written only by the join-flow service logic (§7 business rules), never directly editable by student or trainer after the fact without an admin audit trail entry.
- Payments/invoices (STU-07): student can view/download invoices (PDF) but never edit them; refund requests go through admin approval (ADM-xx), not a student-side self-service refund.

### 6.3 Admin Portal (ADM-01–13, 16, 19–21)
- All list views (courses, batches, students, payments, attendance) support search, filter, sort, pagination, and CSV/Excel export (intend.md §3) — build this as one shared data-table component/pattern, not reimplemented per module, to avoid inconsistent export behavior.
- Create/edit/refund operations validate input server-side and write to `audit_log` with actor, before/after state, and timestamp (intend.md §3 "record audit context").
- Refunds (ADM §5) require an admin approval step and a mandatory reason field — this is a workflow (request → approve/deny → execute), not a single mutation.
- Users & roles (ADM-19ish) must prevent privilege self-escalation: an admin cannot grant themselves `super_admin`; only an existing `super_admin` can grant that role.

---

## 7. Core Business Rules (from intend.md §5, with implementation notes)

1. **Capacity/waitlist**: batch has a `capacity` and a `confirmed_count`; at capacity, new enrolment attempts are created with status `waitlisted`, not rejected outright.
2. **Pending-payment hold**: on checkout initiation, create a `pending_payment` enrolment and decrement available seats immediately (to prevent oversell), with an expiry timestamp set to +24h; a background job releases expired holds and restores the seat.
3. **Early-bird pricing**: eligible only for a *first* payment before the deadline — re-enrolments, batch transfers, or retried payments after the deadline do not get early-bird pricing even if the original attempt was before the deadline.
4. **Coupons**: at most one per transaction; discount is clamped so the post-discount, pre-GST amount is never negative.
5. **GST**: computed after discounts, shown as a separate line item on the invoice; rate is read from `settings`, defaulting to 18% only if unset (intend.md explicitly flags this as a launch-time open decision, §8 — do not hard-code 18%).
6. **Join window**: join link becomes active 15 minutes before session start and inactive after session end — enforce server-side on the join endpoint itself, not just by hiding the button in the UI.
7. **Attendance marking**: join within session window → `present`; join >15 min after start → `late`. No explicit rule given for a join *before* the 15-minute pre-window — treat as not-yet-available (button disabled), not as an early "present."
8. **Overdue access blocking**: configurable grace period in `settings`; after grace period expires, join/recording access is blocked until payment or an explicit admin override — model the override as an explicit, audited flag on the enrolment, not a silent bypass.
9. **Batch transfer**: moving an enrolment to another batch preserves prior payment and attendance history — implement as updating the enrolment's `batch_id` in place (with an audit log entry), not deleting and recreating the enrolment, so payment/attendance foreign keys stay intact.

---

## 8. Non-Functional Requirements (from intend.md §7)

- Public pages load <3s on 4G.
- Support ≥500 registered users, ≥100 concurrent users at launch.
- Target 99.5% availability.
- Unit test coverage required specifically for: fee calculation, discount/coupon logic, GST calculation, attendance marking, and access-control checks (join/recording gating) — these are the modules where a silent logic bug has direct financial or data-exposure impact, so intend.md singles them out; treat that as a hard gate in CI (merge blocked without tests touching these paths), not a nice-to-have.
- Setup docs + seed data for roles and a Super Admin account must exist before first deploy.

---

## 9. Areas of Concern

These are points where either (a) intend.md's own stated rules pull in different directions, or (b) a default proposed here could conflict with a real brand/security/UX policy once one exists. None of these should be resolved unilaterally by engineering — surface them to product/security/design owners.

1. **GST rate is both "18% default" and "an open decision" (§5 vs §8).** Hard-coding 18% anywhere (including tests) will silently become wrong if the real rate or inclusive/exclusive display choice differs. Build it as a settings-driven value from day one and write tests parameterized over the rate, not pinned to 18%.
2. **Admin override of overdue-blocking vs. "overdue access blocking" as a stated rule (§5).** These aren't contradictory as written (override is clearly meant to be an exception path), but if a future security policy mandates no manual bypass of payment-gated access (a reasonable fraud-prevention stance), it will directly conflict with intend.md's own requirement that overdue blocking be overridable. Flag this now rather than discovering it after the override feature ships.
3. **Razorpay's client-side checkout.js vs. a hypothetical strict "no client-side payment code" security policy.** No such policy exists yet, but it's a common one; if supplied later, it conflicts with intend.md's explicit recommendation of Razorpay *hosted* checkout. Hosted checkout is still the right call for Phase 1 (lowest PCI burden) — just don't assume a future security review will rubber-stamp it without reading how it's embedded.
4. **Backend framework choice (FastAPI vs. Django REST Framework) is explicitly "either/or" in intend.md §4.** This spec picks FastAPI, but that's an engineering-ergonomics call, not something intend.md mandates — if the team has existing Django expertise or infra, this should be revisited before Phase 1 kickoff, not after.
5. **No real brand guideline exists, but intend.md §3 requires public content to be fully admin-editable, including implicitly tone/voice.** An admin editing raw content blocks can accidentally violate brand voice/accessibility (e.g. pasting low-contrast inline styles, non-descriptive link text) with no guardrail. [PROPOSED] the content editor should restrict formatting to a sanitized rich-text subset (no arbitrary HTML/CSS), both for brand consistency and to close the stored-XSS risk noted in §5.2 — this is a second, independent reason to build it that way.
6. **Deferred requirement IDs (§1 above) are inferred, not confirmed.** If PUB-09–11, STU-08/11/13, or ADM-14/15/17/18 were meant to be in Phase 1 and were simply never defined anywhere, Phase 1 scope as built here will be incomplete relative to actual intent. This should be the first thing confirmed with whoever owns the full requirement list, before sprint planning locks in §3's scope as final.

---

## 10. Delivery Plan (from intend.md §9, unchanged)

1. Solution structure, database, migrations, role seed data.
2. Identity and server-side authorization.
3. Public pages and institute content management.
4. Course, fee plan and batch management.
5. Enrolment and Razorpay integration.
6. Student dashboard and protected class resources.
7. Attendance, payments and reporting.
8. Notifications and acceptance testing (against intend.md §6's 11 acceptance criteria, which should become the Phase 1 UAT checklist verbatim).
