# VEGA Remote Support — Phase 0 Repository Audit

**Audit date:** 2026-12-02  
**Repository:** `Madmax1583/vega-it-ticketing`  
**Inspected ref:** `main`  
**Baseline commit:** `79928b413806dc5c83d6cb2a5265436b39b48dbb`  
**Working branch:** `feature/vega-remote-support-phase0`  
**Scope:** Read-only inspection of repository files and GitHub code search. No production code changed.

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
- The README describes RLS policies, but the actual Supabase policies and grants were not available in this repository inspection and remain unverified.

**Design consequence:** existing ticketing authentication can provide a user identity and a starting role mapping, but it must not be treated as sufficient authorization for unattended access or remote-control sessions. Remote support requires a separately enforced server-side authorization layer and MFA.

## 3. Data and persistence observations

- The app initializes a SQLite connection to `it_ops.db`.
- Supabase is initialized from Streamlit secrets under the `supabase` section using `url` and `key`.
- The README documents the key as an anon key; actual deployed key type and database policies must be confirmed.
- Existing code accesses tables through the Supabase client, including tickets, users, and NAS backup records.
- Multiple code paths fall back to SQLite or Streamlit session-state data when Supabase is unavailable.
- Remote-support device identity, credentials, access policies, and session state must never use the local fallback as an authority.
- Existing schema names differ in places (for example, `nasbackups` and `nas_backups`), so live schema inspection is required before adding foreign keys or migrations.

## 4. Application integration observations

- `script.py` combines UI, authentication, data access, and business logic.
- Ticket records use an integer `id` in the app's current data handling; the exact live PostgreSQL type and constraints must be confirmed.
- Existing user records appear to use usernames and role strings. Stable user IDs and referential integrity need confirmation.
- Ticketing includes a ticket workflow suitable for linking remote-support sessions, subject to schema validation.
- The safest integration seam is a separate remote-support API and a small ticketing UI adapter. Do not add media streaming, long-running WebSocket handling, or Windows agent logic to the Streamlit process.

## 5. Security review items

| Priority | Observation / risk | Required action |
|---|---|---|
| Critical for remote support | Existing app role visibility is not a remote-control authorization boundary | Add server-side permissions, MFA, scoped grants, and explicit unattended policies |
| High | SQLite fallback exists | Ensure remote support fails closed when authoritative control-plane/Supabase services are unavailable |
| High | Actual Supabase RLS and grants unverified | Inspect live policies, table grants, key type, and service-role usage before migrations |
| High | Existing password minimum is six characters | Do not reuse this as the remote-support security baseline; enforce stronger identity/MFA through the chosen identity provider |
| High | No device identity or enrollment protocol found in inspected paths | Design unique device certificates/keys, single-use enrollment, rotation, and revocation |
| Medium | Dynamic HTML rendering with `unsafe_allow_html=True` is used | Review every dynamic interpolation for escaping/context safety; not enough evidence here to declare an exploitable XSS |
| Medium | README and live code/schema may have drifted | Reconcile docs against deployed application and Supabase schema |
| Medium | No CI workflow was listed in README | Inspect repository tree and configure automated tests/build/signing on the feature branch |

## 6. Test baseline

The repository contains `tests/test_report_filtering.py`, covering department normalization and ticket scope filtering. The current inspection retrieved this test file, but did not execute it because the repository has not been cloned into a controlled local test environment in this Phase 0 pass.

Next test-baseline step: obtain the repository in the working environment, install pinned dependencies in an isolated virtual environment, run `pytest -q`, and record Python version and exact result. Do not run migrations or connect test runs to production data.

## 7. Items not yet verified

1. Live Supabase schema, table types, foreign keys, RLS policies, grants, and anon/service-role key usage.
2. Actual Streamlit hosting provider, runtime, deployment secrets, and current production branch/deploy workflow.
3. Cloudflare account entitlements, DNS zone, Access configuration, Tunnel availability, and R2 setup.
4. Existing domain/subdomain naming and certificate strategy.
5. VEGA network egress policy across office, manufacturing VLANs, and remote users.
6. Windows endpoint OS versions, privilege model, GPO/Intune deployment route, and endpoint protection exclusions.
7. Expected number of managed endpoints and concurrent remote sessions.
8. Data retention, session recording policy (if any), employee notice/consent, and India privacy/legal review.

## 8. Phase 0 conclusion

The repository is suitable for integration through a separate service, but it is not currently structured as a remote-support platform. The first engineering milestone should be a separately deployable control-plane scaffold and device-enrollment API, backed by dedicated Supabase tables and a minimal inventory view.

Do not start remote screen streaming or unattended access until the live database security model, deployment path, identity/MFA integration, and network/media relay requirements have been verified.
