# Security Notes

The starter includes password hashing, JWT validation, role checks, upload MIME/extension validation, CORS configuration, and non-public administration endpoints.

Before production:

- use a high-entropy secret from a secret manager
- enable HTTPS only and secure cookies if tokens are moved from browser storage to cookies
- add email verification, reset tokens, MFA, account lockout, and suspicious-login detection
- scan uploaded PDFs for malware before publishing
- enforce tenant and organization boundaries if the platform becomes multi-tenant
- add audit logs for every admin mutation
- introduce API rate limiting at the gateway and Redis-backed application limits
- run SAST, dependency, container, and secret scans in CI
