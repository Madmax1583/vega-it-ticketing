# VEGA Remote Support — Phase 0 Repository Audit

**Audit date:** 2026-12-02  
**Repository:** `Madmax1583/vega-it-ticketing`  
**Inspected ref:** `main`  
**Baseline commit:** `79928b413806dc5c83d6cb2a5265436b39b48dbb`  
**Working branch:** `feature/vega-remote-support-phase0`  
**Scope:** Read-only repository and live Supabase metadata/policy inspection. No production code, database schema, policy, or data was changed.

## 1. Repository baseline

| Area | Finding |
|---|---|
| Main application | `script.py`, approximately 5,043 lines |
| Framework | Streamlit 1.38.0 |
| Data access | Supabase Python client 2.5.0 |
| Local fallback | SQLite database `it_ops.db` |
| Data processing | pandas 2.2.2 |
| Tests | pytest; one visible test module for report filtering |
| Dependencies | requirements.txt pins core dependencies |
| Existing remote-support code | No matching remote desktop/agent/WebSocket implementation found in initial default-branch searches; not proof that no hidden or unindexed implementation exists |

README describes ticketing, NAS monitoring, reports, role-based authentication, and multi-location support. The README schema and production counts may be stale; validate against the live Supabase project before relying on them.

## 2. Authentication and authorization observations

- Local authentication logic is implemented in `script.py`.
- Password hashes use bcrypt; legacy SHA-256 hashes are upgraded on successful verification.
- User records are read from Supabase when available, with fallback to SQLite.
- Role-based page lists are implemented in the Streamlit application.
- Initial password setup enforces a six-character minimum.
- Login state is held in Streamlit session state.
- No evidence in the inspected authentication path of MFA, short-lived remote-support grants, device-bound identity, or remote-session-specific authorization.

**Design consequence:** existing ticketing authentication can provide a user identity and a starting role mapping, but it must not be treated as sufficient authorization for unattended access or remote-control sessions. Remote support requires a separately enforced server-side authorization layer and MFA.

## 3. Supabase project identification

The repository README's documented Supabase URL resolves to project ref `vuwxmvyzpxqhcuboqdfp`, displayed in the connected Supabase account as **“Madmax1583's Project”** (region `ap-southeast-1`, status `ACTIVE_HEALTHY`). Its public schema contains the ticketing tables described by the README, including `tickets`, `users`, and `nas_backups`.

A separate project named **“Vega Ticketing Version 2.0”** (ref `ndezuuutomgskjzvohky`, region `ap-northeast-1`) is currently `INACTIVE`. It was not restored or modified. Confirm which project is the intended current production database before any migration or write.

The active README-configured project currently reports:
- `tickets`: integer primary key; date is TEXT; RLS enabled; 87 rows at inspection.
- `users`: bigint identity primary key; username unique; role and passwordhash columns; RLS enabled; 0 rows at inspection.
- `nas_backups`: bigint identity primary key; RLS enabled; 0 rows at inspection.
- Additional public tables include management-pack snapshots and GZ-related `products` / `reel_jobs` tables.
- Supabase migration history returned no recorded migrations for this project.

Counts are point-in-time metadata, not a data-quality or backup assessment.

## 4. Live Supabase security findings

Read-only inspection of `pg_policies` and `information_schema.role_table_grants` on the active README-configured project found a **high-priority security concern**:

- RLS is enabled on `tickets`, `nas_backups`, and `users`, but policies grant the `anon` role unrestricted SELECT/INSERT/UPDATE/DELETE access on these tables (policy predicates are `true`).
- Table grants also include broad privileges for `anon` and `authenticated`, including SELECT/INSERT/UPDATE/DELETE and TRUNCATE on the listed public tables.
- The `users` table contains a `passwordhash` column, and the anonymous SELECT policy is unrestricted. This creates a potential exposure of password-hash records to anyone holding the public anon key, subject to API/schema exposure and actual deployed key configuration.
- `authenticated` policies are also broad (several `USING (true)` / `WITH CHECK (true)`).
- RLS does not govern TRUNCATE privileges in the same way as row-level operations; the broad table grants are therefore an additional concern.

This is evidence of an unsafe database authorization configuration, not evidence that exploitation has occurred. No user rows or password hashes were queried. No policies, grants, or data were changed.

**Immediate recommendation:** conduct a separate, carefully staged security remediation review for the existing ticketing project. Confirm all legitimate application access paths, key type, and dependencies before changing grants or policies. Do not make ad hoc production policy changes as part of the remote-support feature branch.

## 5. Data and persistence observations

- The app initializes a SQLite connection to `it_ops.db`.
- Supabase is initialized from Streamlit secrets under the `supabase` section using `url` and `key`.
- The README documents the key as an anon key; actual deployed key type and database policies must be confirmed.
- Existing code accesses tables through the Supabase client, including tickets, users, and NAS backup records.
- Multiple code paths fall back to SQLite or Streamlit session-state data when Supabase is unavailable.
- Remote-support device identity, credentials, access policies, and session state must never use the local fallback as an authority.
- Existing schema names differ in places (for example, `nasbackups` and `nas_backups`), so live schema inspection is required before adding foreign keys or migrations.

## 6. Application integration observations

- `script.py` combines UI, authentication, data access, and business logic.
- Ticket records use an integer `id` in the inspected Supabase schema; the exact live constraints should be revalidated before defining a foreign key.
- Existing user records use bigint IDs, usernames, and role strings. The table was empty at inspection, so its role as the live identity source needs confirmation.
- Ticketing includes a ticket workflow suitable for linking remote-support sessions, subject to schema validation.
- The safest integration seam is a separate remote-support API and a small ticketing UI adapter. Do not add media streaming, long-running WebSocket handling, or Windows agent logic to the Streamlit process.

## 7. Security review items

| Priority | Observation / risk | Required action |
|---|---|---|
| Critical | Anonymous unrestricted CRUD policies and broad table grants on ticketing tables | Independently review and remediate with change plan, tested app access, rollback, and explicit authorization |
| Critical | Anonymous SELECT on `users` with a `passwordhash` column | Prevent public access to credential material; assess key exposure and rotate/re-hash only if evidence warrants |
| High | Existing app role visibility is not a remote-control authorization boundary | Add server-side permissions, MFA, scoped grants, and explicit unattended policies |
| High | SQLite fallback exists | Ensure remote support fails closed when authoritative control-plane/Supabase services are unavailable |
| High | Separate “Vega Ticketing Version 2.0” project is inactive | Confirm intended database; do not restore or migrate without approval |
| High | Existing password minimum is six characters | Do not reuse this as the remote-support security baseline; enforce stronger identity/MFA through the chosen identity provider |
| High | No device identity or enrollment protocol found in inspected paths | Design unique device certificates/keys, single-use enrollment, rotation, and revocation |
| Medium | Dynamic HTML rendering with `unsafe_allow_html=True` is used | Review every dynamic interpolation for escaping/context safety; not enough evidence here to declare an exploitable XSS |
| Medium | README and live code/schema may have drifted | Reconcile docs against deployed application and Supabase schema |
| Medium | No CI workflow was listed in README | Inspect repository tree and configure automated tests/build/signing on the feature branch |

## 8. Test baseline

The repository contains `tests/test_report_filtering.py`, covering department normalization and ticket scope filtering. The current inspection retrieved this test file, but did not execute it because the repository has not been cloned into a controlled local test environment in this Phase 0 pass.

Next test-baseline step: obtain the repository in the working environment, install pinned dependencies in an isolated virtual environment, run `pytest -q`, and record Python version and exact result. Do not run migrations or connect test runs to production data.

## 9. Items not yet verified

1. Actual deployed key type and runtime secrets for the Streamlit application.
2. Intended production Supabase project: active README-configured project or inactive “Vega Ticketing Version 2.0”.
3. Actual Streamlit hosting provider, runtime, deployment secrets, and current production branch/deploy workflow.
4. Cloudflare account entitlements, DNS zone, Access configuration, Tunnel availability, and R2 setup.
5. Existing domain/subdomain naming and certificate strategy.
6. VEGA network egress policy across office, manufacturing VLANs, and remote users.
7. Windows endpoint OS versions, privilege model, GPO/Intune deployment route, and endpoint protection exclusions.
8. Expected number of managed endpoints and concurrent remote sessions.
9. Data retention, session recording policy (if any), employee notice/consent, and India privacy/legal review.

## 10. Phase 0 conclusion

The repository is suitable for integration through a separate service, but it is not currently structured as a remote-support platform. The first engineering milestone should be a separately deployable control-plane scaffold and device-enrollment API, backed by dedicated Supabase tables and a minimal inventory view.

The live Supabase review uncovered an existing access-control issue that should be treated as a separate priority. Remote-support development must use a dedicated least-privilege data path and must not inherit the current anonymous access model.

Do not start remote screen streaming or unattended access until the intended database, security model, deployment path, identity/MFA integration, and network/media relay requirements have been verified.
