# Design Decisions

## Lender Requirements Prioritized

### Highest Priority (fully implemented)
- **FICO score thresholds** — every lender has these, different minimums per tier
- **PayNet score thresholds** — Stearns, Apex, Falcon use PayNet
- **Time in business** — universal requirement across all 5 lenders
- **Loan amount ranges** — each lender has different min/max, critical for matching
- **Geographic restrictions** — Apex (CA/NV/ND/VT), Citizens (CA), Advantage+ (US only)
- **Industry exclusions** — Stearns has 15+ excluded industries, Apex has restrictions, Advantage+ excludes trucking
- **Bankruptcy rules** — varying from "no bankruptcy ever" (Advantage+) to "15+ years discharged" (Falcon)
- **Credit history flags** — tax liens, judgements, foreclosures, repossessions, collections (especially strict at Advantage+)
- **Homeownership** — Citizens Bank requires homeownership for Tier 1 and Tier 2
- **US citizenship** — Advantage+ and Citizens Bank require US citizenship
- **Comparable credit** — Falcon requires 70%, Apex requires 50-75% depending on amount

### Medium Priority (implemented)
- **Revolving credit availability** — Apex requires 50% available
- **Down payment requirements** — Advantage+ requires 10% (20% for startups)
- **Medical license validation** — Apex Medical program requires licensed MD/DO/DMD/DDS/OD/DPM/DVM/VMD
- **Fleet size for trucking** — Falcon requires 5+ trucks for trucking program
- **Industry experience years** — Advantage+ requires 3yr, Citizens Tier 2 requires 5yr
- **Annual revenue** — Apex Corp Only requires $3MM+
- **Equipment age** — Apex A+ limits to 5yr, Apex Standard limits to 15yr, Falcon trucking limits to 10yr
- **Private party sale restrictions** — Apex and several others exclude these
- **Sale-leaseback restrictions** — Citizens Bank specifically excludes these

### Modeled as Program Structure (not individual rules)
- **Stearns Bank's 3 variants** (Standard/No-PayNet/Corp-Only) — modeled as separate programs with eligibility gates that auto-select based on whether the applicant has PayNet score and/or personal guarantee
- **Apex's Medical program** — gated by `requires_medical_license` on the program level
- **Apex's A+ program** — gated by `eligible_industries` list on the program level
- **Citizens Bank tiers** — separate programs for General, Startup, Non-Homeowner, and Full Financials

## Simplifications Made

### 1. FICO Score Source
Different lenders use different credit bureaus: Citizens Bank uses TransUnion, Advantage+ uses Equifax v5. The application stores both the score and the source bureau, but the matching engine treats the score as-is regardless of source. A production system would pull multi-bureau reports and use the appropriate score per lender.

### 2. Rate Calculation
Rate information is stored in the tier data (rate_info JSON) for display purposes, but the matching engine does not calculate exact monthly payments or APR. It focuses on eligibility determination. Rate data is available in the UI for reference.

### 3. Citizens Bank Equipment Term Matrix
Citizens Bank has extremely detailed equipment term guidelines based on vehicle type, year model, and mileage ranges. This was simplified to general equipment category eligibility rather than implementing the full mileage/year/term matrix. The framework supports adding this as a specialized evaluator.

### 4. Comparable Credit Verification
The system accepts the applicant's self-reported comparable credit amount and percentage. Production would verify this against bureau data. The evaluator compares against the lender's required percentage of the loan amount.

### 5. Documentation Requirements
Several lenders require specific documentation (bank statements, tax returns, financial statements) at certain thresholds. This was tracked as metadata but not enforced as matching rules — in practice, these are conditions for closing, not underwriting eligibility.

### 6. No Hatchet Workflow Orchestration
The assignment marked Hatchet as "optional, you can ignore but good to have." Given the 48h constraint, I used FastAPI background tasks with asyncio.gather for parallel lender evaluation instead. The matching workflow is structured as a standalone async function with clear inputs/outputs, making it directly portable to Hatchet if needed.

### 7. No PDF Parsing Pipeline
The 5 lender policies were manually translated to structured seed data rather than building an automated PDF parser. The system's value is in policy evaluation and matching, not document extraction. Adding a PDF parsing pipeline (with LLM assistance) would be a natural extension.

### 8. SQLite for Local Development
Used SQLite with aiosqlite for zero-dependency local development. Docker Compose configuration is provided for PostgreSQL deployment. The SQLAlchemy ORM layer makes switching databases a configuration change.

## What I Would Add With More Time

### 1. Hatchet Workflow Orchestration
Implement the matching workflow as a Hatchet workflow with:
- Parallel steps for each lender evaluation
- Retry logic for transient failures
- Workflow status tracking and resumability
- Event-driven notifications on completion

### 2. PDF Parsing Pipeline
Build an automated pipeline using LLM (Claude API) to extract structured policy data from new lender PDF guidelines:
- PDF text extraction with layout awareness
- LLM-assisted normalization to the policy schema
- Human-in-the-loop review/approval step
- Version tracking for policy changes

### 3. Authentication & Authorization
- User authentication (JWT/OAuth)
- Role-based access (broker, underwriter, admin)
- Audit trail for policy changes

### 4. Enhanced Scoring Algorithm
- Machine learning model trained on historical approval data to predict actual approval likelihood
- Lender preference weighting based on relationship/commission data
- Confidence scores based on data completeness

### 5. Citizens Bank Equipment Matrix
Fully implement the detailed equipment term calculation based on vehicle class, mileage ranges, and year model. This would be a specialized evaluator that determines both eligibility and recommended term length.

### 6. Notification System
- Email/webhook notifications when matching completes
- Alerts when lender policies change
- Scheduled re-matching for draft applications when policies update

### 7. Reporting & Analytics
- Dashboard with match success rates per lender
- Application funnel analytics
- Lender policy comparison views

### 8. Testing Coverage
- More comprehensive integration tests covering all 5 lenders with edge cases
- API endpoint tests with database fixtures
- Frontend component tests with React Testing Library
- End-to-end tests with Playwright
