# 需求文档：Tabbit × dsh 双 Agent 闭环通路测试

## 1. 目标
以一个最小化、零外部依赖、可量化的本地服务作为载体，完整走通以下端到端闭环，用于验证 Tabbit（决策层）与 dsh（本地执行层，Ornith-35B 驱动）之间的协同通路：

> 需求 → Tabbit 产出方案/代码/task → dsh 构建/测试/部署/采集/上报/push → Tabbit 读反馈并针对未达标项改进 → dsh 复测达标

## 2. 载体选择与边界
- **载体名称**：`loop-ping`（极简本地 HTTP 健康检查与状态看板服务）
- **运行环境**：本机 macOS（仅监听 `127.0.0.1`，不对外暴露，不操作敏感数据）
- **技术约束**：尽量使用 Python 3 标准库实现（零第三方依赖），避免环境安装干扰通路验证；若本机缺少运行环境需在报告中如实上报。
- **数据边界**：不连接生产数据库，不外发数据，不修改系统全局配置。

## 3. 核心功能需求（故意设计一个“首轮可控未达标点”用于验证闭环改进）
1. 提供本地 HTTP 服务（默认端口 `18765`）：
   - `GET /health`：返回 JSON `{ "status": "ok", "version": "...", "round": ... }`，HTTP 200。
   - `GET /metrics`：返回基础运行信息（如进程 PID、启动时间、请求计数）。
   - `GET /echo?msg=xxx`：回显请求参数（用于验证接口参数解析）。
2. 提供一套自动化单元测试（覆盖 `/health`、`/metrics`、`/echo` 及异常输入）。
3. 提供一键启动/停止/状态检查脚本，方便 dsh 以非交互方式部署并保持后台运行、输出日志到本目录可控位置。

## 4. 闭环测试设计说明
为了真正验证“Tabbit 读到未达标反馈后能精准改代码、再由 dsh 验证通过”的闭环能力（而不只是单程跑通）：
- **Round 1（首版故意留一个明确且无害的待改进项）**：首版 `/health` 接口将缺少验收要求中的 `uptime_s` 字段（或某项性能/字段未满足全部验收条件），从而让 dsh 在 `round-1.json` 中如实测出 `pass: false`。
- **Round 2（闭环验证轮）**：由 Tabbit（妙招 B）读取 `reports/latest.json` 后识别出该未达标项，补全代码并下发 `inbox/task-2.md`，dsh 重新部署并测试后使全部验收项转为 `pass: true`。

## 5. 期望效果
- 两个 Agent 严格遵守读写分区：Tabbit 不改 `reports/`，dsh 不改 `docs/`、`src/`、`inbox/`、`CHANGELOG.md`、`LOOP-STATE.md`。
- dsh 每次生成合法 JSON 报告并成功 `git push` 到 GitHub（`denvixu-ai/Tabbit-DSH`）。
- 全程产生清晰可追溯的 `CHANGELOG.md`、`LOOP-STATE.md`、`reports/round-*.json` 和 GitHub 提交记录。
