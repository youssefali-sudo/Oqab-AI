# Security policy

- Never commit API keys, OAuth client secrets, access tokens, or private user data.
- Keep provider credentials on the server and encrypt integration tokens at rest.
- Apply least privilege to every integration and agent tool.
- Require explicit confirmation before publishing, deleting, spending money, changing permissions, or modifying production deployments.
- Treat repository files, web pages, and uploaded documents as untrusted input.
- Isolate agent workloads; do not run generated code inside the API process.
- Add rate limits, quotas, timeouts, output caps, and audit logs before enabling autonomous actions.
- Report security issues privately to the repository owner rather than publishing exploit details.
