# WEC runtime isolation: security architecture decision (issue #273)

Status: **segregated implementation candidate; not operationally homologated**. The frozen scientific workflow `.github/workflows/wec-baseline.yml` remains untouched.

## Baseline and change-control boundary

The #191 WEC 3.3.0 / Node 20 / protocol 0.1.0 baseline with its 12-target CSV and pinned distribution SHA-256 is historical scientific material. It ran Chromium with `--no-sandbox` in GitHub-hosted Ubuntu, including the secondary report Chromium. That is **not** native browser sandboxing. Neither the observed results nor their restricted encrypted artifacts are modified here.

The current branch adds an **opt-in** security candidate under `scripts/security/` and a network-free CI regression. It does not alter collection, detection, retry, output fields, or measurement semantics. A future instrument use under this new runtime is a **new environment condition**, not a replacement for #191; record a versioned execution manifest, protocol deviation and before/after comparison before treating it as scientifically equivalent.

## Chosen boundary: dedicated disposable VM, not privileged Docker on GitHub-hosted runners

Use one freshly provisioned VM per run (or per short bounded batch), based on a verified immutable OS image, with a non-root WEC account, no cloud instance role or access tokens, no runner credentials available to Chromium, no host volumes or container-control sockets, and a distinct read-only software image. Provision Chromium from the pinned WEC 3.3.0 distribution and keep the same Chrome for Testing binary for all Puppeteer launches. Never use `--no-sandbox`, `--disable-setuid-sandbox`, `--no-zygote` or `--single-process`.

A VM is an isolation boundary from the GitHub-hosted host, **not** evidence that Chromium's native sandbox is enabled. The VM kernel must permit Chromium's non-privileged user namespace creation; AppArmor/seccomp policy must permit the required namespace setup without disabling process confinement. Reject on any sandbox initialization error. Do not grant Docker `SYS_ADMIN`, `--privileged`, `seccomp=unconfined`, or `apparmor=unconfined` to work around failures.

For the candidate, `scripts/security/wec-chromium-guard.sh` is the `PUPPETEER_EXECUTABLE_PATH` for **both** WEC Chromium launches. Set `WEC_CHROMIUM_BINARY` to the absolute executable obtained with WEC's own Puppeteer `executablePath()`. The guard refuses unsafe command-line options and root execution but does not itself establish sandboxing.

`scripts/security/wec-verify-sandbox.mjs` starts that same pinned Chromium through WEC's Puppeteer and fails closed unless `chrome://sandbox` reports Namespace and Seccomp-BPF enabled, and `/proc` confirms every renderer process belonging to the probe browser has Seccomp mode 2, NoNewPrivs 1, and a distinct user namespace. The unsandboxed Chromium *browser parent* process is not expected to have the renderer seccomp filter; its containment comes from the dedicated VM. A successful launch or WEC output file alone is insufficient. Its report contains versions and Boolean checks; it must be saved in the restricted run manifest. Repeat the check after runtime changes and after any browser binary change. Do not infer safety for historic executions.

## Network policy

The hypervisor/VPC firewall is authoritative and **must be configured and verified independently** of the guest by the infrastructure operator, blocking non-public destinations including RFC1918, loopback, link-local, IPv4 metadata (169.254.169.254), carrier-grade NAT, IPv6 ULA/link-local, multicast and reserved. There must be no unfiltered second NIC, host-network access, proxy bypass or route to private services. In addition, the VM guest applies a default-deny kernel `nftables` outbound policy using `scripts/security/wec-vm-egress.sh <public-resolver-ipv4>` before normal collection. Only DNS to the approved public IPv4 resolver and HTTP(S) to routable public IPv4 addresses is accepted; the VM must configure its system resolver to that public DNS address rather than a loopback stub, and Azure infrastructure endpoint 168.63.129.16 is explicitly denied; IPv6 is intentionally blocked pending an explicit public-IPv6 policy. This is an **environment deviation**, potentially changing accessibility of IPv6-only sites; it must be disclosed. HTTP/HTTPS allowlisting does not neutralize browser bugs; sandbox and VM boundaries remain necessary.

No ordinary live WEC target may use localhost, RFC1918, link-local or metadata addresses. The offline synthetic fixture uses loopback only *before* enabling the production default-deny policy and is not a thirteenth study target. Real-world network protection must be tested from the guest with deterministic synthetic blocked-address cases, firewall packet counters/logs and DNS-rebinding/redirect tests in an isolated lab network. An application-layer validation or a DNS lookup on its own is not a substitute for packet-level egress restriction.

## TLS, resources, artifacts and teardown

Keep TLS certificate and hostname validation enabled. Preserve `--json --no-pdf` and other WEC flags unless an explicitly versioned amendment changes them. Apply cgroup-v2 CPU/memory/PID limits, a per-target timeout and per-run deadline, tmpfs-only temporary profile directories, disabled swap or encrypted ephemeral swap, read-only image, no persisted shared browser state, and a per-run disk quota. Collect output to a restricted directory owned by the unprivileged user; seal with the existing authenticated `wec-baseline-seal.php` implementation **before** any upload; no plaintext GitHub Actions artifact. Keep the encryption key outside the browser VM where possible, encrypt in an isolated trusted post-processing step, and delete VM/ephemeral disks and network identities at job completion. Verify the actual volume disposal; do not claim `rm` alone securely erases SSD/VM snapshots.

## Homologation gates — ALL required before a live WEC job

1. Dedicated ephemeral VM/image provenance and immutable runner template recorded; no sensitive secrets in browser environment, mounts, or logs.
2. Independent hypervisor/VPC egress deny tested; guest `nftables` policy installed and inspected; denial of direct, redirected, DNS-rebound, IPv4 metadata and IPv6 private destinations demonstrated.
3. Chrome sandbox verifier passes against the WEC-pinned binary; wrapper intercepts both collection and report launches; negative controls with `--no-sandbox` reliably fail.
4. CPU, memory, PID, wall-clock, storage, TLS, artifact sealing, and VM destruction verified with captured non-sensitive evidence.
5. Synthetic WEC invocation (including its secondary browser launch) succeeds without network access to a real site. Only then an explicitly approved, separately versioned candidate collection may occur.
6. Record SHA-256 of WEC distribution, binary versions/flags, OS/kernel, AppArmor/seccomp policy, firewall, image, tools, exact configuration, deviations and output-schema comparison versus #191. Any change to observational semantics requires a protocol amendment.

**Current evidence**: only static/synthetic guard tests can run on ordinary GitHub CI. There is no assertion here that an ephemeral VM or independently enforced egress has been provisioned or successfully validated. #273 must remain open until those operational gates are demonstrated; a green unit-test CI is not a security attestation.


### Segregated qualification workflow

`.github/workflows/wec-security-qualification.yml` is a manually dispatched,
synthetic-only qualification on an operator-provisioned ephemeral self-hosted
VM label `wec-secure-ephemeral`. It checks a root-owned hypervisor-policy
attestation, installs the exact pinned WEC archive, exercises both guarded
browser launches with a synthetic loopback fixture and only **afterward**
requires a root-owned, image-provisioned `/usr/local/sbin/wec-vm-egress`
to install default-deny guest egress. Operator must install a reviewed
copy of the versioned `scripts/security/wec-vm-egress.sh` there, not grant
passwordless sudo to any script from the writable Actions checkout, and
provide the root-owned `/run/wec273/resolver-ipv4`. Root-owned attestation
is an auditable operator claim, not a substitute for external packet tests.

The qualification does not visit live targets, upload raw WEC results,
or authorize a later `phase=execute`. For live targets, use a *different*
credential-free worker VM that does not host the GitHub Actions runner.
The standard GitHub Actions runner carries workflow credentials and must
never serve as a credential-free live-web browser environment.


## Ancillary security dependency patch discovered in PR CI

The PR CI on 2026-12-01 exposed four advisories on pinned
`symfony/http-client` v8.1.11 (including redirect credential handling,
`NoPrivateNetworkHttpClient` option inheritance and proxy-origin concerns).
The lockfile was updated **only** to patched v8.1.12, without changing
`composer.json` or the WEC 3.3.0 distribution. This is a security patch
to the *Privacy Evidence* runtime; any future reproduction using the updated
commit has a different Composer lock hash than prior #191 runs and must
record that deviation explicitly. It does not retroactively affect archived
results, is not evidence that historical WEC Chromium was sandboxed, and
cannot be treated as a strict environment-equivalent replay.
