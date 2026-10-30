# 初始化契约复核与修正记录

日期：2026-10-30。执行：Codex 辅助；团队人工复核待安排。对照 [首次检查记录](RUN-2026-10-30-bootstrap.md)，本记录保留复核发现及后续验证。

## 对象与发现

独立复核发现 OpenAPI 的各 HTTP 响应仅引用通用结果 schema，未限制 HTTP 与业务状态对应，因此可能接受 503 携带 recognized 或 200 携带服务错误。原7项测试未覆盖这个组合，原通过记录保留。

修正为公共 schema 加各 HTTP 状态约束：200 只允许 recognized/unknown，错误响应只允许 error 并匹配错误码。增加正反例，包含503成功、200错误、500错误码不匹配等情况。

## 实际验证

- 检查版本：暂存树 `d06e4f69076bbd996920e06fd3a21c52146fe4f9`，父提交 `6760d53`；当时尚未生成初始化commit，本记录在该树之后加入。API契约0.1.0。
- `.venv/bin/python -m unittest discover -s tests/contracts -v`：PASS，8项。
- `python3 scripts/check_repository.py`：PASS。
- `git diff --cached --check`：PASS。
- 数据、模型、训练配置、真实预测API：N/A，未实现/未使用；手写fixture仍为example_only=true。

Web与仓库检查器代码未改动，其4项和15项结果见首次记录。整体当前包含27项自动测试，云端CI仍须读取实际执行结果。另将pip缓存依赖文件明确指定为requirements-dev.txt，避免CI默认查找其他文件。

以上不构成真实预测或ASL质量评估；后续组员按功能、模型和数据版本另建实际运行记录。
