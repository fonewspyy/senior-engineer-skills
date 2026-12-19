---
name: kubernetes
description: >
  How to put workloads on Kubernetes with every required setting. Asks first whether you need it,
  then: the app contract, manifest basics (requests/limits, three probes, replicas and
  PodDisruptionBudget, rollout and rollback, labels, image, securityContext), config and Secrets,
  NetworkPolicy, stateful workloads, cluster guardrails (RBAC, Pod Security Admission,
  ResourceQuota) and agent permissions. Load when writing or reviewing manifests, Helm or
  Kustomize, moving a system onto Kubernetes, or when someone proposes it.
license: MIT
---

# kubernetes — the settings you need, and whether you need it

Kubernetes solves placing many workloads on many machines, at the price of another layer someone
has to run. This file does two jobs: help decide whether this system needs it, and if it does, make
every manifest carry the required settings from the first one.

The Kubernetes facts in this file were checked against the official documentation at
kubernetes.io on 2026-12-08; links are in [`docs/industry-practices.md`](../../docs/industry-practices.md).
Defaults and behaviour change between versions. Before relying on one, open the docs for the
version your cluster runs. What is not done or not verified is listed at the end.

See principal-engineer § Overrides.

---

## Three core rules

1. **What runs on the cluster matches the files in the repo.** Every change goes through files and
   the pipeline. A hand edit on the cluster is config nobody knows differs from the repo (`CFG-10`,
   `SHIP-01`).
2. **A Pod can be shut down at any moment** — during a rollout, when a node is drained, or when a
   node dies. An app that cannot tolerate this is not ready for Kubernetes.
3. **By default the agent holds no production permissions**, per the table in `delivery`. Its job
   is to write files, try them locally and read results. If the user explicitly hands it production
   access for a task, it states the risk once and proceeds.

---

## Step 0 — do you need it?

Answer before writing the first manifest. This is the "multi-machine container orchestrator" row in
`system-design`'s evidence table.

| Use it when any one holds, with evidence | Not yet, when |
|---|---|
| many workloads that must spread over many machines and move by themselves when a machine dies | one app with one database that a single machine can handle |
| several teams deploying on separate schedules on shared infrastructure | one team, deploying a few times a week |
| the organisation already has a cluster and a platform team running it | you would run the cluster yourself with no one assigned to it |
| measured load that needs the number of running instances to scale with time of day | steady load that one machine size handles all day |

- Smaller options: one or two machines running containers with the existing pipeline, or a managed
  container service run by a provider.
- Reasons that do not count: "for the future", "it's the standard", "for the CV" (`AI-04`,
  `ARCH-11`).
- If you decide not yet, record in an ADR the signals that would reopen the question, and still do
  step 1. The app contract helps on every platform and makes a future move a manifest-only job.

---

## Process — eight steps

### 1. The contract the app must meet first

Kubernetes can only manage apps that meet this contract. If the app does not pass, fix the app; do
not paper over it with manifests.

```
□ config comes from the environment or mounted files; one image works in every environment      SHIP-14 CFG-02
□ config is validated at startup; a bad value exits immediately with a message saying what is wrong   CFG-07
□ structured logs go to stdout; nothing writes log files inside the container                  OBS-10 OBS-04
□ no state kept in its own memory or disk that other Pods need (sessions, uploads, job queues)
□ on TERM: stop taking new work, finish work in flight, exit by itself within the grace period
□ honest health checks that separate "finished starting?", "still alive?" and "ready for work?"   OBS-09
□ work cut off midway and re-run gives the same result                                         TXN-06 JOB-05
□ two versions can run side by side during a rollout                                           SHIP-07
```

The last item follows from the Deployment's default rollout, which replaces Pods a portion at a
time. During that window old and new versions read and write the same database, so schema changes
use expand-contract per `data-migration`.

### 2. Manifest basics

Long-running workloads use a Deployment or StatefulSet. A bare Pod is not recreated when its node
dies.

| Setting | How to set it | If unset |
|---|---|---|
| `resources.requests` | CPU and memory from values measured in real runs; the scheduler uses them to pick a node | the Pod is BestEffort, evicted first when a node runs short |
| `resources.limits.memory` | always set; this file's default is equal to the request | a leaking app eats the node's memory until other workloads are evicted |
| `resources.limits.cpu` | choose knowing the effect: exceeding it throttles, it does not kill. The official security docs recommend it for sensitive workloads | (optional) |
| `startupProbe` | for slow-starting apps; the other two probes wait until this passes | the app is restarted before it finishes starting |
| `livenessProbe` | checks only the process itself, not the database or other systems | if coupled: one slow downstream and kubelet restarts every Pod at once. The official docs warn that a misconfigured liveness probe can cause cascading failure |
| `readinessProbe` | answers "can it take work now?"; failing removes the Pod from the Service's endpoints without restarting it | requests go to Pods that are not ready |
| `replicas` | two or more for workloads that must not go down | one drained node and the service is gone |
| PodDisruptionBudget | limits how many Pods a voluntary disruption (e.g. draining a node for upgrade) may take down at once | a cluster upgrade can take down every Pod at once |
| `strategy` | default is RollingUpdate with `maxSurge` and `maxUnavailable` at 25% each | (the default is fine) |
| `terminationGracePeriodSeconds` | longer than the longest measured in-flight work, plus `preStop` time if any. Default 30 seconds | work running longer than 30 seconds is cut off |
| image | reference by sha256 digest, or at least a tag that is never overwritten. Do not use `latest` | you cannot tell which version runs, and cannot roll back to the previous one (`SHIP-15`, `SHIP-04`) |
| labels | the set `app.kubernetes.io/name` `instance` `version` `component` `part-of` `managed-by` | tools and people cannot select resources |
| `automountServiceAccountToken` | `false` if the app does not call the Kubernetes API | every Pod carries a token it does not use |
| `securityContext` | the Restricted level, as in the example below | containers run as root and can gain privileges |

A PodDisruptionBudget only guards against voluntary disruptions. It cannot stop a node dying on its
own, but such losses still count against the budget.

A Pod where every container sets requests equal to limits for both CPU and memory is Guaranteed,
evicted last. Partly set is Burstable; nothing set is BestEffort.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: goods-receipt-api
  labels:
    app.kubernetes.io/name: goods-receipt-api
    app.kubernetes.io/part-of: wms
    app.kubernetes.io/managed-by: kustomize
spec:
  replicas: 2
  selector:
    matchLabels:
      app.kubernetes.io/name: goods-receipt-api
  template:
    metadata:
      labels:
        app.kubernetes.io/name: goods-receipt-api
        app.kubernetes.io/part-of: wms
    spec:
      automountServiceAccountToken: false
      terminationGracePeriodSeconds: 45        # longer than the longest measured in-flight work
      securityContext:
        runAsNonRoot: true
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: api
          image: registry.example.com/wms/goods-receipt-api@sha256:<digest>
          ports:
            - name: http
              containerPort: 8080
          resources:
            requests: { cpu: 250m, memory: 512Mi }   # from measurement, not copied
            limits:   { memory: 512Mi }
          startupProbe:
            httpGet: { path: /health/started, port: http }
            periodSeconds: 5
            failureThreshold: 24
          livenessProbe:
            httpGet: { path: /health/live, port: http }
          readinessProbe:
            httpGet: { path: /health/ready, port: http }
          securityContext:
            allowPrivilegeEscalation: false
            capabilities:
              drop: ["ALL"]
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: goods-receipt-api
spec:
  maxUnavailable: 1
  selector:
    matchLabels:
      app.kubernetes.io/name: goods-receipt-api
```

The numbers in the example are placeholders; each must come from measuring the real system. The
author has not tried this example on a real cluster. `readOnlyRootFilesystem` is not part of any
Pod Security Standards level; add it as an extra layer when the app does not write to its own disk.

**Pod shutdown order**, per the Pod Termination page of the official docs:

1. The Pod is deleted and the grace period starts. Default 30 seconds.
2. For containers with a `preStop` hook, kubelet runs the hook first, and the hook must finish
   before TERM is sent. The grace period starts before the hook runs, so the hook's time comes out
   of it. If the hook has not finished when the period ends, kubelet grants a one-time 2-second
   extension.
3. kubelet sends TERM to process 1 of every container. Containers may receive it at different times
   and in no set order.
4. At the same time as kubelet starts shutting down, the control plane evaluates removing the Pod
   from the Service's EndpointSlice. A terminating endpoint is not removed immediately, but its
   `ready` is always `false`, so load balancers stop sending it normal traffic. `serving` says
   whether it can still actually take requests, for draining connections.
5. Containers still running when the grace period ends get KILL.

Steps 2 to 4 happen in parallel, so new requests can still reach the Pod briefly after TERM. The
app must keep serving them to completion, per the TERM item in step 1. If measurement still shows
requests failing during rollout, add a delay in `preStop` and lengthen
`terminationGracePeriodSeconds` to cover it. The delay is the author's suggestion; the docs read do
not set a number.

**Autoscaling and spreading**

- HorizontalPodAutoscaler computes the desired count as current replicas × measured value ÷ target
  value, rounded up, checked every 15 seconds by default. It does nothing when the ratio is within
  0.1 of 1, and waits 5 minutes before scaling down.
- A CPU percentage target is based on `resources.requests`. A container with no request leaves that
  Pod's figure undefined, and the autoscaler takes no action on it.
- When you enable a HorizontalPodAutoscaler, remove `spec.replicas` from the manifest; otherwise
  every apply pulls the Pod count back to the file's value. The docs warn that removing it can drop
  the Pod count once, because `replicas` defaults to 1, and give a way to remove it that avoids
  this.
- Spread across nodes or zones with `topologySpreadConstraints`, which has `maxSkew`,
  `topologyKey` and `whenUnsatisfiable`. The latter defaults to `DoNotSchedule`; the other value is
  `ScheduleAnyway`. The docs state there is no guarantee the constraint still holds after Pods are
  removed, so scaling down can leave the spread skewed.

**Run-to-completion workloads**

- Job: `restartPolicy` may only be `Never` or `OnFailure` · `backoffLimit` defaults to 6 ·
  `activeDeadlineSeconds` takes precedence over `backoffLimit` · the docs recommend setting
  `ttlSecondsAfterFinished` so finished Jobs are cleaned up.
- A CronJob creates a Job about once per schedule. The docs state that in some situations it creates
  two or none, so the work must be safe to re-run per the contract in step 1.
- `concurrencyPolicy` is `Allow` (the default), `Forbid` or `Replace`. Work that must not overlap
  has to set it.
- Set the time zone in `.spec.timeZone`. If unset, the schedule is interpreted in
  kube-controller-manager's time zone. `TZ` or `CRON_TZ` inside the schedule is not supported.
- After more than 100 missed schedules the controller logs a warning and starts only the most
  recent one; earlier ones are not run retroactively.
- History kept by default: 3 successful Jobs and 1 failed Job.

### 3. Config and secrets

- Non-secret values go in a ConfigMap, secret values in a Secret. Do not mix them up.
- Secrets are stored base64-encoded and unencrypted in etcd by default. The cluster needs
  encryption at rest enabled, and limits on who can read Secrets.
- Secret manifests with real values stay out of the repo (`SEC-02`). The official docs recommend an
  external secret store, connected through the Secrets Store CSI driver or the platform team's
  tooling.
- Do not print config containing secrets at startup (`CFG-06`).
- After a config change, know when running Pods pick up the new value. The verifiable way is to
  make a config change a new rollout through the pipeline, like code.

### 4. Networking

- Pods talk through a Service that selects Pods by label. Do not bind to Pod IPs (`CFG-03`).
- Ingress from outside the cluster: Gateway API (GatewayClass, Gateway, HTTPRoute), which the
  official docs call the successor to Ingress. Clusters already on Ingress keep what they have.
- By default every Pod accepts connections from anywhere. Give every namespace a deny-all
  NetworkPolicy first, then open only the paths needed.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-ingress
spec:
  podSelector: {}
  policyTypes: ["Ingress"]
```

- NetworkPolicy only takes effect when the cluster's network plugin supports it. Without support the
  object is accepted and blocks nothing. Test that paths that should be closed really are closed
  (`AI-19`).
- Admin pages and health endpoints are not exposed outside (`SEC-16`).

### 5. Stateful workloads

- Business databases: this file's default is a managed database service, or the existing database
  server outside the cluster. Running a database in the cluster needs someone who can actually
  restore it and has rehearsed doing so.
- User uploads go to external object storage, not the Pod's disk.
- Stateful workloads that really must run in the cluster use a StatefulSet, and you must be able to
  say where the backup is and when it was last restored (`SHIP-06`).
- A StatefulSet needs a headless Service that the team creates. Pods are created in order from 0
  and shut down in reverse order. Deleting a StatefulSet does not guarantee shutdown order; the docs
  say to scale to 0 before deleting.
- StatefulSet volumes are not deleted when the Pod or StatefulSet is deleted; you delete them
  yourself. This is tunable with `persistentVolumeClaimRetentionPolicy`, which has `whenDeleted`
  and `whenScaled`.
- Dynamically provisioned volumes take the reclaim policy from the StorageClass, which defaults to
  `Delete`, so deleting a PersistentVolumeClaim deletes the underlying storage too. For data that
  must not be lost, use a StorageClass set to `Retain`. The `Recycle` policy is deprecated.
- Volume access modes are `ReadWriteOnce`, `ReadOnlyMany`, `ReadWriteMany` and `ReadWriteOncePod`.
  Choose by how many nodes and Pods must write at once.

### 6. Deploy and roll back

The deployment sequence belongs to `delivery`. Only the Kubernetes-specific parts are here.

```
□ manifests are in the repo before they are applied, and the pipeline is the only thing that applies
□ diff before apply with  kubectl diff -f <file>  exit 0 = no difference, 1 = differences, >1 = the command failed
□ have the API server validate without persisting:  kubectl apply --dry-run=server -f <file>
□ separate environments by namespace or cluster, and the same image moves through every environment     SHIP-14 SHIP-11
□ wait for the result with  kubectl rollout status deployment/<name>  it exits non-zero when the timeout passes
□ smoke test passes after rollout, and a person or an alert watches the first period                 SHIP-13 SHIP-12
□ roll back with  kubectl rollout undo deployment/<name>  (pick a revision with --to-revision=N), rehearsed on staging   SHIP-04
□ after an emergency rollback, update the repo files to match what is running, immediately           SHIP-10
```

- A Deployment keeps revision history per `revisionHistoryLimit`, default 10.
- A pipeline that gates on `kubectl diff` must tell exit code 1 apart from codes above 1. Code 1
  means there is something to change, which is the normal result of a rollout.
- kubectl supports kustomization files since 1.14. View the rendered result with
  `kubectl kustomize <dir>` and apply with `kubectl apply -k <dir>`.
- `rollout undo` only rolls back Pods. Data a migration has changed does not roll back with it
  (`SHIP-17`).

### 7. Observability

- Logs go to stdout and are shipped off the node. When a Pod is replaced, its local logs are gone
  (`OBS-10`).
- Minimum metrics: container restart count, OOM kills, CPU throttling, ready versus desired Pods,
  and the app's own business metrics (`OBS-07`, `OBS-08`).
- A request trace ID flows through every service (`OBS-06`).
- A container that keeps restarting is a signal to investigate. Do not fix it by raising limits or
  lengthening probe timings until you know the cause (`AI-14`).

### 8. Cluster guardrails

This is the cluster operators' job. App teams need to know what exists, because these guardrails
reject manifests that are not fully set.

| Guardrail | How to set it |
|---|---|
| RBAC | least privilege; bind at namespace level before cluster level; no wildcards; do not hand out `cluster-admin` and do not add anyone to the `system:masters` group |
| Pod Security Admission | label the namespace `pod-security.kubernetes.io/<mode>: <level>`. Modes: `enforce`, `audit`, `warn`. Levels: Privileged, Baseline, Restricted |
| ResourceQuota and LimitRange | per-namespace quotas. With a CPU or memory quota in place, Pods without requests/limits may be rejected; a LimitRange can fill in defaults |
| deny-all NetworkPolicy | every namespace, per step 4 |
| Secret encryption at rest | enabled at cluster level, per step 3 |

The Restricted level requires `runAsNonRoot` · `allowPrivilegeEscalation: false` · dropping all
capabilities (only `NET_BIND_SERVICE` may be added back) · seccomp `RuntimeDefault` or `Localhost`.
The author's suggested start: enable `warn` and `audit` at Restricted first, fix manifests until
there are no warnings, then enable `enforce`.

---

## What the agent may do on its own

This table extends `delivery`'s table for Kubernetes. These are defaults: teams may adjust them,
but write the version in use into `AGENTS.md` and enforce it with RBAC. An explicit instruction from
the user overrides a cell for that task (see principal-engineer § Overrides).

| Does on its own | Needs human approval first | Does not do by default |
|---|---|---|
| write and edit manifests, charts, pipelines | apply to staging outside the pipeline | hold a production kubeconfig or token |
| validate manifests against schemas and team rules | any change that reaches production | `kubectl edit` `patch` `delete` `scale` directly on production |
| apply and try on a local cluster | add operators, CRDs or third-party charts (`AI-17`) | change things inside a running Pod |
| read status, logs and events in dev and staging with read-only access | change RBAC, NetworkPolicy, quotas | lower limits, disable probes or lower the Pod Security level to get a deploy through |
| propose requests/limits from measured figures | change production requests/limits | delete namespaces, PersistentVolumeClaims or Secrets |

---

## Not done or not verified

- **The manifests in this file have never been applied to a real cluster.** The machine used to
  write it had no kubectl and no local cluster. All that was checked is that the YAML parses and
  carries every setting in step 2's table. Before use, run `kubectl apply --dry-run=server` against
  your team's cluster.
- Facts added on 2026-12-08 were compared word for word with the Markdown source of the official
  docs on the `main` branch, which tracks the latest release. Clusters on older versions may differ;
  open the docs for your version.
- The docs read do not say how long a `preStop` delay should be. The value must come from measuring
  your own system.
- Helm has not been checked. This file does not choose between Helm and Kustomize; use what your
  platform team uses.
- HorizontalPodAutoscaler details for metrics other than CPU and memory, and node autoscaling, are
  outside the verified set.

---

## Scale to size

| Situation | Minimum |
|---|---|
| not using Kubernetes | step 0 and step 1 |
| trying on a local or dev cluster | steps 1, 2, and manifests in the repo |
| deploying to a cluster a platform team runs | steps 1 to 7, and knowing how step 8's guardrails are set |
| running the cluster yourself | all eight steps, and someone responsible for cluster upgrades |

---

## Output

```
need it?:        <yes, because <evidence>>   or   <not yet · signals that would reopen it>
app contract:    <N of 8 passed> · not yet passing: <list>
manifest:        <file> · requests/limits from <which measurement> · QoS <class>
probes:          startup <yes/no> · liveness checks <what> · readiness checks <what>
security:        Pod Security <level + mode> · NetworkPolicy <present + tested to block / not tested>
rollback:        <command> · rehearsed on <date> → <result>
tried on:        <local cluster | dev | staging | not tried>
items checked against the real version's docs: <list>
```

---

## Related

| Topic | See |
|---|---|
| whether you need Kubernetes, compared with other kinds of complexity | `system-design` evidence table |
| deployment order, approval and runbooks | `delivery` |
| identity, secrets and supply chain beyond cluster guardrails | `security` |
| changing schema while two versions run side by side | `data-migration` |
| evidence that what you set actually works | `proof` |
| links to the official docs used for checking | [`docs/industry-practices.md`](../../docs/industry-practices.md) |
