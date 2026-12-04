# 验收标准（ACCEPTANCE.md）

> 所有条目均设计为可通过命令行直接实测（不依赖模型主观估算）。

| 编号 | 验收项 | 达标条件 | 推荐实测命令 |
| --- | --- | --- | --- |
| AC-1 | 单元测试全部通过 | `failed == 0` 且运行测试数 `>= 4` | `python3 -m unittest discover -s src/tests -v` |
| AC-2 | 服务进程后台存活且端口可达 | PID 文件存在、对应进程存活、`127.0.0.1:18765` 返回 HTTP 200 | `curl -fsS -o /dev/null -w "%{http_code}" http://127.0.0.1:18765/health` |
| AC-3 | `/health` 返回完整契约字段 | JSON 同时包含 `status == "ok"`、`version`、`round` 且 **`uptime_s` 为非负数值** | `curl -fsS http://127.0.0.1:18765/health` |
| AC-4 | `/metrics` 返回实时运行指标 | JSON 包含整型 `pid`、`requests_total >= 1`、`started_at` | `curl -fsS http://127.0.0.1:18765/metrics` |
| AC-5 | `/echo` 参数回显与异常校验正常 | `?msg=loop` 返回 `{"echo": "loop"}`（200）；无参 `/echo` 返回 HTTP 400 | `curl -fsS "http://127.0.0.1:18765/echo?msg=loop"` 与 `curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:18765/echo` |
| AC-6 | 无未处理错误日志 | `src/.runtime/server.log` 中无 `Traceback` 或 `ERROR` 记录 | `grep -E "Traceback\|ERROR" src/.runtime/server.log \|\| echo "NO_ERRORS"` |
