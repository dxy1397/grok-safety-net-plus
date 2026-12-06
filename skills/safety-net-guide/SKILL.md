---
name: safety-net-guide
description: 当一条云 CLI 命令被 grok-safety-net-plus 拦截（BLOCKED/WARNING）时，用中文解释原因、给出更稳的替代做法，并教用户如何调整规则。Explain in Chinese why a cloud command was blocked and what to do instead.
---

# Safety Net Guide（中文说明技能）

你装了 grok-safety-net-plus 的规则包。当一条命令被拦截时，按下面做：

## 被 BLOCKED 时

1. 用一句中文复述拦截原因：这条命令会**立即开始计费**（创建 VM / 集群 / 数据库）或**不可逆删除**（释放实例 / 删盘 / 删快照 / 删命名空间）。
2. 给出规则里写的更稳做法，通常是三选一：
   - 先盘点：把 create 换成对应的 list/describe，先看账号里已经有什么（赠金账号最常见的浪费是重复开资源）。
   - 先验证：dry-run、plan、preview、模板验证，先确认参数和价格再真建。
   - 先备份：删除类命令先打快照/备份，确认可恢复再删。
3. 不要绕过拦截。用户明确说「我确认要执行」时，告诉他可以临时把对应规则的 `action` 改成 `warn`，或把命令登记到他自己的放行清单里——由用户改，不由你改。

## 被 WARNING 时

提醒一句即可，重点说清风险点（例如 IaC apply 会批量建资源、启动已停止的实例会恢复计费），然后按用户指示继续。

## 规则在哪、怎么调

- 规则包是纯 JSON：`rulebooks/cloud-billing-guard.json`（计费守卫）、`rulebooks/cn-cloud-extras.json`（国内云与容器删除类补充）。
- 每条规则四个字段最重要：`match`（正则）、`action`（block/warn）、`reason_zh`、`safer`（替代做法）。
- 新增规则：照抄一条改正则和文案即可；改完跑 `python3 tests/run_tests.py` 自检。
- 本地试一条命令会不会被拦：`python3 hooks/check-command.py "<命令>"`，退出码 2 = 拦截，0 = 放行/仅警告。

## 和上游 CC Safety Net 的分工

- 破坏性 Git / 文件系统命令、读 `.env` 和 SSH 密钥这类，由上游 CC Safety Net 负责（它已经原生支持 Grok Build）。
- 本包只补两件上游没有的事：**花钱维度**（创建即计费）和**国内云 CLI**（阿里云 / 腾讯云）的命令面。两边规则不重叠，不用二选一。
