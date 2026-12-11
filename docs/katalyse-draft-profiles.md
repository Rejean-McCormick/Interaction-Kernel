# Konnaxion ↔ Katalyse — draft.1 contracts (2026-12-11)

Three owner-authored reference candidate profiles are implemented in
`contracts/profiles/konnaxion-katalyse/`, each at `1.0.0-draft.1`.
They are catalogued, **not** in the active index. Existing adopted versions
and locks remain unchanged. Explicit local testing uses
`interaction_kernel.katalyse_profiles.KatalyseDraftValidator`; deployment
must not turn this testing registry into the default registry.

| Profile | Direction | Registered effect of final succeeded receipt |
|---|---|---|
| katalyse.context.intake | Konnaxion → Katalyse | cycle_intake_registered |
| katalyse.return.submit | Katalyse → Konnaxion | proposal_registered |
| katalyse.feedback.submit | Konnaxion → Katalyse | feedback_registered |

All use the existing IK/1.1 command envelope, durable delivery, required
idempotency, subject ordering, and acceptance and final receipts. There is no
central orchestrator. Konnaxion remains the project/team and destination
authority; Orgo remains the authority for its operational tasks. Katalyse
owns local work cycles and evidence. No changes to Kristal or DaaT profiles.

## Scope and references

The subject is `{"type":"konnaxion.project","id":"<project_id>"}`.
Payload scope includes universe key, World key, exact World release ID and
project ID. The Konnaxion endpoint descriptor must bind world and release.
The authenticated receiving owner must independently resolve the universe,
tenant, identity, membership, release, project, intention and permissions.
The authority kind is a purpose-specific claim, not a bearer token or proof.
Its claims must refer to the owner-resolvable mandate; the owner must check
scope, purpose, expiry, revocation and the exact request. Do not send secrets.

References are opaque owner identifiers, not arbitrary download URLs.
The receiver resolves them through owner-approved access, never by blindly
following a locator. Payloads are closed and minimized: no raw project,
documents, credentials, unrestricted corpus or scientific validation claims.
`context_digest` and `projection_digest` preserve the native owner
fingerprints (Konnaxion context preview/Katalyse return projection as defined
by their respective contracts); the consumer verifies exact canonical bytes
under the pinned owner algorithm. Intention and decision digests bind exact
owner-issued records. IK request fingerprints separately use its existing
RFC 8785 JCS profile. Do not conflate those digest domains.

Intake takes a context and intention reference, with both digests. The real
context preview is insufficient to authenticate the work mandate. Return
uses the reviewed candidate reference, projection digest, review reference,
workspace/cycle reference, and **one** destination: konstruct, stockage or
kompendio. Multiple destinations are separate durable commands and can have
different decisions. Konstruct is review, not automatic execution; Stockage
capture and Kompendio enrichment remain separately authorized. Feedback
pins the original proposal interaction, IK fingerprint, projection digest,
destination and decision with an owner receipt reference. Even an accepted
proposal is not authorization for a successor: a new intake mandate is
required. Do not synthesize a receipt from an HTTP 200 or a demo-review token.

## Receipt and replay binding

Use the existing IK receipt schema. For these three commands, receipt
source/target are the exact inverted endpoints, interaction/correlation IDs
match, and data has exactly: scope, request_fingerprint, phase
(acceptance/final), effect, owner_record_ref. Accepted is acceptance phase
only, effect none and owner_record_ref null; failed/blocked/rejected cannot
claim an effect. Succeeded is final phase only, with the exact effect from the
table and owner record reference. Registration is not owner acceptance of
proposal contents, capture, publication, or operational action. A verified
owner decision appears in a separately authenticated feedback command.

The Python reference checks these relationships; it is not verification of
the receipt issuer's identity, owner data existence, or actual authorization.
Owner-native adapters must authenticate both peers, recheck authority before
every retry (including a replay), reserve idempotency atomically with the
owner effect, use durable inbox/outbox and reconcile ambiguous delivery with
verified acceptance/final receipts. Scope the owner store by tenant/instance
and use unique keys; divergent replay must reject. Neither IK nor C0 owns
the actual transaction.

## Qualification

Python schema/validator, binding, replay and simulated revocation checks are
included; live producer/consumer implementations and independent qualification
remain pending. The FakePlant Atlas-47 operator-mediated roundtrip and
kOADiag native readback passed on 2026-12-11. They are development evidence,
not proof of live IK adoption. Before changing the default active index,
both owners must pin exact profile bytes and implement authorization,
reference resolution, durable effect and receipt verification. Test
cross-tenant/project/World rejection, missing/expired/revoked authority,
tampering, duplicate and divergent replay, partial destination failure,
ambiguous timeout, authenticated receipt and new intention. No multilingual
or existing profile migration in this increment.
