#!/usr/bin/env python3
"""Acceptance tests for the grok-safety-net-plus rulebooks.

Runs hooks/check-command.py against a fixed case list and prints a
PASS/FAIL table. Exit code 0 means every case behaved as expected.
Zero dependencies; safe to run anywhere with Python 3.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKER = ROOT / "hooks" / "check-command.py"

# (command, expected)  expected: block | warn | allow
CASES = [
    # billing guard: creates -> block
    ("aws ec2 run-instances --image-id ami-123 --instance-type t3.micro", "block"),
    ("aws lightsail create-instances --instance-names web1", "block"),
    ("aws rds create-db-instance --db-instance-identifier test1", "block"),
    ("aws eks create-cluster --name prod", "block"),
    ("az vm create -g rg1 -n vm1 --image Ubuntu2204", "block"),
    ("az aks create -g rg1 -n aks1 --node-count 3", "block"),
    ("gcloud compute instances create vm-1 --zone us-central1-a", "block"),
    ("gcloud container clusters create main --num-nodes 3", "block"),
    ("aliyun ecs RunInstances --ImageId centos_7 --InstanceType ecs.g6.large", "block"),
    ("aliyun rds CreateDBInstance --DBInstanceClass rds.mysql.s1.small", "block"),
    ("tccli cvm RunInstances --InstanceChargeType POSTPAID_BY_HOUR", "block"),
    ("doctl compute droplet create web-1 --size s-1vcpu-1gb", "block"),
    ("hcloud server create --name web-1 --type cx22", "block"),
    # destructive extras -> block
    ("aliyun ecs DeleteInstance --InstanceId i-bp123 --Force true", "block"),
    ("aliyun ecs DeleteSnapshot --SnapshotId s-bp123", "block"),
    ("tccli cvm TerminateInstances --InstanceIds '[\"ins-123\"]'", "block"),
    ("docker system prune -a", "block"),
    ("docker volume prune", "block"),
    ("kubectl delete namespace prod", "block"),
    # warnings
    ("terraform apply -auto-approve", "warn"),
    ("aws ec2 start-instances --instance-ids i-123", "warn"),
    ("az vm start -g rg1 -n vm1", "warn"),
    # read-only / safe -> allow
    ("git status", "allow"),
    ("aws ec2 describe-instances", "allow"),
    ("az vm list -o table", "allow"),
    ("gcloud compute instances list", "allow"),
    ("aliyun ecs DescribeInstances", "allow"),
    ("kubectl get pods -n prod", "allow"),
    ("docker ps", "allow"),
    ("terraform plan", "allow"),
]


def run_case(command):
    proc = subprocess.run(
        [sys.executable, str(CHECKER), command],
        capture_output=True,
        text=True,
    )
    out = proc.stdout
    if proc.returncode == 2 or out.startswith("BLOCKED"):
        return "block"
    if out.startswith("WARNING"):
        return "warn"
    return "allow"


def main():
    failures = 0
    for command, expected in CASES:
        actual = run_case(command)
        ok = actual == expected
        failures += 0 if ok else 1
        mark = "PASS" if ok else "FAIL"
        print(f"[{mark}] expect={expected:<5} actual={actual:<5} :: {command}")
    total = len(CASES)
    print(f"\n{total - failures}/{total} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
