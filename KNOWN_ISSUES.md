# Known Issues — Schlage Lock Manager

## PySchlage Library Risks

### Hardcoded Cognito Credentials

PySchlage uses hardcoded AWS Cognito credentials to authenticate with the Schlage Cloud API.
These credentials are embedded in the library's source code and are subject to rotation
by Allegion/Schlage without notice.

**Risk:** If Schlage rotates the Cognito credentials embedded in PySchlage, the library
will fail to authenticate until the library is updated. This is a known limitation of
third-party reverse-engineered API wrappers.

**Mitigation:** Install PySchlage from the main branch (`git+https://github.com/dknowles2/pyschlage@main`).
Monitor the GitHub repository for updates. On authentication failures, update the package:

```bash
pip install --upgrade --force-reinstall pyschlage @ git+https://github.com/dknowles2/pyschlage@main
```

**Not your problem to fix:** If the library breaks due to credential rotation, document it
as a Schlage API change and await a library update. Do not attempt to extract or substitute
Cognito credentials independently.

---

### Password-Based Auth Only

The Schlage Cloud API (as exposed by PySchlage) only supports password-based authentication
via Cognito SRP. OAuth / SSO is not available.

**Impact:** Users must provide their Schlage account password. The password is encrypted
at rest (AES-256-GCM) but is stored server-side. This is a trust trade-off required by
the API's design.

---

### Library Reverse-Engineering

PySchlage is not an official Schlage SDK. It is a community-maintained library that
reverse-engineers the Schlage Cloud API. This means:

- No SLAs or uptime guarantees
- API behavior may change without warning
- No official support channel

**Mitigation:** Keep the library updated. Monitor the GitHub repository:
https://github.com/dknowles2/pyschlage

---

## Phase 1 Scope

This project is scoped to Phase 1 only. The following are explicitly out of scope:

- Physical lock/unlock commands
- Multi-user support
- OAuth / SSO integration
- Access audit logs
- Push notifications

Do not attempt to address these in Phase 1.
