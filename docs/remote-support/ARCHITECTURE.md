# VEGA Remote Support — Target Architecture

**Status:** Phase 0 design baseline  
**Decision:** Custom VEGA implementation; Cloudflare-managed edge; all company-managed Windows endpoints  
**Repository:** `Madmax1583/vega-it-ticketing`

## 1. Goals and boundaries

Build a proprietary remote-support product integrated with Vega IT Ticketing. The product will own device enrollment and identity, technician authorization, session lifecycle, approval UX, audit trail, and Windows endpoint agent. It will use established protocols and libraries for cryptography and media transport rather than implementing cryptographic primitives.

Initial endpoint population:
- Office computers
- Manufacturing plant computers
- Remote/off-site company-managed computers

The first delivery is device enrollment and inventory, not interactive remote control.

## 2. Logical architecture

1. **Vega IT Ticketing (existing Streamlit application on Streamlit Community Cloud):** entry point for ticket-linked support workflows, technician launch actions, and device inventory views. Retain this as the technician/admin UI. Do not embed media streaming, agent protocol handling, or persistent background services in the existing monolithic script.
2. **Remote Support Control Plane (separate service):** FastAPI service for enrollment, device registry, policy evaluation, short-lived session authorization, WebSocket signaling, revocation, and audit event ingestion.
3. **Cloudflare edge:** DNS, TLS, WAF/rate limiting, Access protection for administrative surfaces where appropriate, and routing to the control-plane origin. Workers may host small edge functions where useful; they are not assumed to be a drop-in host for the existing FastAPI application.
4. **Artifact storage:** Cloudflare R2 for signed agent packages and update artifacts. Publish only versioned, signed packages; use short-lived download authorization.
5. **Media connectivity:** WebRTC for browser-compatible media transport, DTLS-SRTP for media encryption, and a separately deployed TURN/media relay for relay fallback. Cloudflare's ordinary HTTP reverse proxy is not treated as a generic TURN or remote-desktop media relay.
6. **Windows agent:** Windows service for device identity, outbound connectivity, health, policy, and updates; separate interactive-session process for capture and input. The service must not attempt to control the user desktop from Session 0.
7. **Data:** Supabase PostgreSQL for remote-support metadata and audit records. Remote-support authorization must be enforced by the control plane, not by trusting UI state or a client-supplied role.

## 3. Hosting and deployment pattern

### Existing Streamlit UI
- The existing ticketing application is confirmed by the user to run on **Streamlit Community Cloud**.
- Keep Streamlit Community Cloud for the existing ticketing UI and the future remote-support dashboard pages.
- Streamlit communicates with the control plane using authenticated HTTPS API requests. Use Streamlit Community Cloud secrets for UI-side configuration; never put service-role credentials, device private keys, or long-lived control-plane signing secrets in browser-visible code or endpoint agents.
- Treat the Streamlit runtime as an interactive application host, not as the control-plane host: do not depend on it for persistent workers, Windows agent listeners, TURN, media relay, or durable local storage. Do not use the Streamlit process as the authority for session authorization.
- Confirm the deployed app's GitHub branch, Community Cloud app settings, Python/runtime version, and configured secrets through a read-only deployment review before making any deployment change.
- Because Community Cloud deployment/runtime behavior is managed by the platform, keep device state, session state, audit events, and artifacts in their authoritative external services rather than local files or process memory.

### Separate services and edge
- Cloudflare-managed DNS and TLS for the remote-support API hostname, subject to the domain/DNS ownership decision.
- Cloudflare WAF/rate controls and Access for human administrative endpoints where compatible with service-to-service authentication.
- Control plane deployed as a separately managed container/service on cloud compute, reachable through a Cloudflare Tunnel or tightly restricted origin ingress. This keeps the FastAPI service portable and avoids assuming that Workers are a general-purpose container host.
- WebSocket signaling routed through the control-plane origin with explicit connection limits, authentication, and idle timeouts.
- Dedicated TURN/media relay on cloud compute with required UDP/TCP/TLS listener ports documented and allow-listed. It has its own capacity, monitoring, patching, and abuse controls.
- R2 stores signed installer/update artifacts, not live session media.
- Separate development, test, and production environments; separate secrets and database credentials.

Cloudflare account plan, feature entitlements, hostname ownership, origin placement, data residency, and expected concurrent sessions must be validated before production provisioning.

## 4. Connectivity model

- Windows agents initiate outbound connections; no inbound listener is exposed on employee PCs.
- Control channel uses TLS and authenticated WebSocket connections.
- Media prefers direct ICE connectivity when policy/network conditions permit and falls back to TURN relay.
- Network design must be tested across VEGA office, plant VLANs, FortiGate egress rules, and remote-user networks.
- No assumption that a Cloudflare HTTP proxy will carry arbitrary UDP media traffic.

## 5. Identity, authorization, and trust

- Each endpoint receives a unique device identity after one-time enrollment.
- Enrollment codes are short-lived, single-use, scoped, and stored hashed where feasible.
- Device credentials are unique, revocable, and rotated; private keys are protected with Windows DPAPI or a machine certificate store.
- Human operators authenticate with MFA. Existing ticketing roles are an input to mapping, not proof of authorization.
- Control plane verifies technician permission, device policy, ticket association, session mode, approval state, and token expiry on the server.
- Unattended access is disabled by default and must be explicitly enabled per device or managed group.
- Attended sessions show a persistent visible indicator and a local stop mechanism.
- Session grants are short-lived and scoped to one device/session; revocation terminates signaling and media.
- Never put Supabase service-role credentials in endpoint agents or browser code.
- Audit events record actor, device, ticket, approval, mode, start/end, actions, and termination reason. Protect audit writes against ordinary application-user modification; do not claim immutability without a separately enforced control.

## 6. Initial data model (design only)

- `remote_devices`: device UUID, display name, hostname, OS/build, site, department, owner/assigned user, agent version, status, last_seen_at, enrollment state, created_at.
- `remote_device_credentials`: credential identifier, device_id, public key/certificate metadata, issued_at, expires_at, revoked_at, rotation metadata. Never store plaintext private keys or reusable enrollment secrets.
- `remote_access_policies`: scope, allowed groups/roles, unattended_enabled, approval requirements, time windows, expiry, policy version.
- `remote_sessions`: session UUID, ticket_id, device_id, technician identity, mode, state, created/approved/started/ended timestamps, termination reason.
- `remote_session_approvals`: session_id, approver/device-user, decision, timestamp, approval channel.
- `remote_session_events`: append-oriented events for session lifecycle and security-relevant actions.
- `remote_admin_permissions`: explicit remote-support capabilities and scope, separate from general ticketing page visibility.
- `remote_agent_versions`: release version, artifact URI, hash, signature metadata, release channel, minimum supported version.

All foreign-key relationships to existing ticket/user tables must be confirmed against the actual Supabase schema before migrations. Use UUIDs for remote-support entities. Apply least-privilege grants and RLS where user-facing direct access is required; privileged operations remain server-side.

## 7. Windows agent design

- Windows service: device identity, outbound control channel, health/heartbeat, policy retrieval, update orchestration, and session broker.
- Interactive process: user-session desktop capture, video encode, input handling, visible consent/status UX.
- Use Windows-supported desktop capture and input APIs. Respect secure desktop, UAC, sign-in screen, and OS security boundaries.
- Signed MSI, signed binaries, secure update verification, rollback strategy, uninstall/revocation workflow, and enterprise deployment support (GPO/Intune/manual).
- No hidden installation, stealth mode, default shared password, arbitrary command shell, or silent file extraction.

## 8. Delivery sequence

### Phase 0 — Repository and environment audit
Confirm current repository structure, app auth/data model, deployment configuration, Supabase schema/RLS, test baseline, and integration seams. Produce this design and a risk register. No production behavior changes.

### Phase 1 — Enrollment foundation
Separate API scaffold, database migrations, one-time enrollment, per-device identity, heartbeat/status, inventory UI, revoke/disable, and audit. Acceptance: an authorized test PC can enroll, appear in inventory, heartbeat, and be revoked.

### Phase 2 — Attended remote desktop
Interactive-session helper, capture/encode, WebRTC viewer, signaling, TURN fallback, employee approval, visible session indicator, and stop control.

### Phase 3 — Ticket-linked session operations
Ticket association, technician authorization, session history, multi-monitor, reconnect and diagnostics.

### Phase 4 — Unattended access
MFA step-up, explicit device policy, scoped authorization, approval/exception workflow, emergency revocation, and comprehensive audit.

### Phase 5 — Enterprise hardening
Signed auto-updates, file transfer with explicit consent and logs, clipboard policy, capacity monitoring, analytics, and deployment automation.

## 9. Phase 0 exit criteria

- [ ] Repository baseline and active branch recorded.
- [ ] Authentication and role mapping documented with limitations.
- [ ] Supabase schema, grants, and RLS policies inspected from the actual project.
- [ ] Existing tests run and baseline recorded.
- [ ] Deployment/secrets model and environment ownership confirmed.
- [ ] Control-plane hosting and TURN sizing/ports validated.
- [ ] Threat model and data-retention decisions approved.
- [ ] Phase 1 schema and API contracts reviewed before implementation.
