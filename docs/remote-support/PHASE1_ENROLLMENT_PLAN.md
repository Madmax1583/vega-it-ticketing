# VEGA Remote Support — Phase 1 Device Enrollment Foundation

**Status:** Planning baseline created; implementation not yet deployed  
**Branch:** `feature/vega-remote-support-phase1-enrollment`  
**Date:** 2026-12-02  
**Parent:** `feature/vega-remote-support-phase0`

## 1. Objective

Build the minimum secure foundation for registering and managing Windows endpoints before implementing attended remote desktop or unattended access.

Phase 1 covers:
- Separate FastAPI control-plane service scaffold.
- Device enrollment using short-lived, single-use enrollment codes.
- Stable device identity and credential lifecycle.
- Device heartbeat and basic inventory.
- Device disable/revoke operations.
- Append-only audit events for enrollment and device administration.
- A minimal technician/admin inventory interface contract for later integration with the existing Streamlit ticketing dashboard.

Phase 1 does **not** implement screen capture, keyboard/mouse control, file transfer, clipboard access, session recording, unattended access, or arbitrary remote command execution.

## 2. Architecture boundaries

- Keep the existing Streamlit Community Cloud application as the ticketing and technician dashboard.
- Run the remote-support API as a separate FastAPI service; do not run persistent agents or WebSocket control-plane workers inside Streamlit.
- Windows agents initiate outbound authenticated connections. Do not expose inbound RDP/VNC or endpoint listener ports.
- Use an authoritative remote-support data store. The existing SQLite fallback must never authorize enrollment, device identity, or remote-support actions.
- Keep device credentials and server signing secrets out of browser code, Streamlit session state, source control, and logs.
- Device identity is separate from employee/operator identity. Do not assume the current ticketing `users` table is the authoritative identity source until reconciled.

## 3. Enrollment protocol — proposed

1. An authorized administrator creates an enrollment request for a known organization/unit and device scope.
2. The control plane issues a cryptographically random, single-use enrollment code with a short expiry (target: 10 minutes; configurable).
3. The code is displayed once and is never stored in plaintext. Store only a keyed hash or one-way verifier suitable for secure lookup.
4. The Windows agent submits the code over TLS and supplies its generated public key plus minimal device facts.
5. The server validates expiry, unused state, allowed organization/unit, and enrollment policy atomically.
6. On success, the server binds the device record to the public key and returns a device credential/token with narrowly scoped permissions.
7. The agent stores its private key using Windows DPAPI or the Windows certificate store, with machine scope where appropriate.
8. The agent starts an outbound authenticated heartbeat. Re-enrollment, key rotation, and revocation are explicit audited operations.

The enrollment code must be single-use, rate-limited, non-guessable, short-lived, and invalidated after successful use or administrative cancellation. Do not log codes, private keys, bearer tokens, or authorization headers.

## 4. Initial data model — logical only

Physical schema creation is blocked pending the database security gate in Section 7.

- `remote_organizations`: organization identity and status (VEGA / KnitPro).
- `remote_units`: unit/site mapping and organization association.
- `remote_devices`: device ID, organization/unit, hostname, OS/build, agent version, public-key fingerprint, status, first/last seen, created/updated timestamps.
- `remote_enrollment_codes`: verifier/hash, organization/unit scope, expiry, consumed/cancelled timestamps, creator identity, attempt counters.
- `remote_device_credentials`: credential/key metadata, issued/rotated/revoked timestamps and status; never store device private keys.
- `remote_device_events`: append-only enrollment, heartbeat anomaly, credential rotation, disable/revoke, and administrative audit events.
- `remote_admin_permissions`: scoped administrative permissions, subject identity, organization/unit scope, validity and revocation.

Use UUIDs for remote-support device and event identifiers. Do not add foreign keys to existing ticketing `users` or `tickets` until the live operator identity source and relationship are verified. Keep any ticket association for a future phase nullable and application-validated.

## 5. API contract — proposed initial endpoints

- `POST /v1/enrollment-codes` — create a scoped, expiring enrollment code (admin authorization required).
- `POST /v1/agents/enroll` — redeem a code and register a device public key.
- `POST /v1/agents/heartbeat` — authenticated device heartbeat and approved inventory update.
- `GET /v1/admin/devices` — list devices within the caller's authorized organization/unit scope.
- `GET /v1/admin/devices/{device_id}` — read one authorized device record.
- `POST /v1/admin/devices/{device_id}/revoke` — revoke device credentials and disable future connections.
- `POST /v1/admin/devices/{device_id}/rotate` — initiate controlled credential rotation.

All endpoints require TLS. Admin endpoints require server-validated operator identity, MFA-backed authentication, and explicit organization/unit authorization. Agent endpoints require device-bound credentials and replay-resistant request handling. Fail closed if the authoritative identity or data service is unavailable.

## 6. Security and privacy requirements

- TLS 1.2+ (prefer TLS 1.3 where supported).
- Use standard cryptographic libraries and OS key storage; do not invent cryptographic primitives.
- Device private keys remain on the endpoint and are protected by DPAPI or the Windows certificate store.
- Store public keys/fingerprints and credential metadata only.
- Enrollment code entropy must be generated by a cryptographically secure RNG; enforce short expiry, one-time use, attempt limits, and atomic redemption.
- Apply least privilege to API service database access.
- Keep admin and agent authentication separate.
- Validate organization/unit scope on every admin request; never trust client-supplied scope by itself.
- Audit successful and failed enrollment, credential issuance/rotation/revocation, device disablement, and privileged reads/actions.
- Do not record secrets, raw enrollment codes, private keys, or bearer tokens in audit events.
- Define retention and employee notice before collecting more than essential device inventory.
- The first pilot must be attended/visible only; remote control is out of scope for this phase.

## 7. Blocking gates before connecting a live database or deploying

1. **Supabase security:** resolve the Phase 0 finding of permissive anonymous policies and broad grants on the current ticketing project through a separately reviewed and authorized remediation plan. Do not create remote-support tables in the existing project while its access model remains unapproved.
2. **Identity source:** reconcile the empty `users` table with the actual deployed ticketing authentication source; choose an MFA-capable operator identity mechanism.
3. **Full test baseline:** clone the exact baseline commit, install pinned dependencies in an isolated environment, run the full test suite, and perform a non-production startup smoke test.
4. **Hosting and DNS:** decide the control-plane hosting target and DNS ownership/hostname strategy. Current Cloudflare inventory showed no DNS zones or Tunnels in the connected account.
5. **Network validation:** document unit routes and validate outbound HTTPS/WebSocket, NAT, DNS/DC access, and later WebRTC/TURN paths. The exact per-unit path question may remain pending during local scaffold work, but must be resolved before pilot rollout.
6. **Operational controls:** confirm endpoint count, pilot device, Windows privilege model, agent distribution route, code-signing approach, employee notice, and retention policy.

No production Supabase schema/policy, Cloudflare resource, Streamlit deployment, firewall, or endpoint configuration change is authorized by this plan.

## 8. Implementation sequence

### 1A — Local scaffold (safe to begin)
- Add a separate `services/remote-support-api` FastAPI project structure.
- Add configuration validation that fails startup when required secrets/configuration are missing.
- Add health/readiness endpoints that disclose no sensitive configuration.
- Add structured logging with secret redaction.
- Add unit tests for configuration, enrollment-code lifecycle logic, authorization scope checks, and audit event generation.
- Use in-memory/fake repositories for tests only; no production database connectivity.

### 1B — Protocol and repository tests
- Implement enrollment-code generation, hashing/verifier, expiry, attempt limiting, and atomic single-use redemption behind repository interfaces.
- Implement device public-key registration and heartbeat validation.
- Implement revoke/rotation state transitions.
- Add tests for replay, expiry, concurrent redemption, wrong scope, revoked device, malformed payload, and unavailable authoritative store.

### 1C — Controlled integration design
- Select the dedicated data-store boundary and least-privilege service role after security review.
- Prepare versioned migrations, rollback plan, backup/restore test, and staging environment.
- Integrate operator identity and MFA only after identity source is confirmed.
- Conduct security review before any live deployment or pilot enrollment.

## 9. Acceptance criteria

- Existing ticketing app remains unchanged and continues to deploy from `main`.
- The API is isolated from Streamlit and does not rely on local SQLite/session state.
- Enrollment codes are single-use, short-lived, scoped, rate-limited, and never logged in plaintext.
- Device private keys never leave the endpoint.
- Device heartbeat is authenticated and replay-resistant.
- Revocation prevents subsequent authenticated device requests.
- Admin access is organization/unit scoped and audited.
- Tests cover abuse and failure cases; service fails closed if its authoritative store or identity provider is unavailable.
- No remote-control, screen capture, file transfer, or unattended capability is included in Phase 1.

## 10. Current decision log

- Existing ticketing application remains on Streamlit Community Cloud as dashboard.
- Remote-support control plane is a separate FastAPI service.
- All in-scope endpoints are Windows.
- Expected operating load is 1–2 concurrent support sessions; exact endpoint count remains unknown.
- VEGA and KnitPro have separate AD environments (`vega.co.in` and `knitpro.co.in`).
- Both sides use FortiGate 100F firewalls with site-to-site VPN over different internet underlays; there is no RF connectivity.
- Exact unit-level routes remain to be mapped before pilot rollout.
- Existing authoritative ticketing Supabase project is `vuwxmvyzpxqhcuboqdfp`; no schema or policy changes have been made.
- Phase 1 local scaffold and test work may proceed on this feature branch; live database integration and deployment remain gated.
