# security — values to set, by area

Open this file when you are implementing a specific area. The order of the whole job is in
[`SKILL.md`](SKILL.md). Every section names the source page checked on 2026-12-08; links are in
[`docs/industry-practices.md`](../../docs/industry-practices.md). The sections on sessions,
cross-site request forgery, login, MFA and OAuth were compared word for word with the Markdown
source of the OWASP Cheat Sheet Series. These values change over time; open the source page again
before applying them to a level-C system.

In every section, use the framework's own mechanism before writing your own. These tables are for
checking that what you use is fully configured.

---

## Passwords

Sources: NIST SP 800-63B-4 and the OWASP Authentication and Password Storage Cheat Sheets.
SP 800-63B-4 is final, published July 2025, and supersedes the previous SP 800-63B.

| Topic | Value |
|---|---|
| minimum length | 15 characters when the password is the only factor; 8 characters when used with MFA |
| maximum length | accept at least 64 characters, never truncate silently, accept every character including Unicode and spaces |
| composition rules | not required |
| periodic forced change | not required; force a change when there is evidence of compromise |
| blocklist | check against lists of common and previously breached passwords |
| storage | Argon2id first choice; minimum 19 MiB memory, 2 iterations, parallelism 1 |
| storage alternatives | scrypt (N=2^17, r=8, p=1) · bcrypt for legacy systems only, work factor 10 or more, input limited to 72 bytes · PBKDF2-HMAC-SHA-256 at 600,000 iterations when FIPS compliance is required |
| salt and pepper | a unique salt per password; a pepper, if used, stored separately in the secret store |
| never use | a fast hash such as plain SHA-256, or reversible encryption (`SEC-04`) |

## Multi-factor authentication

Sources: OWASP Multifactor Authentication Cheat Sheet and NIST SP 800-63B-4.

- Require it for admins and high-privilege accounts, and for sensitive actions: changing password,
  changing email, disabling MFA and elevating privilege.
- Every entry point goes through MFA, including APIs and mobile apps. The entry point without it is
  the one attackers pick.
- Passwords do not resist phishing. NIST requires AAL2 to offer a phishing-resistant option and AAL3
  to use one.
- SMS and phone are classed as restricted factors. The source cites interception via SS7, SIM swaps
  and number porting. Security questions do not count as a factor.
- Email is a factor the source describes as debated as MFA, because all of its security rests on
  the email account.
- Passkeys give phishing-resistant MFA when user verification (PIN or biometric) is performed. A
  presence tap alone does not count as a second factor.
- TOTP codes are noted as still phishable despite their short lifetime.
- Location and IP are risk signals, not factors.
- One-time codes: short-lived, single-use, limited attempts, never logged.
- Changing factors: re-verify with an enrolled factor, not just the open session, and notify the
  user through another channel every time a factor changes.
- Recovering a lost factor: the source suggests single-use recovery codes issued at setup as one
  option, and calls this list suggestions. The team must choose its recovery path and treat it as
  another way in.

## Login and account recovery

Sources: OWASP Authentication and Forgot Password Cheat Sheets.

- The same message in every case, for login, sign-up and reset requests, with similar response
  times and no fast exit when the account does not exist (`SEC-13`).
- Count failed attempts per account, not per source IP.
- The source sets no mandatory attempt count or lockout period; the figures shown are examples. The
  team sets three values itself — attempts allowed, counting window, lockout period — and records
  them.
- A locked account can still use forgot-password, so lockout does not become a way to keep the owner
  out.
- Re-authenticate before changing password, changing email and before sensitive transactions, then
  issue a new session.
- Reset tokens: from a cryptographic random generator, bound to one user, single-use, and expiring.
- Build reset links from the domain in config, never from the request's `Host` header.
- A reset request changes no account state until a valid token is presented.
- After reset: do not log in automatically, notify the account owner by email without the password
  in the message, and ask whether to end all other sessions.

## Sessions and cookies

Source: OWASP Session Management Cheat Sheet.

| Topic | Value |
|---|---|
| cookie flags | `Secure` and `HttpOnly` required. `SameSite=Strict` first choice; `Lax` acceptable; never `None` without `Secure` |
| cookie name | prefix with `__Host-`, as the source recommends for session IDs; this forces `Secure`, no `Domain`, and `Path=/` |
| session ID | at least 64 bits of randomness from a cryptographic random generator |
| reissue ID | every time the privilege level changes; login is the most common case |
| idle timeout | 2 to 5 minutes for high-value work; 15 to 30 minutes for low-risk work |
| absolute lifetime | always capped; the value depends on how long users work continuously. The source's example is 4 to 8 hours for work used all day |
| enforcement | the server decides when a session expires, and logout invalidates the session server-side |

## JWT tokens

Source: OWASP REST Security Cheat Sheet.

- Verify the signature every time. Reject `alg` of `none`. The verifier uses its own configured
  algorithm, never one chosen by the token header (`SEC-09`).
- Check `iss`, `aud` and `exp` every time. Tokens always expire (`SEC-08`).
- On logout, put the token's ID on a denylist until it expires.
- Never send passwords, tokens or API keys in a URL.

## OAuth 2.0 and OpenID Connect

Source: OWASP OAuth 2.0 Protocol Cheat Sheet, which summarises RFC 9700.

Use a maintained library or an identity provider before writing your own. This list is for checking
that the settings are complete.

- Every client type, including single-page apps and mobile apps, uses Authorization Code with PKCE.
- Do not use the Implicit Grant. The source states it is deprecated by RFC 9700 and removed from
  OAuth 2.1 because the token ends up in the URL.
- Do not use the Resource Owner Password Credentials Grant, because the client sees the user's
  password.
- Neither client nor authorization server has a URL that forwards the browser to a destination taken
  from the query (open redirector).
- CSRF protection in the authorization step: PKCE or OpenID Connect's `nonce`. If neither, use a
  one-time token in the `state` parameter bound to the user's browser.
- Access tokens carry only the permissions the job needs and name an audience, preferably a single
  resource server; the resource server checks on every request that the token was issued for it and
  for that action.
- Refresh tokens are sender-constrained with DPoP or mTLS, or rotated — a new one issued and the old
  one revoked immediately — so reuse can be detected.
- Redirect URIs do not use `http`, except native apps looping back to the same device.

## Authorization

Sources: OWASP Authorization Cheat Sheet and OWASP API Security Top 10 2023.

- Default deny; check every request server-side, including files and static resources (`SEC-05`).
- Check object ownership every time an object ID comes from the request. Hard-to-guess IDs do not
  replace the check (`SEC-06`).
- Separate admin functions clearly from user functions, and check permission per function
  (`SEC-07`, `SEC-21`).
- Fields users may edit are on an allow-list; never bind the whole object from the request. Responses
  return only the fields that user should see.
- When a permission check fails or errors, end with a denial and write a log entry.
- Write tests for the authorization logic, both cases that must pass and cases that must be denied.

## API checklist

Source: OWASP API Security Top 10 2023, in the source's order.

| Item | Question |
|---|---|
| Broken Object Level Authorization | Does each endpoint that takes an object ID check that the caller owns it? |
| Broken Authentication | Can a forged or stolen token keep working? |
| Broken Object Property Level Authorization | Is there a field users can see or edit when they should not? |
| Unrestricted Resource Consumption | Can one request consume unlimited resources or money? |
| Broken Function Level Authorization | Can an ordinary user call admin functions? |
| Unrestricted Access to Sensitive Business Flows | Can a business flow be automated to cause harm, e.g. booking everything? |
| Server Side Request Forgery | Does the API fetch from an address the user supplies? |
| Security Misconfiguration | Are the API and surrounding systems configured safely? |
| Improper Inventory Management | Are old versions, experimental or undocumented endpoints still open? |
| Unsafe Consumption of APIs | Do you trust data from other parties' APIs more than data from users? |

API responses: `401` when credentials are missing or invalid, `403` when credentials are valid but
access is not allowed, `405` when the method is not on the list, `413` when the request is too large,
`415` when the content type is not supported, and `429` when the rate is exceeded. Error messages
carry no stack trace.

## Input validation

Source: OWASP Input Validation Cheat Sheet.

- Validate both shape and meaning, with rules per field: fixed choices use exact match, numbers and
  dates have ranges, strings have a maximum length, arrays have a maximum element count.
- Use allow-lists; do not try to recognise attack patterns.
- Limit request size before reading into memory, and set parser ceilings such as nesting depth.
- On failure reject the whole request; do not continue with half-validated data.
- Regexes must match the whole value, limit length before matching, and treat a timeout as a
  failure.
- Accept only configured host names. Reject values containing newline or NUL characters rather than
  stripping them and carrying on.
- Data from internal services and queues is also validated at the trust boundary.

## Rendering data in web pages

Source: OWASP Cross Site Scripting Prevention Cheat Sheet.

- Use the framework's default escaping. Where the framework does not cover it, encode by context:
  HTML body, attribute, JavaScript, CSS and URL each need a different encoder.
- Always quote attribute values, and never put untrusted data into event-handler attributes.
- Use `textContent`, and `setAttribute` with fixed attribute names. Use `innerHTML` only after a
  sanitiser; the source recommends DOMPurify.
- Links from users accept only `http` and `https`.
- Framework escape hatches such as React's `dangerouslySetInnerHTML` and Angular's
  `bypassSecurityTrust` bring the vulnerability back; search for these names during review.
- CSP is an extra layer on top of output encoding, and a WAF does not replace fixing the code.

## Cross-site request forgery

Source: OWASP Cross-Site Request Forgery Prevention Cheat Sheet.

- Use the framework's protection first. If there is none, put a token in every state-changing request
  and verify it server-side.
- Do not change state with GET (`API-08`). If unavoidable, that endpoint needs the same protection
  as any other request.
- Stateless apps use signed double-submit cookies: an HMAC with a server-side secret, bound to the
  session. Signing without session binding protects little. Unsigned double-submit cookies are
  marked not recommended, because an attacker who can write cookies can bypass them.
- Fetch Metadata: reject POST, PUT, PATCH and DELETE when the `Sec-Fetch-Site` header is
  `cross-site`. The source requires a fallback check of `Origin` or `Referer` when the browser does
  not send these headers.
- Custom header: requests without that header are rejected. This relies on the CORS preflight, so it
  breaks when CORS is loose or a subdomain is taken over, and requests from a `<form>` still need
  another protection.
- `SameSite` is an extra layer. The source states it does not replace CSRF protection in most
  systems. Gaps remain: `Lax` only protects unsafe methods; its scope is the registered domain, so it
  includes every subdomain; and CSRF from our own page's JavaScript is not stopped. Use it together
  with a token.
- Login page: create a temporary pre-login session with a token in the form. After a successful
  login, discard that session and create a new one.
- An XSS vulnerability defeats all of these protections.

## Outbound requests whose target comes from a user

Source: OWASP Server Side Request Forgery Prevention Cheat Sheet.

| Case | Control |
|---|---|
| the app may only call known destinations | exact full-value allow-list, not partial matching; disable following redirects; check the address after name resolution; accept only a name or IP from the user and build the URL yourself |
| the app must call arbitrary external destinations | reject internal, loopback, link-local and cloud metadata addresses (e.g. `169.254.169.254`); accept only `http` and `https` |
| network layer | firewall rules that stop the app calling unrelated internal networks |
| on AWS | use IMDSv2 and disable IMDSv1 |

The source states denylists are easy to bypass; use allow-lists where you can.

## File uploads

Source: OWASP File Upload Cheat Sheet.

- Allow-list only the extensions the business needs. Check after decoding the file name; watch for
  double extensions and NUL characters (`SEC-11`).
- Do not trust the `Content-Type` header. Check the file's real type, and do not rely on the file
  signature alone.
- Rename server-side with a random value (`FILE-07`).
- Limit file size, and check size after decompressing archives.
- Store on a different host; if you cannot, store outside the webroot and serve downloads through a
  reference ID.
- Re-encode images and strip metadata. Pass documents through a scanner where available.
- Only authenticated, authorised users may upload.

## Response headers

Source: OWASP HTTP Headers Cheat Sheet.

| Header | Value |
|---|---|
| `Strict-Transport-Security` | `max-age=63072000; includeSubDomains; preload`. An expired certificate locks users out for this whole period, so monitor expiry dates before enabling it |
| `X-Content-Type-Options` | `nosniff` |
| `X-Frame-Options` | `DENY`, or CSP's `frame-ancestors` |
| `Referrer-Policy` | `strict-origin-when-cross-origin` |
| `Cache-Control` | `no-store` for responses containing sensitive data |
| `Permissions-Policy` | disable unused features, e.g. `geolocation=(), camera=(), microphone=()` |
| `Cross-Origin-Opener-Policy` | `same-origin` |
| `Content-Security-Policy` | written per app; for APIs that serve no pages, `default-src 'none'; frame-ancestors 'none'` |
| CORS | never `*` with credentials; exact-match origins; never allow `null` (`SEC-10`) |
| remove | `X-Powered-By`, `X-AspNet-Version`, and version details in `Server` |

## Cryptography

Sources: OWASP Cryptographic Storage and Transport Layer Security Cheat Sheets.

| Topic | Value |
|---|---|
| TLS version | 1.3 by default, 1.2 for compatibility; disable 1.0, 1.1 and every SSL version |
| TLS compression | off |
| certificates | RSA keys of 2048 bits or more, or ECDSA; SHA-256 signatures. Wildcard certificates only where necessary, never shared across trust levels |
| plain HTTP | web pages redirect with 301 and enable HSTS; APIs fail |
| data encryption | AES with keys of 128 bits or more, 256 recommended, GCM or CCM mode |
| RSA | 2048 bits or more, with OAEP |
| random generator | the language's cryptographic generator, e.g. Python's `secrets` and Node's `crypto.randomBytes()` |
| keys | kept apart from the data in a key-management service; data-encryption keys and key-encryption keys are separate; rotate on suspected compromise and on a schedule |
| never use | home-made algorithms, keys in code or in the repo, ECB mode |

## Secrets

Sources: OWASP Secrets Management Cheat Sheet, GitHub documentation, and the OWASP Cryptographic
Storage Cheat Sheet.

- Store in a central secret store with access logs; each system sees only what it needs.
- OWASP recommends avoiding passing secrets through environment variables where possible, because
  they leak through diagnostic pages and other processes.
- Pipelines use OIDC to obtain short-lived permissions instead of permanent keys.
- Enable push protection, which blocks pushes containing secrets before they reach the repo.
  Bypassing requires a reason and creates an alert.
- Every machine account and API key has an owner, a purpose, an expiry date, a rotation method and a
  retirement procedure.
- When leaked: revoke, reissue, then delete. See [`INCIDENT.md`](INCIDENT.md).

## Security logs

Source: OWASP Logging Cheat Sheet.

| Log | Never log directly |
|---|---|
| input and output validation failures | session IDs and access tokens |
| authentication successes and failures | passwords |
| permission denials | connection strings and encryption keys |
| session anomalies | card and payment data |
| application errors, startup and shutdown | sensitive personal data |
| use of high-risk functions and admin actions | |

The matching catalog entries are `OBS-05`, `OBS-11`, `CFG-06` and `SHIP-16`.

## npm dependencies

Sources: npm documentation, the CISA alert of 23 Sep 2025, and the GitHub blog of 22 Sep 2025.

- `npm ci` requires a lockfile, fails when the lockfile does not match `package.json`, removes
  `node_modules` before installing, and never rewrites the lockfile. Always use it in CI.
- With `ignore-scripts` set to `true`, npm does not run scripts declared in `package.json`. Commands
  that run a script by name, such as `npm test`, still run the target script but not its pre- and
  post-scripts.
- Results of a trial run on npm 11.7.0 on 2026-12-08 with a test package that has a `postinstall`:
  `npm install` and `npm ci` run both the dependency's and the project's scripts ·
  `npm ci --ignore-scripts` and an `.npmrc` with `ignore-scripts=true` run neither ·
  `npm rebuild <name> --ignore-scripts=false` runs the named package's scripts; use it to enable
  packages one at a time after review.
- Set `ignore-scripts=true` in the project's `.npmrc`, so CI and developer machines get the same
  value without remembering a flag.
- The Shai-Hulud worm spread through post-install scripts, so disabling scripts in CI and on
  developer machines cuts that path, at the cost of enabling some packages individually.
- Package maintainers use trusted publishing instead of tokens, and enforce WebAuthn 2FA for
  publishing.
- After a registry incident: walk the lockfile including transitive dependencies, pin versions
  released before the incident, and rotate the secrets of every developer who installed during that
  window.

## Other package managers

Sources: NuGet, pnpm, Yarn and pip documentation, read from the source files in each project's repo
on 2026-12-08. The same principle as npm: CI installs from the lockfile and fails when it does not
match, and the team knows which packages run code at install time.

| Manager | Install from lockfile | Code run at install time |
|---|---|---|
| NuGet (.NET) | set `RestorePackagesWithLockFile` to `true` in the project file to get `packages.lock.json`, then have CI run `dotnet restore --locked-mode`, which fails when the project's dependency list changed after the lockfile was created | not yet checked |
| pnpm | in CI, install fails by itself when the lockfile needs updating; outside CI use `pnpm install --frozen-lockfile` | current docs: `strictDepBuilds` defaults to `true` and packages that run scripts must be allowed in `allowBuilds` · `minimumReleaseAge` defaults to 1440 minutes, i.e. versions published less than a day ago are not installed · setting names changed in version 11; open the docs for your version |
| Yarn (2 and later) | `yarn install --immutable` fails when the lockfile would change, and is on by default in CI; `--frozen-lockfile` is the old, deprecated name | the `enableScripts` setting controls whether packages may run install scripts; the default differs by version, and is `false` in the main-branch source read |
| pip | hash-checking mode with `--require-hashes`, which requires a hash for every requirement | `--only-binary :all:` disables installing from source, which runs build code, and `--no-deps` prevents pulling anything not in the requirements file |

## Repo and GitHub Actions

Sources: GitHub documentation on protected branches and secure use of Actions, and the OWASP Top 10
CI/CD Security Risks.

- Main branch: require review, require automated checks to pass, disable force push and deletion,
  and enable the option that stops admins bypassing the rules, which is off by default.
- The approver must not be the last person who pushed, and old approvals are dismissed when new
  commits arrive.
- Third-party actions are pinned to a full commit SHA, never a branch or tag name that can move.
- `GITHUB_TOKEN` defaults to read-only; each job requests only the extra permissions it uses.
- Values from issues, branch names and commit messages reach scripts through environment variables,
  never interpolated into the command line.
- Avoid `pull_request_target` and `workflow_run` with untrusted code.
- Public repos should almost never use self-hosted runners.
- Enable secret-scanning alerts and Dependabot security update pull requests.
- A new scanner starts by failing only on new findings, then the existing backlog is cleared on a
  schedule, because a scanner that is red every run tends to get switched off by the team.
