# 架构方案：loop-ping（通路验证载体）

## 1. 总体定位
`loop-ping` 是一个专为验证 **Tabbit × dsh 协同流水线** 而设计的极简本地微服务。架构设计以“确定性高、可观测性强、零外部依赖、易启停、易回滚”为第一原则。

## 2. 目录与模块划分

```
src/
├── loop_ping/
│   ├── __init__.py
│   └── server.py        # 核心 HTTP 服务（基于 Python3 http.server + ThreadingHTTPServer）
├── tests/
│   └── test_server.py   # 自动化单元测试（基于 unittest + urllib.request，起临时端口测试）
└── scripts/
    ├── deploy.sh        # 停旧进程 → 启动新进程（后台）→ 写入 PID/日志 → 健康探测
    └── stop.sh          # 安全停止后台服务（仅依据本目录 PID 文件，不用 pkill 误杀）
```

运行期产生的 PID 与日志文件放在 `src/.runtime/`（若目录不存在由脚本创建），并需注意不污染 git 或与 `.gitignore` 配合。

## 3. 技术选型与理由

| 组件 | 选型 | 理由 |
| --- | --- | --- |
| 运行时与语言 | Python 3 标准库（`http.server`、`json`、`unittest`） | macOS 开发者环境通常自带 Python 3，零 `pip install` 依赖，排除包管理器网络/权限问题对通路测试的干扰 |
| 监听地址与端口 | `127.0.0.1:18765` | 仅本机回环访问，安全且避免防火墙弹窗；固定高端口避开常见冲突 |
| 进程管理 | `deploy.sh` + `src/.runtime/loop_ping.pid` | 后台 `nohup` 启动并将 stdout/stderr 重定向至 `src/.runtime/server.log`，便于 dsh 用 `ps`/`curl`/日志命令实测 |
| 协议交互 | HTTP + JSON | 最直观的接口与指标载体，dsh 可直接用 `curl` 实测并验证字段 |

## 4. 接口契约

- `GET /health` → `200 OK`
  - 验收目标格式：`{"status": "ok", "version": "0.1.0", "round": <int>, "uptime_s": <float>}`
  - *Round 1 刻意策略*：首版暂不返回 `uptime_s`（且 `version` 为 `"0.1.0-r1"`），用于触发 Round 1 的验收失败反馈，检验 Round 2 闭环修复链路。
- `GET /metrics` → `200 OK`
  - 返回：`{"pid": <int>, "requests_total": <int>, "started_at": "<ISO8601>"}`
- `GET /echo?msg=<str>` → `200 OK`
  - 返回：`{"echo": "<str>"}`；缺少 `msg` 参数时返回 `400 Bad Request` 与 `{"error": "missing msg"}`。
- 其他未定义路径 → `404 Not Found` 与 `{"error": "not found"}`。

## 5. 风险与应对
1. **macOS 无 `python3` 或版本过旧**：在 `deploy.sh` 显式检查 `command -v python3` 并输出清晰报错，供 dsh 写入 `blockers`。
2. **端口 18765 被占用**：`deploy.sh` 启动前先按 PID 文件停掉旧实例；若端口仍被非本服务进程占用则退出报错，不强杀未知进程。
3. **后台进程在 sandbox/subshell 中未正确脱离导致脚本卡死**：使用 `nohup python3 ... </dev/null >/path/to/log 2>&1 &` 并立即检查进程存活与 `/health` 响应（带短暂重试）。
4. **运行产物误入 git**：在 `.gitignore` 中确认包含 `src/.runtime/`（或由 `inbox/task` 提醒 dsh 仅 `git add reports/`，日常角色已限定只 `git add reports/`）。
