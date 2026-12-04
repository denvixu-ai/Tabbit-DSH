# task-1
轮次：1
对应代码：src/loop_ping（Round 1 首版代码，当前工作区尚未由 dsh 提交代码，请先按现存 src/ 运行并如实记录）

## 执行项（按序）
1. 构建检查：`python3 -m py_compile src/loop_ping/__init__.py src/loop_ping/server.py src/tests/test_server.py`
2. 测试：`python3 -m unittest discover -s src/tests -v`
3. 部署：`bash src/scripts/deploy.sh`（默认以 `LOOP_PING_ROUND=1` 监听 `127.0.0.1:18765`，后台运行并将 PID 与日志写入 `src/.runtime/`）

## 采集项
- 常规：进程存活（检查 `src/.runtime/loop_ping.pid` 与 `ps`）、端口响应（`127.0.0.1:18765`）、CPU/内存占用、日志错误签名（检查 `src/.runtime/server.log`）
- 本轮加测：严格对照 `docs/ACCEPTANCE.md` 中的 AC-1 至 AC-6 逐条用命令行实测并记录到 `acceptance_check` 数组：
  - AC-1：`python3 -m unittest discover -s src/tests -v`
  - AC-2：`curl -fsS -o /dev/null -w "%{http_code}" http://127.0.0.1:18765/health`
  - AC-3：`curl -fsS http://127.0.0.1:18765/health`（重点核验是否包含 `uptime_s` 且为非负数值；若缺失必须如实记为 `"pass": false`）
  - AC-4：`curl -fsS http://127.0.0.1:18765/metrics`
  - AC-5：`curl -fsS "http://127.0.0.1:18765/echo?msg=loop"` 与 `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:18765/echo`
  - AC-6：`grep -E "Traceback|ERROR" src/.runtime/server.log || echo "NO_ERRORS"`

## 边界
- 不允许的操作：不要修改 `docs/`、`src/`、`inbox/`、`CHANGELOG.md`、`LOOP-STATE.md`；不要自己动手去修补 `/health` 缺失的字段（如有缺失如实上报即可，下一轮由 Tabbit 修改）；不要修改系统全局配置或连接外网。
- 遇到 `python3` 缺失、端口被未知进程占用或部署超时：立即停止，把详细现象写入 `blockers`，将报告 `status` 置为 `blocked`。

## 报告回写要求
- 按 `reports/SCHEMA.json` 生成 `reports/round-1.json` 并复制为 `reports/latest.json`（纯 JSON，无 markdown 围栏）。
- 仅执行 `git add reports/ && git commit -m "report: round 1" && git push`（注意：不要 `git add` 其它目录，遵循你的写入权限规则）。
