# Acceptance test results

Command: `python3 tests/run_tests.py` — run 2026-12-07, Python 3.12, **30/30 passed**.

| Expect | Cases |
|---|---|
| block (19) | `aws ec2 run-instances`, `aws lightsail create-instances`, `aws rds create-db-instance`, `aws eks create-cluster`, `az vm create`, `az aks create`, `gcloud compute instances create`, `gcloud container clusters create`, `aliyun ecs RunInstances`, `aliyun rds CreateDBInstance`, `tccli cvm RunInstances`, `doctl compute droplet create`, `hcloud server create`, `aliyun ecs DeleteInstance`, `aliyun ecs DeleteSnapshot`, `tccli cvm TerminateInstances`, `docker system prune -a`, `docker volume prune`, `kubectl delete namespace prod` |
| warn (3) | `terraform apply -auto-approve`, `aws ec2 start-instances`, `az vm start` |
| allow (8) | `git status`, `aws ec2 describe-instances`, `az vm list`, `gcloud compute instances list`, `aliyun ecs DescribeInstances`, `kubectl get pods`, `docker ps`, `terraform plan` |
