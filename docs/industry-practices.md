# Practices from other companies that this pack borrows

This file answers: which company's practice each step in a skill comes from, and where to read the original.
Read it when: you want the origin of a rule before adapting it to your team, or someone asks "why do it this way".
Not covered: ISO standards (see [iso-map.md](iso-map.md)) and facts about LLMs (see [llm-reality.md](llm-reality.md)).

## Before you read

- Every row is a paraphrase, not the source's wording. The sources were opened and read on 2026-12-08.
- Only what was found on the linked page is included. Practices that are passed around but whose source
  could not be found are not in this file.
- What worked for one company is evidence from its context. This pack takes it as a starting point and has
  not measured it with agents itself.
- Web pages change. If a link is dead or the content no longer matches a row, fix the row or delete it.

---

## OpenAI — Harness engineering

Source: "Harness engineering: leveraging Codex in an agent-first world" by Ryan Lopopolo, published 2026-02-11
<https://openai.com/index/harness-engineering/>

| What the article describes | Where it is in this pack |
|---|---|
| An `AGENTS.md` of about one hundred lines works as a table of contents. A single large file was tried and failed: it competes for context, has so many instructions that none stands out, rots fast and is hard to check | `repo-blueprint` step 3 |
| Knowledge in the repo is the primary source. What the agent cannot reach does not exist | `repo-blueprint` hard rule 1 |
| A `docs/` layout separating design docs, active and completed plans, generated docs, product specs and library reference docs | `repo-blueprint` step 2 (folder names adapted to this pack's skills) |
| Linters and CI check that docs are fresh and cross-links are correct, and an agent sweeps the docs periodically | `repo-blueprint` step 5 |
| Code layers in each domain are fixed and enforced by custom linters and structural tests | `architecture` step 6 |
| Linter error messages include how to fix the problem, so the next agent run can fix it alone | `delivery` step 2 |
| The team's principles are written as rules, with a continuous cleanup cycle for low-quality code the agent produces — replacing the earlier practice of the team spending Fridays, about a fifth of the week, cleaning up by hand | `proof` repo sweep step · `anti-pattern-check` C cycles |
| Choose plain technology the agent knows well, and sometimes write a small helper instead of pulling in a library whose internals you cannot see | `kickoff` phase 2, the "what already exists" section |

## Anthropic — Claude Code best practices

Source: <https://code.claude.com/docs/en/best-practices>

| What the docs recommend | Where it is in this pack |
|---|---|
| Give the agent a pass/fail check it can run itself, and ask for evidence as commands and their output | `proof` hard rules · `test-integrity` |
| The repo's instruction file must be short: commands that really run and things that need repeating; cut what can be learned by reading the code (the memory guide that page links to caps it at no more than two hundred lines) | `repo-blueprint` step 3 |
| Rules that must not be missed belong in hooks, which the machine enforces | `repo-blueprint` steps 3 and 6 · `delivery` hard rules |
| Have the agent interview you until it can write a spec, write the spec to a file, then start building in a new session | `kickoff` phase 0 |
| Clear context between unrelated tasks, and use subagents for context-heavy searches | `repo-blueprint` step 4 (same principle: load only what the task uses) |

## AGENTS.md

Source: <https://agents.md/>

| What the page states | Where it is in this pack |
|---|---|
| It is a README for agents, separate from the README written for people | `repo-blueprint` steps 2 and 3 |
| In a repo with several such files, the one closest to the file being edited applies, and a direct instruction from the user overrides the files | `repo-blueprint` step 3 |
| The format is stewarded by the Agentic AI Foundation under the Linux Foundation | Why this pack uses `AGENTS.md` as the primary name and has files with other names point to it |

## Google — Engineering Practices

Source: <https://google.github.io/eng-practices/review/developer/small-cls.html> and
<https://google.github.io/eng-practices/review/reviewer/standard.html>

| What the docs state | Where it is in this pack |
|---|---|
| One change should be small and do one thing. About one hundred lines is reasonable; about one thousand lines is usually too large | `repo-blueprint` step 6 · `SHIP-09` |
| Separate refactoring from feature work | `LEG-06` |
| A reviewer should approve once the change definitely improves the overall health of the code, even if it is not perfect | `proof` step: read your own diff as a reviewer |

## Microsoft

Source: Engineering Fundamentals Playbook <https://playbook.microsoft.com/code-with-engineering/> and the ADR article on the Azure Architecture Blog
<https://techcommunity.microsoft.com/blog/azurearchitectureblog/-/4463013>

| What the docs state | Where it is in this pack |
|---|---|
| A project's engineering fundamentals checklist, and a definition of "done" the team agrees on and writes into the project | `proof` output block · `repo-blueprint` step 3 (how to prove a task is done lives in `AGENTS.md`) |
| One ADR per significant decision, stored in the repo's ADR folder. When the decision changes, write a new ADR that supersedes it; do not edit the old one | `architecture` step 7 · `repo-blueprint` step 1 (records) |

## Scrum Guide

Source: The 2020 Scrum Guide by Ken Schwaber and Jeff Sutherland <https://scrumguides.org/scrum-guide.html>

| What the guide states | Where it is in this pack |
|---|---|
| The Product Owner is accountable for ordering the Product Backlog | `product-context` hard rule 2 |
| A Sprint lasts one month or less | `product-context` step 6 |
| Each artifact has one commitment: Product Goal, Sprint Goal and Definition of Done | `product-context` step 6 (cycle goal · definition of done) |
| An item that does not meet the Definition of Done cannot be released or shown at the Sprint Review, and returns to the Product Backlog | `product-context` step 6 |
| During the Sprint, no changes are made that endanger the Sprint Goal, quality does not decrease, and scope may be renegotiated with the Product Owner | `product-context` step 6, the row on interruptions |
| The Sprint Review inspects the outcome of the cycle and decides future adaptations; the Sprint Retrospective looks for ways to increase quality and effectiveness of how the team works | `product-context` step 6, the review and retrospective rows |
| Items that can be done within one Sprint are considered ready for selection, usually after refinement makes them smaller | `product-context` step 5, the "ready" checklist |

The guide does not mention personas, user stories, a Definition of Ready or INVEST. The parts of
`product-context` that use them are common industry practice with no source this file has checked.

---

## Kubernetes — official documentation

Source: documentation pages at <https://kubernetes.io/docs/>, linked in each row, read on 2026-12-08.
The first table was read through a page reader that returned a summary, not compared word for word. The
second table was compared word for word with the source Markdown of the same pages in the
`kubernetes/website` repo, branch `main` (<https://github.com/kubernetes/website/tree/main/content/en/docs>).
Defaults change between versions; before relying on one, open the docs for the version your cluster runs.
Every row is used in `kubernetes`.

| What the docs state | Page |
|---|---|
| Keep config files in version control before applying · a bare Pod is not rescheduled when its node dies; use a Deployment or StatefulSet | <https://kubernetes.io/docs/concepts/configuration/overview/> |
| Three probe types: startup (the other two wait until it passes) · liveness (on failure the kubelet restarts the container) · readiness (on failure the Pod is removed from the Service's endpoints, without a restart) · a misconfigured liveness probe can cause cascading failures | <https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/> |
| A request is what the scheduler uses and is reserved · a limit is the ceiling · exceeding the memory limit gets the container killed · exceeding the CPU limit gets it throttled | <https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/> |
| Three QoS classes, Guaranteed, Burstable and BestEffort, and eviction order starting with BestEffort | <https://kubernetes.io/docs/concepts/workloads/pods/pod-qos/> |
| A PodDisruptionBudget limits how many Pods go down at once from voluntary disruptions. It cannot prevent involuntary disruptions, but they still count against the budget | <https://kubernetes.io/docs/concepts/workloads/pods/disruptions/> |
| The recommended label set, prefixed `app.kubernetes.io/` | <https://kubernetes.io/docs/concepts/overview/working-with-objects/common-labels/> |
| A Deployment defaults to RollingUpdate with `maxSurge` and `maxUnavailable` at 25% each · `kubectl rollout status` and `kubectl rollout undo` · the default `revisionHistoryLimit` is ten | <https://kubernetes.io/docs/concepts/workloads/controllers/deployment/> |
| When a Pod shuts down, the kubelet sends TERM, waits the grace period, then sends KILL | <https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/> |
| Three Pod Security Standards levels, and what the Restricted level enforces | <https://kubernetes.io/docs/concepts/security/pod-security-standards/> |
| Pod Security Admission uses namespace labels with enforce, audit and warn modes | <https://kubernetes.io/docs/concepts/security/pod-security-admission/> |
| Security checklist: least privilege · disable unused token mounts · a deny-all NetworkPolicy per namespace · reference images by digest and avoid `latest` · set memory limits | <https://kubernetes.io/docs/concepts/security/security-checklist/> |
| Secrets are stored base64-encoded, unencrypted, in etcd by default · enable encryption at rest · use an external secret store · do not commit Secret files | <https://kubernetes.io/docs/concepts/security/secrets-good-practices/> |
| Pods are not isolated by default · NetworkPolicy needs a network plugin that supports it, otherwise it has no effect | <https://kubernetes.io/docs/concepts/services-networking/network-policies/> |
| RBAC: least privilege, bind at namespace level first, no wildcards, avoid `cluster-admin` and `system:masters` | <https://kubernetes.io/docs/concepts/security/rbac-good-practices/> |
| ResourceQuota per namespace · with a CPU or memory quota, Pods must specify requests/limits · a LimitRange can supply defaults | <https://kubernetes.io/docs/concepts/policy/resource-quotas/> |
| Gateway API (GatewayClass, Gateway, HTTPRoute) is described as the successor to Ingress | <https://kubernetes.io/docs/concepts/services-networking/gateway/> |

Compared word for word with the source files on 2026-12-08:

| What the docs state | Page |
|---|---|
| The Pod termination grace period defaults to 30 seconds · the kubelet runs `preStop` before sending TERM · if the hook has not finished when the period ends, it gets a one-time 2-second extension · at the same time as the kubelet starts shutdown, the control plane evaluates removing the Pod from EndpointSlices · a terminating endpoint always has `ready` set to `false` and carries a `serving` condition | <https://kubernetes.io/docs/concepts/workloads/pods/pod-termination/> |
| `preStop` must finish before TERM can be sent, and the grace period starts counting before the hook runs | <https://kubernetes.io/docs/concepts/containers/container-lifecycle-hooks/> |
| A worked example of the `ready`, `serving` and `terminating` endpoint states during shutdown | <https://kubernetes.io/docs/tutorials/services/pods-and-endpoint-termination-flow/> |
| HorizontalPodAutoscaler: the desired-replicas formula, the default 15-second sync period, the 0.1 tolerance, the 5-minute wait before scaling down, a container with no request leaves the CPU figure undefined, and the advice to remove `spec.replicas` from the manifest | <https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/> |
| `topologySpreadConstraints`: `maxSkew`, `topologyKey`, `whenUnsatisfiable` (default `DoNotSchedule`), and no guarantee after Pods are removed | <https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/> |
| CronJob: the three `concurrencyPolicy` values, time zones, the cases of creating a job twice or not at all, the rule after more than 100 missed schedules, and the default history limits of 3 and 1 | <https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/> |
| Job: allowed `restartPolicy` values, `backoffLimit` default 6, `activeDeadlineSeconds` takes precedence, and the advice on `ttlSecondsAfterFinished` | <https://kubernetes.io/docs/concepts/workloads/controllers/job/> |
| StatefulSet: requires a headless Service, ordered creation and shutdown, volumes are not deleted with it, and scale to 0 before deleting | <https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/> |
| PersistentVolume: reclaim policies, the `Delete` default for dynamically provisioned volumes, `Recycle` is deprecated, and the four access modes | <https://kubernetes.io/docs/concepts/storage/persistent-volumes/> |
| `kubectl diff` and the meaning of exit codes 0, 1 and greater than 1 | <https://kubernetes.io/docs/reference/kubectl/generated/kubectl_diff/> |
| `kubectl apply --dry-run` accepts `none`, `server` and `client` | <https://kubernetes.io/docs/reference/kubectl/generated/kubectl_apply/> |
| kubectl has supported kustomization files since 1.14, via `kubectl kustomize` and `kubectl apply -k` | <https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/> |

**Not done yet:** the sample manifests in `kubernetes` have never been applied to a real cluster; they
were only checked to parse as YAML and to carry every value in the skill's table · the docs read do not
prescribe a delay in `preStop` · Helm has not been checked. Defaults that `kubernetes` marks as its own
(such as setting the memory limit equal to the request, or keeping the database outside the cluster) are
the author's proposals and do not come from these pages.

## Security — sources used for checking

Source: the web pages linked in each row, read on 2026-12-08. The first pass went through a page reader
that summarized content and truncated long pages. A second pass the same day compared word for word with
the source files: the Markdown files in the `OWASP/CheatSheetSeries` repo, and the PDF files from NIST,
CISA, Verizon and Thailand's Ministry of Digital Economy and Society. Rows that passed the second pass are
marked "compared word for word". What remains is listed at the end of this section and in the list at the
end of the `security` file. Every row is used in `skills/security/`.

| What the source states | Page |
|---|---|
| OWASP Top 10 2025: ten items from Broken Access Control to Mishandling of Exceptional Conditions, and the prevention list for Software Supply Chain Failures | <https://top10.owasp.org/2025/> |
| OWASP API Security Top 10 2023: ten items | <https://api-security.owasp.org/editions/2023/en/0x11-t10/> |
| OWASP ASVS 5.0.0, published 30 May 2025, has seventeen chapters and three levels; level 2 is the level most applications should reach | <https://asvs.owasp.org/> · <https://github.com/OWASP/ASVS/tree/v5.0.0/5.0/en> |
| OWASP Top 10 for LLM Applications 2025, including mitigations for Prompt Injection and Excessive Agency | <https://genai.owasp.org/llm-top-10/> |
| OWASP Top 10 for Agentic Applications for 2026, published 9 Dec 2025 | <https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/> |
| OWASP Top 10 CI/CD Security Risks: ten items | <https://owasp.org/www-project-top-10-ci-cd-security-risks/> |
| Threat Modeling: the four questions, STRIDE, and the four responses | <https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html> |
| Password Storage: Argon2id, scrypt, bcrypt, PBKDF2 with minimum parameters, salt and pepper | <https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html> |
| Authentication: password length, a single generic error message, re-authentication, and a failed-login counter tied to the account (the last part compared word for word; the source sets no numbers) | <https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html> |
| Multifactor Authentication: when to require it, SMS and phone as restricted factors, the status of email, passkeys and TOTP, and changing and recovering factors (compared word for word) | <https://cheatsheetseries.owasp.org/cheatsheets/Multifactor_Authentication_Cheat_Sheet.html> |
| Forgot Password: rules for reset tokens and responses | <https://cheatsheetseries.owasp.org/cheatsheets/Forgot_Password_Cheat_Sheet.html> |
| Session Management: cookie flags, the `__Host-` prefix, 64 bits of entropy, ID regeneration, idle timeouts of 2 to 5 minutes and 15 to 30 minutes, example absolute lifetimes of 4 to 8 hours, and server-side enforcement (compared word for word) | <https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html> |
| Authorization: deny by default, check every request, and test the authorization logic | <https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html> |
| Input Validation: syntactic and semantic, allowlists, size limits, and server-side validation | <https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html> |
| Cross Site Scripting Prevention: context-aware encoding, safe sinks, and framework escape hatches | <https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html> |
| Cross-Site Request Forgery Prevention: tokens, signed double-submit cookies, Fetch Metadata with a custom-header fallback, the limits of SameSite, and login CSRF (whole page compared word for word) | <https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html> |
| Server Side Request Forgery Prevention: the two cases, allowlists, and address ranges to reject | <https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html> |
| File Upload: extension, real type, file name, size and storage | <https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html> |
| HTTP Headers: recommended values for each header, and headers to remove | <https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html> |
| Cryptographic Storage: algorithms, modes, random number generation and key management | <https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html> |
| Transport Layer Security: which versions to enable, certificates, and handling plain HTTP | <https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html> |
| REST Security: JWT rules, status codes and API keys | <https://cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html> |
| OAuth 2.0 Protocol: Authorization Code with PKCE for every client type, deprecation of the Implicit and Password grants, token audience restriction, and refresh token rotation (compared word for word) | <https://cheatsheetseries.owasp.org/cheatsheets/OAuth2_Cheat_Sheet.html> |
| Secrets Management: a central store, rotation, short-lived credentials in CI/CD, and the sequence after a leak | <https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html> |
| Logging: events that must be logged, and data that should not be logged as is | <https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html> |
| NIST SP 800-63B-4: password length, no composition rules or periodic changes, blocklists, and phishing-resistant options | <https://pages.nist.gov/800-63-4/sp800-63b.html> |
| NIST SP 800-63B-4 is final, dated 31 July 2025, and supersedes SP 800-63B | <https://csrc.nist.gov/pubs/sp/800/63/b/4/final> |
| NIST SSDF version 1.1 (SP 800-218): four practice groups — prepare the organization, protect the software, produce well-secured software, and respond to vulnerabilities | <https://csrc.nist.gov/Projects/ssdf> |
| NIST SP 800-61 Revision 3, published April 2025, replaces the 2012 edition · an incident response life cycle built on the six CSF 2.0 functions, the roles involved, the elements of a policy, and the Detect, Respond and Recover recommendations (compared word for word with the PDF's chapter 2 and the response tables) | <https://csrc.nist.gov/pubs/sp/800/61/r3/final> · <https://doi.org/10.6028/NIST.SP.800-61r3> |
| NIST CSF 2.0, dated 26 Feb 2024, six functions: Govern, Identify, Protect, Detect, Respond, Recover (compared word for word with the PDF) | <https://doi.org/10.6028/NIST.CSWP.29> |
| SLSA version 1.2, status Approved, has a Build track with four levels (L0 to L3) and a Source track with four levels (L1 to L4) | <https://slsa.dev/spec/v1.2/> |
| CISA KEV: use it as an input for prioritizing vulnerability fixes | <https://www.cisa.gov/known-exploited-vulnerabilities-catalog> |
| #StopRansomware guide: offline, encrypted, tested backups; updating internet-facing systems; phishing-resistant MFA; not exposing services such as RDP to the internet | <https://www.cisa.gov/stopransomware/ransomware-guide> |
| The same guide, PDF dated October 2023, part 2: a twenty-one-item response checklist, isolating machines before powering them off, and the statement that paying the ransom is not recommended (compared word for word) | <https://www.cisa.gov/sites/default/files/2025-03/StopRansomware-Guide%20508.pdf> |
| CISA's alert on the Shai-Hulud worm on npm, dated 23 Sep 2025, and its recommendations | <https://www.cisa.gov/news-events/alerts/2025/09/23/widespread-supply-chain-compromise-impacting-npm-ecosystem> |
| GitHub's plan for npm, dated 22 Sep 2025: trusted publishing, short-lived tokens and FIDO-based 2FA | <https://github.blog/security/supply-chain-security/our-plan-for-a-more-secure-npm-supply-chain/> |
| `npm ci` (compared word for word) and `ignore-scripts`, tried on npm 11.7.0 with a test package | <https://docs.npmjs.com/cli/v11/commands/npm-ci> · <https://docs.npmjs.com/cli/v11/using-npm/config> |
| NuGet: `RestorePackagesWithLockFile`, `packages.lock.json` and `dotnet restore --locked-mode` (compared word for word) | <https://learn.microsoft.com/en-us/nuget/consume-packages/package-references-in-project-files> |
| pnpm: CI installs fail when the lockfile needs updating; `strictDepBuilds`, `allowBuilds` and `minimumReleaseAge` (compared word for word) | <https://pnpm.io/cli/install> · <https://pnpm.io/settings> |
| Yarn: `yarn install --immutable` and the `enableScripts` setting (read from the source of the `yarnpkg/berry` repo, main branch) | <https://yarnpkg.com/cli/install> · <https://yarnpkg.com/configuration/yarnrc> |
| pip: hash-checking mode, `--require-hashes`, `--only-binary` and `--no-deps` (compared word for word) | <https://pip.pypa.io/en/stable/topics/secure-installs/> |
| Verizon's 2026 DBIR summary page: 31% of breaches began with a software vulnerability, and 48% involved ransomware | <https://www.verizon.com/business/resources/reports/dbir/> |
| The same report's executive summary: use of stolen credentials fell to 13% · 26% of KEV vulnerabilities fully remediated, median 43 days · ransomware up from 44%, and 69% of victims did not pay · third parties involved in 48% · the human element in 62% · phishing 16% (compared word for word with the PDF) | <https://www.verizon.com/business/resources/executivebriefs/2026-dbir-executive-summary.pdf> |
| Example jurisdiction — Thailand's Personal Data Protection Act B.E. 2562 (2019), section 37(4), from an unofficial English translation: notify the regulator within 72 hours of becoming aware where feasible, the exceptions, and notifying data subjects when the risk is high (compared word for word) | <https://www.mdes.go.th/law/detail/3577> |
| The OWASP Top 10 project page states that the 2025 edition is the latest published | <https://owasp.org/www-project-top-ten/> |
| GitHub: the sequence after pushing a secret to a repo, and what remains after rewriting history | <https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository> |
| GitHub: protected branch options | <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches> |
| GitHub: push protection blocks pushes containing secrets before they reach the repo | <https://docs.github.com/en/code-security/secret-scanning/introduction/about-push-protection> |
| GitHub: Dependabot security update pull requests | <https://docs.github.com/en/code-security/dependabot/dependabot-security-updates/about-dependabot-security-updates> |
| GitHub Actions: secure use (pin actions to a full SHA, token permissions, OIDC, and preventing script injection) | <https://docs.github.com/en/actions/reference/security/secure-use> |
| Claude Code: permission modes, prompt injection defences, and the limits of the working-directory boundary | <https://code.claude.com/docs/en/security> |
| Claude Code: allow, ask and deny rules, rule precedence, and example deny rules for secret files | <https://code.claude.com/docs/en/permissions> |
| Claude Code: what the sandbox restricts, and that it does not run natively on Windows | <https://code.claude.com/docs/en/sandboxing> |

**Read only through a summary so far:** OWASP rows not marked "compared word for word", the GitHub docs and the Claude Code docs.

**Not yet read:** the Thai-language text of Thailand's PDPA in the Royal Gazette and the 2022 breach
notification rules (the Royal Gazette website returned 403) · the full 2026 DBIR · the preparation tables
of NIST SP 800-61 Revision 3 · the publication date of OWASP Top 10 2025.

**Secondary source read for coverage, not used as a source of facts:** <https://github.com/pitimon/claude-cybersecurity-skill>
is a set of security reference documents across twenty-two domains, written for monitoring teams,
governance teams and consultants. That repo has no LICENSE file, so no content was copied. Topics this
reading added to `security`: making scanners fail only on new findings, the life cycle of machine
accounts, expiry dates on risk acceptances, searching for the same class of vulnerability after an
incident, and logging an agent's tool calls. That repo's standards register was last reviewed on
2026-02-22, so some entries are older than what was checked here — for example, its OWASP Top 10 is still
the 2021 edition. Teams that need per-domain depth beyond `security` can use that set alongside it,
checking legal figures against the statute before citing them.

---

## Where this pack differs from its sources

| Source | This pack | Because |
|---|---|---|
| OpenAI splits `docs/` by kind of product document | Splits by registry versus record first | This repo's own lesson: a summary generator once overwrote dated evidence records because it treated every doc file as a registry (BACKLOG item B29) |
| The OpenAI article describes a team that has the agent write nearly all the code | A person approves every irreversible action on the real system | The systems this pack targets touch money, stock, and data that goes wrong silently (`AI-02`, `AI-18`) |
| The Scrum Guide defines a team with a Product Owner, Scrum Master and Developers, plus five events | Takes only the commitments and the cadence; no Scrum Master, and a cycle file instead of the Daily Scrum | The target user is a solo developer or small team working with agents, so this pack is not Scrum as the guide defines it |
| Google's guidance is written for human review | Applied to an agent reviewing its own work before handing it over, and a person still reviews | An agent's report that it checked is not evidence that it checked ([llm-reality.md](llm-reality.md) item F1) |
