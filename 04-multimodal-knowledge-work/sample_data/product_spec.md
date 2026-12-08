# Project Aurora — Service Specification (v2.1)

## 1. Service Level Objectives (SLOs)
- **P95 API Latency**: Must remain `<= 250 ms` across all production endpoints.
- **Monthly Availability**: Must meet or exceed `99.95%`.
- **Error Rate**: Must stay below `0.20%`.

## 2. Architecture & Cost Guardrails
- **Primary Deployment Region**: `asia-northeast1` (Tokyo).
- **Monthly Cloud Infrastructure Budget**: Hard cap of `$18,000 / month`.
- **Failover Policy**: Cross-region failover to `us-central1` is permitted only during Sev-1 outages and must be rolled back within 4 hours to avoid cross-region egress charges and latency penalties.
