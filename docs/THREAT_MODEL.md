# BANKSHIELD X — Initial Threat Model

## Assets
- Security event telemetry
- SOC user sessions
- Detection rules and model artifacts
- Application binaries/configuration
- Audit evidence and recovery backups

## Trust boundaries
- Desktop client vs backend/services
- Bank/on-prem collector vs cloud ingestion
- Analytics workspace vs independent audit/recovery environment
- Normal operator vs privileged administrator

## Threat scenarios and MVP mitigations
| Threat | MVP control | Remaining limitation |
|---|---|---|
| Suspicious login pattern | Rules + anomaly score | Synthetic data only |
| Unusual data access | Event features + risk score | No real bank integration |
| Local file tampering | SHA-256 manifest check | Manifest itself must be protected externally in production |
| Compromised desktop | No embedded bank secrets; simulated response | No independent remote control plane implemented |
| Audit deletion | Documented independent audit design | External immutable vault not implemented |
| Model manipulation | Versioning is planned | Model signing/attestation not implemented |

## Security claims
Do not claim the application is unhackable, production-ready, RBI-compliant, or able to stop real bank attacks. Demonstrate only implemented controls and label simulations clearly.
