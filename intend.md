# PAI Academy - Project Intent

> **Status:** Approved for Phase 1 (2026-12-16). Open Decisions in Section 8 remain unresolved and must be settled before final launch.

## 1. Purpose

Build PAI Academy as a public training institute website with:

- public course discovery and enrolment
- a student portal
- an admin portal
- trainer access for owned batches
- secure payments, attendance, progress, recordings and notifications

This document defines the Phase 1 intent. Stable requirement IDs from the build specification can be used for later change requests.

## 2. Target Users and Access

- **Visitor:** browses public pages, submits enquiries and creates an account.
- **Student:** manages personal enrolments, classes, recordings, materials, payments and certificates.
- **Trainer:** manages assigned batches, sessions, attendance, recordings and materials.
- **Admin:** manages institute content, courses, batches, students, payments and reports.
- **Super Admin:** manages all application areas, including system settings and privileged users.

Use server-side role-based access control. One account may hold multiple roles, and every protected request must verify ownership and role access.

## 3. Phase 1 Scope

### Public Website

Build PUB-01 through PUB-08 and PUB-12:

- home page
- institute and trainer information
- course listing, search and filters
- course details
- fee structure
- batch calendar
- enquiry and contact flow
- sign-up, login and password recovery
- privacy, terms and refund policies

All public text, fees, dates and content must be editable from the admin portal without code changes.

### Student Portal

Build STU-01 through STU-07, STU-09, STU-10, STU-12 and STU-14:

- dashboard and upcoming class
- course and batch information
- schedule and calendar
- join-live-class flow
- protected recordings
- course materials
- attendance
- payments and invoices
- announcements
- profile settings

A student must only access their own data. Join links and recordings must be blocked for unpaid, overdue, dropped or expired access states.

### Admin Portal

Build ADM-01 through ADM-13, ADM-16 and ADM-19 through ADM-21:

- operational dashboard
- editable institute content
- courses and fee plans
- batches and sessions
- recordings and materials
- students and enrolments
- offline and online payments
- attendance and progress tracking
- announcements
- reports and exports
- users and roles
- application settings

Admin lists must support search, filtering, sorting, pagination and CSV/Excel export. Create, edit and refund operations must validate input and record audit context.

## 4. Recommended Technology

- React (with TypeScript) for the frontend
- Python with FastAPI or Django REST Framework for the backend API
- PostgreSQL or MySQL for the database
- SQLAlchemy or Django ORM with migrations (Alembic or Django migrations)
- JWT-based authentication and server-side authorization
- Tailwind CSS or Bootstrap 5 for styling
- Chart.js or Recharts for charts
- Razorpay hosted checkout
- S3-compatible or Azure Blob Storage for files
- Email provider such as SendGrid or Brevo
- A Python PDF library (e.g. WeasyPrint or ReportLab) for invoices and certificates

Use a layered backend structure: routers/controllers, services, repositories/data access and shared schemas/models, with a separate React SPA consuming the API. Keep secrets outside source control and use HTTPS in all environments.

## 5. Core Business Rules

- A batch closes to normal enrolment at capacity and routes more requests to waitlist.
- Hold a pending-payment seat for 24 hours, then release it.
- Apply early-bird pricing only to eligible first payments made before the deadline.
- Apply at most one coupon and never reduce fees below zero.
- GST is 18% unless settings define the launch value.
- GST is calculated after discounts and shown separately on invoices.
- Enable a join link 15 minutes before a session and disable it after the session ends.
- Mark joining within session time as Present and joining more than 15 minutes late as Late.
- Store dates in UTC and display in IST.
- Apply configurable overdue-access blocking after the grace period.
- Require administrator approval and a reason for refunds.
- Preserve payments and history when moving an enrolment to another batch.

## 6. Acceptance for Phase 1

Phase 1 is complete when:

1. An admin can create a course, fee plan and batch, and the public pages show the result.
2. A visitor can register, enrol and complete an online test payment.
3. Payment confirmation creates an invoice and updates the confirmed enrolment and seat count.
4. A full batch offers waitlist enrolment.
5. A student can see the next class and join an active session.
6. Joining records attendance and the admin matrix agrees with student attendance totals.
7. A protected recording is visible only to an eligible enrolled student.
8. An overdue payment blocks join and recording access until paid or overridden.
9. Admin can export students, payments and attendance.
10. One student cannot access another student's data by changing a route or request ID.
11. Public and portal pages work at a 375 px mobile width.

## 7. Security and Quality Requirements

- Hash passwords and enforce account lockout after five failed logins.
- Verify payment signatures and webhooks on the server; never trust the browser redirect.
- Never store card details.
- Protect public forms and validate all input.
- Use parameterized database access through the ORM (SQLAlchemy or Django ORM).
- Keep meeting and recording links out of public responses.
- Add automated database backups with 30-day retention.
- Load normal public pages in under three seconds on a 4G connection.
- Support at least 500 registered users and 100 concurrent launch users.
- Aim for 99.5% availability.
- Add unit tests for fee, discount, GST, attendance and access rules.
- Add setup documentation and seed data for roles and a Super Admin.

## 8. Open Decisions

Confirm these before final launch assumptions:

- final course list, fees, durations and first batch dates
- Zoom, Google Meet or Microsoft Teams
- recording host
- GST registration number and inclusive/exclusive display
- refund and installment policy
- domain name and hosting budget
- brand colours, pi symbol logo and trainer profiles
- launch trainer count and whether separate trainer accounts are needed

## 9. Delivery Order

Build in this order:

1. solution structure, database, migrations and role seed data
2. Identity and server-side authorization
3. public pages and institute content management
4. course, fee plan and batch management
5. enrolment and Razorpay integration
6. student dashboard and protected class resources
7. attendance, payments and reporting
8. notifications and acceptance testing
