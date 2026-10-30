# 仓库初始化检查记录

日期：2026-10-30。执行：Codex 辅助；团队人工复核待安排。本记录只说明仓库框架检查，不是API或识别评估。

## 版本与环境

- 检查对象：本地暂存树 `310f2eb748d9775a8a1c786ebb41564cab27796c`，父提交 `6760d53`；当时框架尚未生成新commit。该树含新代码、契约和模板，不含本记录及随后添加的项目计划导航。
- Node.js：本机Codex捆绑运行时；Python：3.12虚拟环境，契约依赖固定在 requirements-dev.txt。
- dataset、model、训练config、predictAPI：N/A，尚无研究数据、模型或可调用预测后端。contract版本为0.1.0。

## 实际执行

| 命令 | 结果 | 范围 |
| --- | --- | --- |
| node scripts/check.mjs | PASS | 11个发布文件、7处资源引用、JS语法、页面路由和课程信息 |
| node --test tests/*.test.mjs | PASS，4项 | 用户输入/转义、导出及当前界面状态 |
| python3 scripts/check_repository.py | PASS | Git索引路径、常见误提交、相对文档链接 |
| python3 -m unittest discover -s tests/repository -v | PASS，15项 | 仓库检查器的合成回归用例 |
| .venv/bin/python -m unittest discover -s tests/contracts -v | PASS，7项 | JSON Schema、手写fixture、非法状态与OpenAPI引用 |
| git diff --cached --check | PASS | 暂存差异空白问题 |

实际通过26项自动测试，另有资源和仓库检查。以上命令在项目目录中使用对应本机运行时执行，不含浏览器人工验收。云端CI以GitHub Actions的实际记录为准。

## 限制与后续

- 没有运行真实预测、模型训练、参与者采集、准确率、延迟或可用性实验。
- Schema fixture明确标为 example_only=true，不是识别结果。
- GitHub对私有分支保护返回403，未声称已启用强制规则；见管理状态。
- 真实运行/实验和失败复测由各组按模板新增，不能用此记录代替。
