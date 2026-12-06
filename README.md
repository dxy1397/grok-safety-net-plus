# grok-safety-net-plus

**A companion pack for Grok Build: it guards the one dimension other safety nets don't — money.**

[CC Safety Net](https://github.com/kenryu42/cc-safety-net) (MIT, not affiliated) already stops an agent from destroying your work: `git reset --hard`, `rm -rf` on the wrong target, reads of `.env` and SSH keys — and it already supports Grok Build natively. What it does not cover is the command that *succeeds* and quietly starts billing you:

- `aws ec2 run-instances` on a $200 trial-credit account
- `az vm create` against an expiring Azure sign-up credit
- `aliyun ecs RunInstances` / `tccli cvm RunInstances` on a pay-as-you-go account

This package adds that missing layer, plus destructive-command extras for the Chinese cloud CLIs and container tooling. Everything here is original work: two JSON rulebooks, a zero-dependency checker, tests, and a Chinese guide skill. No upstream code is vendored or modified.

## What's inside

| Piece | What it does |
|---|---|
| `rulebooks/cloud-billing-guard.json` | 21 rules. **Blocks** create commands that bill immediately (EC2 / Lightsail / RDS / EKS, Azure VM / AKS / SQL, GCE / GKE / Cloud SQL, Alibaba Cloud ECS / RDS / ACK, Tencent Cloud CVM / CDB, DigitalOcean / Linode / Hetzner). **Warns** on `terraform apply` / `pulumi up` / `cdk deploy` and on starting a stopped instance (billing resumes). |
| `rulebooks/cn-cloud-extras.json` | 10 rules. Blocks irreversible deletes on Alibaba Cloud / Tencent Cloud (`DeleteInstance`, `DeleteDisk`, `DeleteSnapshot`, `TerminateInstances`, …) and container foot-guns (`docker system prune -a`, `docker volume prune`, `kubectl delete namespace/pv`). |
| `hooks/check-command.py` | Zero-dependency Python checker. Takes a command as an argument or hook-style JSON on stdin; exit code 2 = blocked, with a bilingual reason and a safer alternative printed every time. |
| `hooks/hooks.json` | PreToolUse hook wiring for plugin hosts. |
| `skills/safety-net-guide/SKILL.md` | A Chinese-language skill: when a command is blocked, explain why in Chinese, offer the safer path (inventory first / dry-run first / snapshot first), and never silently bypass. |
| `tests/run_tests.py` | 30 acceptance cases — **30/30 passing** (see `tests/RESULTS.md`). |

## Why trial-credit accounts specifically

This was written by someone who runs agents against an AWS account holding $200 of expiring credits and an Azure trial with a $200 sign-up credit. On accounts like that, the dangerous command is rarely `rm -rf` — it is a well-formed, *successful* create call that nobody notices until the credit is gone. A pre-execution hook is the right place to catch it: deterministic, local, no model call, no telemetry.

## Install

Grok Build plugin (local):

```bash
./install.sh          # copies this plugin into ~/.grok/plugins/grok-safety-net-plus
grok plugin validate ~/.grok/plugins/grok-safety-net-plus
```

Any agent host that reads the Agent Plugins standard can use the root `plugin.json` + `skills/` directly.

Try the checker without installing anything:

```bash
python3 hooks/check-command.py "az vm create -g rg1 -n vm1 --image Ubuntu2204"
# BLOCKED by grok-safety-net-plus [cloud-billing-guard:azure.vm.create] ...

python3 tests/run_tests.py   # 30/30 passed
```

## How it composes with CC Safety Net

| Risk | Covered by |
|---|---|
| Destructive git / filesystem commands, secret-file reads | CC Safety Net (upstream, install it separately — it supports Grok Build natively) |
| Commands that start billing the moment they succeed | **this package** |
| Irreversible deletes on Alibaba Cloud / Tencent Cloud CLIs, docker/k8s foot-guns | **this package** |

The rule sets do not overlap; you do not have to choose.

## Extending the rulebooks

Rules are plain JSON: a regex in `match`, an `action` (`block` / `warn`), a bilingual `reason_*`, and a `safer` alternative. Copy a rule, adjust, rerun the tests. Pull requests with new cloud CLIs are welcome.

## Attribution & license

Original code and rulebooks in this repository are MIT licensed (see `LICENSE`).
CC Safety Net is an independent MIT-licensed project by kenryu42; this package is a companion, not a fork — see `NOTICE.md`.
