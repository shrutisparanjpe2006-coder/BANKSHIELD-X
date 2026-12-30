# BANKSHIELD X — MVP Architecture

## Trust zones
1. **Bank/on-prem zone:** synthetic event producer and (future) local collector.
2. **Analytics zone:** Databricks processes security telemetry through Bronze, Silver and Gold Delta layers.
3. **Independent security zone:** integrity evidence, separate audit storage and recovery controls are future deployment requirements, not fully implemented in this MVP.
4. **SOC client:** local desktop UI presents event analysis and simulated response actions.

## Data flow
Synthetic event generator -> CSV -> local detection engine / Databricks notebook -> risk-ranked events -> desktop SOC.

## MVP boundaries
- Local desktop app is a prototype client.
- Databricks notebook is the cloud analytics component.
- The local ML engine uses Isolation Forest plus interpretable rules.
- Containment is simulated only.
- Integrity monitoring is a local SHA-256 comparison against a manifest.

## Production evolution
Add authenticated event ingestion, mTLS, OIDC/MFA, external KMS, private networking, independently administered audit storage, immutable backups, signed releases, central policy service, high availability and third-party security assessment.
