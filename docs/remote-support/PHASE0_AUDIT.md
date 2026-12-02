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
| Hosting | User confirmed the existing production-facing Streamlit application is hosted on Streamlit Community Cloud |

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

The repository README's documented Supabase URL resolves to project ref `vuwxmvyzpxqhcuboqdfp`, displayed in the connected Supabase account as **“Madmax1583's Project”** (region `ap-southeast-1`, status `ACTIVE_HEALTHY`). The user has confirmed this is the authoritative Vega IT Ticketing database for this project.

A separate project named **“Vega Ticketing Version 2.0”** (ref `ndezuuutomgskjzvohky`, region `ap-northeast-1`) is currently `INACTIVE`. It remains out of scope and was not restored or modified.

The authoritative project schema inspection reports:
- `tickets`: integer primary key (`id`), `date` stored as TEXT, 12 business columns plus the key; RLS enabled. The earlier metadata count was 87 rows.
- `users`: bigint primary key (`id`), unique `username`, `displayname`, `role`, `passwordhash`, `active`, `mustchangepassword`, `createdat`, and `updatedat`; RLS enabled. The earlier metadata count was 0 rows.
- `nas_backups`: bigint primary key, date/server/status fields and storage/remarks metadata; RLS enabled. The earlier metadata count was 0 rows.
- Additional public tables include management-pack snapshots and GZ-related `products` / `reel_jobs` tables.
- Catalog inspection returned no declared foreign-key constraints among the public tables inspected. In particular, `tickets` and `users` have no declared relational link suitable for a direct remote-session foreign key today.
- Supabase migration history returned no recorded migrations for this project.

Counts are point-in-time metadata, not a data-quality or backup assessment. The `users` table being empty while the application code contains user authentication logic is a key item to reconcile with the live deployed app and actual authentication source before linking remote-support identities.

The README's published metrics (539 tickets, 167 NAS backup logs, 7 active users) do not match the live metadata counts observed during this audit (87 tickets, 0 NAS backup rows, 0 user rows). Treat README badges, counts, and its security section as stale until reconciled. The README claims full access for authenticated users, while live policy inspection found broader anonymous access as well.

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
- Ticket records use an integer `id`; the `users` table uses bigint IDs. No foreign-key relationship between these tables was found in the catalog, so a remote session should store a nullable ticket reference with a validated application-level lookup until a safe relational mapping is designed.
- The `users` table was empty at inspection, despite application authentication logic. Determine whether deployed users are stored in another identity store, SQLite fallback, or another Supabase project before implementing operator-to-user foreign keys.
- Ticketing includes a ticket workflow suitable for linking remote-support sessions, but the relationship must not assume a user foreign key that does not currently exist.
- The safest integration seam is a separate remote-support API and a small ticketing UI adapter. Do not add media streaming, persistent background workers, or Windows agent logic to the Streamlit process.
- The user confirmed that the existing application is hosted on **Streamlit Community Cloud**. Retain Community Cloud for the interactive ticketing/technician dashboard; it is not the host for the persistent FastAPI control plane, Windows agent listener, TURN server, or media relay.
- The Streamlit UI should call the separate control plane over authenticated HTTPS. Keep UI configuration in Community Cloud secrets, and never expose service-role credentials or long-lived signing secrets to browser code or endpoint agents.
- Confirm the deployed Streamlit app's linked GitHub repository/branch, app settings, runtime version, and configured secrets through a read-only deployment review. Do not change deployment settings during Phase 0.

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

The repository contains `tests/test_report_filtering.py` and its implementation module `report_filtering.py`. I executed the seven tests in an isolated temporary directory using the source contents retrieved from the `main` branch: **7 passed in 0.06 seconds**. This verifies that test module and helper module together, but it is not a full repository test run: the complete project was not cloned, all pinned dependencies were not installed from `requirements.txt`, and the Streamlit application was not started. No production database was used by this test run.

Full baseline still required: clone the exact baseline commit in a controlled local environment, install pinned dependencies in a virtual environment, run `pytest -q`, and perform a safe application startup smoke test with non-production configuration.

## 9. Cloudflare account inventory (read-only)

The connected Cloudflare profile exposes one account, **Amitbhatnagar617@gmail.com's Account**. A read-only inventory found:
- No DNS zones currently attached to this account.
- No Cloudflare Tunnels currently listed.
- Two existing R2 buckets: `gzcs-private-assets` and `vega-time-tracker-media`.
- No VEGA Remote Support-specific bucket was created.
- The account settings report `enforce_twofactor: false`; this is an account-level enforcement setting and does not prove whether an individual login has MFA configured. Enforce MFA for all administrators before production provisioning.

**Design consequence:** there is not yet a Cloudflare-managed VEGA DNS zone or Tunnel to route a control-plane hostname. Confirm whether the company domain's authoritative DNS should be moved/added to this Cloudflare account or whether an existing DNS provider should remain authoritative. R2 is already available in the account, but a dedicated bucket and lifecycle/access policy should be created only in a later approved provisioning step.

## 10. Items not yet verified

1. Actual deployed Supabase key type and runtime secrets for the Streamlit application; do not infer from README configuration.
2. Streamlit Community Cloud deployment details are partially verified from the user's App settings screenshot: repository `vega-it-ticketing`, branch `main`, main file `script.py`, and Python `3.12`. Configured secrets, deployment workflow, live runtime health, and exact deployed dependency state remain unverified.
3. Cloudflare plan/feature entitlements, Access configuration, domain/DNS ownership decision, Tunnel design, and dedicated R2 policy.
4. Existing domain/subdomain naming and certificate strategy.
6. VEGA and KnitPro local network egress policies, DNS/proxy/firewall rules, and NAT behavior. The two sites have no site-to-site VPN; verify that required outbound control-plane and WebRTC/TURN traffic can be permitted at each location.
6. Endpoint management: user confirms Windows computers are currently configured manually and all company Windows computers are domain-joined. The Active Directory environment has two completely separate Active Directory forests, identified as **vega.co.in** and **knitpro.co.in**, as explicitly confirmed by the user. User clarified that the Domain Controller OS is **Windows Server 2022**. User confirms the VEGA and KnitPro environments operate from **different physical locations**. User agrees with enabling **cross-location support** so authorized technicians can support devices in either forest/location, subject to explicit technician permissions and audited sessions. Group Policy is a candidate for centralized agent deployment/configuration in each forest, but GPO structure, OU targeting, software deployment practices, user confirms the two locations are **not connected by a site-to-site VPN**. Site-to-site connectivity is therefore not an existing dependency. Prefer an outbound-only architecture in which agents at both locations establish authenticated TLS/WebSocket connections to the central control plane and negotiate WebRTC media using ICE with TURN relay fallback where direct peer connectivity is blocked. Do not require inbound internet access to employee PCs. Review local firewall/proxy egress rules, DNS, and any carrier-grade NAT constraints before deployment.
7. Windows endpoint OS versions, privilege model, deployment route (manual initially; GPO availability to be confirmed), and endpoint protection exclusions.
8. User has provided an initial scale estimate of **300+ users**. The user confirms that all computers in scope are **Windows computers**. The exact managed Windows endpoint count is still to be confirmed; do not assume it equals the 300+ user estimate until device inventory is checked. The user estimates **1–2 concurrent remote-support sessions** as the expected operating load.
9. Data retention, session recording policy (if any), employee notice/consent, and India privacy/legal review.
10. Reconcile the empty Supabase `users` table with the running application's actual identity source before operator identity mapping.
11. Enforce Cloudflare administrator MFA and confirm all Cloudflare administrators have appropriate least-privilege access.

## 10. Streamlit Community Cloud hosting decision

The user confirmed that the existing Vega IT Ticketing application runs on **Streamlit Community Cloud** and supplied its app URL: https://vega-it-ticketing-8eziwdcu52j5yammld9tje.streamlit.app/. The selected pattern is to retain that deployment as the interactive ticketing and technician dashboard and integrate it with a separately hosted FastAPI control plane over authenticated HTTPS. A public fetch attempt could not inspect the app runtime in this audit environment, so its live status, login flow, and deployed settings remain unverified.

Community Cloud should not be treated as a persistent application server for the remote-support control plane, endpoint agent connections, TURN, or live media relay. Remote-support state must remain in authoritative external services, not local files or process memory. The exact deployed app settings, linked repository/branch, runtime, and secrets remain to be inspected read-only. No Community Cloud configuration or production deployment was changed.

### 10.1 Verified Streamlit Community Cloud deployment settings

The user supplied a screenshot of the Streamlit Community Cloud App settings and app header. The screenshot visibly confirms:

| Setting | Verified value | Evidence / limitation |
|---|---|---|
| App URL | `https://vega-it-ticketing-8eziwdcu52j5yammld9tje.streamlit.app/` | Matches the app URL supplied by the user and shown in the settings |
| GitHub repository | `vega-it-ticketing` | App header shows `vega-it-ticketing` |
| Deployment branch | `main` | App header shows `main` |
| Main file path | `script.py` | App header shows `script.py` |
| Python version | `3.12` | Visible in App settings > General |

**Deployment implication:** the existing Streamlit Community Cloud deployment is linked to the production-facing `main` branch and entry point `script.py`. Keep all remote-support feature work on `feature/vega-remote-support-phase0` (and later dedicated feature branches) until it has been reviewed and explicitly approved for release. Do not change the Community Cloud deployment branch or runtime as part of Phase 0.

The screenshot does not expose or verify the Secrets values, GitHub repository owner/account, requirements actually installed by the current deployment, app health, authentication flow, or deployment logs. Do not request or record secret values. Those items remain unverified and should be checked only through a read-only review where needed.

## 11. Phase 0 conclusion

The repository is suitable for integration through a separate service, but it is not currently structured as a remote-support platform. The first engineering milestone should be a separately deployable control-plane scaffold and device-enrollment API, backed by dedicated Supabase tables and a minimal inventory view.

The live Supabase review uncovered an existing access-control issue that should be treated as a separate priority. Remote-support development must use a dedicated least-privilege data path and must not inherit the current anonymous access model.

Do not start remote screen streaming or unattended access until the deployed app's real identity source, existing database security remediation plan, deployment path, identity/MFA integration, and network/media relay requirements have been verified. The authoritative database is confirmed as `vuwxmvyzpxqhcuboqdfp`; no schema or policy changes have been made. Cloudflare account inventory is complete but no zone or Tunnel is configured yet.


## 12. Network topology clarification — supersedes earlier VPN assumption

**Updated from the user's direct clarification on 2026-12-02.** Earlier statements in this audit that VEGA and KnitPro have no site-to-site VPN, or that site-to-site connectivity is not an existing dependency, are superseded by this section and must not be used for design decisions.

Confirmed network facts:
- VEGA uses Fortinet FortiGate 100F firewalls.
- KnitPro also uses Fortinet FortiGate 100F firewalls.
- Both environments have firewall-to-firewall site-to-site VPN connections.
- RF leased-line connectivity between some units is configured through the firewalls.
- Some units use separate/local internet connections rather than relying solely on a central site's internet connection.
- The environment includes multiple units; exact VPN peer topology, RF link topology, routing, subnet inventory, and per-unit internet paths have not yet been documented.

**Architecture implications:**
1. Treat the environment as a hybrid multi-site network with FortiGate-managed VPN and RF paths, plus independently connected units.
2. Do not assume every unit has the same route to the internet, central offices, domain controllers, or other units.
3. Windows agents should establish authenticated outbound TLS connections to the remote-support control plane using the unit's available internet path. Where a unit's policy requires or prefers corporate routing, validate that path separately.
4. WebRTC media should use ICE connectivity checks and a TURN relay fallback. Test direct paths across VPN, RF, local internet, NAT, and firewall policy combinations; do not assume VPN reachability guarantees peer-to-peer media reachability.
5. Keep access authorization in the remote-support service. Network reachability through a VPN or RF link must never itself authorize a technician to control an endpoint.
6. Do not open inbound RDP/VNC or remote-support listener ports from the public internet. Any inter-site firewall rules should be narrowly scoped to documented source/destination networks and required protocols.
7. Before rollout, document each unit's subnet, FortiGate/interface or RF termination, VPN peer/route, local internet breakout, DNS/DC reachability, NAT behavior, and outbound filtering.

**Still to confirm:** whether all units can reach the relevant domain controllers and DNS services across the existing routes; whether local internet units permit outbound WebSocket/TLS and WebRTC UDP; whether outbound UDP is restricted; and the actual FortiGate policy/NAT behavior. No firewall configuration has been inspected or changed as part of this clarification.


## 13. Active Directory topology clarification

**Updated from the user's clarification on 2026-12-02.** There are two separate AD environments overall: one VEGA Active Directory environment for `vega.co.in` and one KnitPro Active Directory environment for `knitpro.co.in`. The user clarified that there are no cloned Active Directory environments at the units; there is one AD environment at each side.

Do not describe the remote units as having cloned or independent AD environments. The number of domain controllers within each AD environment, their physical placement, replication topology, DNS configuration, and reachability from units using separate internet connections remain unverified. The statement "one Active Directory at each side" describes the two AD environments and should not be interpreted as confirmation that each environment has exactly one domain controller.

**Design consequence:** device enrollment and identity mapping should recognize the two distinct AD environments. For each unit, verify whether its endpoints can reach the appropriate AD DNS/domain services over the available FortiGate VPN/RF route, or whether they use another approved authentication path. Do not assume local internet access by itself provides AD connectivity.


## 14. Clarification: VPN internet paths versus RF leased-line connectivity

**Updated from the user's clarification on 2026-12-02.** Distinguish the two transport arrangements:
- Firewall-to-firewall site-to-site VPN connectivity uses different internet connections at the respective sites.
- RF leased-line connectivity is a separate shared RF network path (the user clarified that the RF connection is "one"), and is configured through the FortiGate firewalls.

Do not conflate the separate internet underlays used by VPN peers with the RF leased-line path. The exact RF topology, bandwidth, redundancy, addressing, routing, and which units use the RF path remain to be inventoried. Also do not assume every unit has an independent internet connection.

**Design consequence:** map each unit's actual path(s) separately: its local internet breakout (if any), the VPN overlay and peer underlay where applicable, and the RF path where applicable. Validate DNS/domain-controller reachability, control-plane HTTPS/WebSocket egress, NAT, and WebRTC UDP/TURN behavior on each path before rollout. No firewall or routing configuration has been changed.
