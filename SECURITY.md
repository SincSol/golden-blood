# Security policy

## Report a vulnerability privately

Email [waqasdotenv@gmail.com](mailto:waqasdotenv@gmail.com) with the subject “Golden Blood security report”. Keep details out of public issues, pull requests, comments and CI logs. If you need a secure transfer method, request one before sharing sensitive evidence.

Include the affected revision, target OS and architecture, compiler and adapter versions, a minimal reproduction with synthetic inputs, and the impact you observed. Remove credentials, signing keys, personal data, private paths and proprietary files. Do not test on systems or accounts without permission.

Examples include a permission bypass, an unsafe file operation, a compromised build artifact or an update accepted without verification. For ordinary defects with no security impact, use the [public issue forms](https://github.com/SincSol/golden-blood/issues/new/choose).

## Coverage and response

Golden Blood is in development. We accept reports against current main and active development branches. No stable version or maintenance window has been announced.

Maintainers should acknowledge reports privately, restrict access to the people investigating, reproduce the failure in isolation and coordinate a fix and disclosure with the reporter. Add a regression test using sanitized data. Do not publish sensitive details in test fixtures or commit messages. A maintainer must authorize signing, publication and any release containing the fix.
