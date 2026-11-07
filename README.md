# GRP SignBridge

COMP2043 Software Engineering Group Project，Team202606。规划主线：**连续美国手语 ASL 视频 → 分段英文文字 → 用户确认**，首轮按约15秒延迟设计；技术路线见 [算法实施方案](docs/algorithm-plan.md)。原孤立词路径保留为基线，已有 v0.1 接口仍是标签契约，连续翻译尚未实现。目标词库为80词；实际支持范围以数据、模型和独立测试记录为准。

仓库：<https://github.com/Xiamu-QWQ/GRP-SignBridge>（私有）。导师：Kian Ming Lim。

## 从这里开始

1. 阅读 [参与开发](CONTRIBUTING.md) 和 [三组协作说明](docs/team-workflow.md)。
2. 在 Issues 领取一个可验收的小任务，从 `develop` 创建短分支。
3. 先共同确认 [需求](docs/requirements.md)、[API](docs/api-contract.md) 和 [数据规范](data/README.md)。
4. 通过 PR 提交实现、相应说明和实际验证；另一位成员复核后集成。
5. 周五导师会使用 [会议模板](docs/meetings/TEMPLATE.md)，保留真实决定和行动项。

新组员先读 [三组开工与 Git 操作](docs/groups/README.md)，按工作方向选择指南；所有协作者权限相同，不按人绑定小组。

完整索引：[文档中心](docs/README.md)。账号记录：[成员与访问说明](docs/team-roster.md)。

## 当前实际状态

| 范围 | 状态 |
| --- | --- |
| 官网、项目/团队/进度页面、响应式和阅读偏好 | 已有实现 |
| 工作台：本地摄像头预览、样例确认、文字消息、复制/导出 | 已有交互原型；无录制、上传或识别 |
| 数据规范、清单、划分说明 | 已有30条日常表达候选、标注模板、公开短片／上下文测试包；正式80词词表与自采训练尚未完成 |
| 预测契约与手写示例 | 已有 schema/OpenAPI；不是可调用后端或实测结果 |
| 核心算法、训练、预测服务 | 已运行阶段A ASL文件推理CLI；连续处理、训练与预测服务待实现，见 [复现说明](docs/stage-a-reproduction.md) |
| 仓库/网页/契约检查 | 已建立，检查范围见下文 |

不能把脚本样例、fixture 或 80 词目标描述成识别能力。伦理材料完成不等于获批；人员采集和外部处理按实际批准开展。

## 三组工作区

```text
dist/                  第一组：现有静态网站与工作台
server.mjs             第一组：localhost 静态预览服务
api/                   第一/三组：预测服务实现边界（待实现）
data/                  第二组：词表、清单、来源、划分和质检规范
recognition/           第三组：已实现ASL文件推理；训练、连续处理与服务待实现
contracts/             第一/三组共享：接口 schema 与手写示例
tests/                 各模块测试、契约和仓库检查的回归用例
docs/                  需求、架构、会议、实验、测试、决策、报告
.github/               CI、Issue/PR 模板、审核分工与期望保护配置
```

## 运行现有网站

安装 Node.js 22（最低 20）后：

```sh
npm start
```

浏览器打开 `http://127.0.0.1:4173`。不需要安装 npm 依赖；不要用 `file://` 直接打开 HTML。

| 页面 | 地址 |
| --- | --- |
| 首页 | `#/` |
| 项目 | `#/project` |
| 双向工作台 | `#/studio` |
| 里程碑 | `#/progress` |
| 团队 | `#/team` |

当前工作台的摄像头只本地预览、不录制和上传；离页会释放摄像头。样例明确标注；语音朗读由浏览器/系统支持，不承诺离线。消息只在当前工作台内存中，离开或刷新清空，需要时先导出。

部署仅使用 `dist/`。学校地址、Sites 和 localhost 是独立环境，见 [部署说明](DEPLOYMENT.md)。本仓库没有自动部署流程。

## 检查与记录

```sh
npm run check
npm test
python3 scripts/check_repository.py
python3 -m unittest discover -s tests/repository -v
```

契约测试需先按 [CONTRIBUTING](CONTRIBUTING.md#首次使用) 安装 Python 开发依赖，然后执行：

```sh
python3 -m unittest discover -s tests/contracts -v
```

CI 的 `Web checks`、`Repository checks`、`Contract checks` 仅说明相应自动检查是否通过，不代表真实 API、ASL 正确性、模型准确率或伦理验收。浏览器人工检查见 [QA](QA.md)；新测试与实验使用 [测试模板](docs/testing/README.md) 和 [实验模板](docs/experiments/README.md)。

## 分支与数据

`main` 稳定发布，`develop` 日常集成；`team/web`、`team/data`、`team/ai-api` 提供三组首轮入口。日常从 `develop` 建短任务分支，经 review 合回 `develop`，阶段发布再进入 `main`。

当前账号不支持私有仓库强制分支保护；协作规则和 CI 已准备，但不能宣称平台强制阻止绕过，详见 [管理状态](docs/repository-admin.md)。

原始/处理后参与者视频、身份对照、签字材料、保密互评和 API 密钥不进代码仓库。用户授权的公开资产包括 [Stage-A模型与样本](artifacts/stage-a/README.md)、[旧日常短片测试包](data/public/how2sign-daily/README.md)、[完整原片与多句上下文包](data/public/how2sign-context/README.md)，二进制由Git LFS管理。用户目前希望优先测试完整段落；旧短片保留对照。整个代码仓库的目录和文件职责见 [全仓架构](docs/architecture.md)，算法主流程见 [代码图解](docs/code-flow.md)。其他材料的实际获取、访问和撤回按 [数据治理](docs/data-governance.md) 落实。

## 来源与课程交付

团队成员为 Zhihan Yao、Zheyu Wang、Shuyi Li、Zhinan Zheng、Yunxi Dong、Chongji Zhao。每人自己的提交和记录说明实际贡献，不以 commit 数替代贡献评价。

第三方与辅助生成内容见 [来源说明](NOTICE.md) 和 [素材来源](ASSETS.md)。没有为所有源码和研究素材擅自授予开源许可。报告、正式纪要和测试附录按 [评分证据](docs/assessment-evidence.md) 整理；GitHub 不代替 Moodle 正式提交。
