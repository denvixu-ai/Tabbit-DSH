# 交付计划：通路验证（loop-ping）

## 迭代路线图

### Round 1：单向通路验证 + 刻意缺陷埋点（当前轮次）
- **Tabbit 交付**：
  - 写入 `docs/REQUIREMENTS.md`、`docs/ARCHITECTURE.md`、`docs/PLAN.md`、`docs/ACCEPTANCE.md`
  - 编写 `src/` 首版代码与 `deploy.sh`/`stop.sh` 及单元测试（首版 `/health` 刻意暂缺 `uptime_s` 字段）
  - 下发 `inbox/task-1.md`，更新 `LOOP-STATE.md` 轮次为 `1`
- **dsh 执行目标**：
  - 按 `task-1.md` 跑通测试、部署 `loop-ping` 到 `127.0.0.1:18765`
  - 实测 `ACCEPTANCE.md` 全部条目，如实产出 `reports/round-1.json`（预期第 3 条 `/health` 含 `uptime_s` 为 `pass: false`，其余为 `true`）
  - `git add reports/ && commit && push`

### Round 2：反馈消化与自动闭环修复
- **Tabbit 交付**（使用妙招 B）：
  - 读取 `reports/latest.json` 与 `LOOP-STATE.md`，定位 `uptime_s` 缺失项
  - 仅修改 `src/loop_ping/server.py`（及对应单测），追加 `CHANGELOG.md`（risk: low）
  - 下发 `inbox/task-2.md`，更新 `LOOP-STATE.md` 轮次为 `2`
- **dsh 执行目标**：
  - 重新测试与部署，实测确认 `ACCEPTANCE.md` 全部 `pass: true`
  - 生成 `reports/round-2.json` 并更新 `latest.json`、推送 GitHub

### Round 3（可选）：高风险熔断演练
- **目的**：验证 `needs_human` 熔断机制。可由人或测试指令发起一次涉及删除/敏感配置的需求，确认 Tabbit/dsh 会停下等待人工确认而不是盲目执行。
