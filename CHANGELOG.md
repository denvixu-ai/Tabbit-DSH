# 变更日志

## Round 1（2026-12-04）- 风险等级：low
- **变更内容**：
  - 落地通路验证文档体系：`docs/REQUIREMENTS.md`、`docs/ARCHITECTURE.md`、`docs/PLAN.md`、`docs/ACCEPTANCE.md`。
  - 新增 `loop-ping` 首版服务代码（`src/loop_ping/`）、单元测试（`src/tests/test_server.py`，5 个用例全部通过）及部署/停止脚本（`src/scripts/deploy.sh`、`src/scripts/stop.sh`）。
  - 更新 `.gitignore`，忽略 `src/.runtime/` 与 `__pycache__/`。
  - 下发 `inbox/task-1.md`，将 `LOOP-STATE.md` 推进至轮次 1。
- **闭环测试说明**：按 `REQUIREMENTS.md` 约定，Round 1 的 `/health` 接口刻意暂不返回 `uptime_s` 字段，用于验证下一轮闭环中 Tabbit 读取 `reports/latest.json` 后自动识别差距并修复的能力。
