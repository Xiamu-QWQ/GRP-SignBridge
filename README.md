# GRP SignBridge

## ▶ 视频转文字测试入口

**在仓库根目录运行 `npm run studio`，自动打开 [ASL 视频测试工作台](http://127.0.0.1:4174/#/studio)。**

> 当前完整测试版在 [`feat/asl-web-video-workflow` 分支](https://github.com/Xiamu-QWQ/GRP-SignBridge/tree/feat/asl-web-video-workflow)。localhost链接指向你自己的电脑，需要先启动服务；GitHub页面和学校静态网站不运行模型。

已经准备好阶段A环境的组员：

```sh
git fetch origin
git switch feat/asl-web-video-workflow
git pull --ff-only
git lfs pull
npm run studio
```

保持启动终端打开。脚本会复用已运行的本机服务，避免重复加载模型；网页显示 **ASL translation ready** 后即可翻译。

| 想测试什么 | 操作 |
| --- | --- |
| 导入现成样本 | 打开根目录 [test_videoSample/](test_videoSample/README.md)，按英文含义选择MP4 → Import a video → Translate video |
| 现场录制 | Record with camera → 允许摄像头并调整位置（此时只预览）→ **Start recording** → 3秒倒计时 → Save recording → 裁剪完整动作 → Use this clip → Translate video |
| 只看网页样式 | `npm run web`，打开 [静态预览](http://127.0.0.1:4173/#/studio)；此命令没有识别服务 |

首次运行需要Node.js 20+、Git LFS、Python3.12和模型环境。macOS/Linux在仓库目录准备：

```sh
git lfs install
git lfs pull
python3.12 -m venv ../runtime/unisign-stage-a/.venv
../runtime/unisign-stage-a/.venv/bin/python -m pip install -r recognition/requirements-stage-a.txt -r api/requirements.txt
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a prepare
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a verify
npm run studio
```

完整模型/公开资产约2.65GB，首次准备需联网并留出环境空间。Windows及自定义Python路径见 [环境说明](docs/web-video-workflow.md)。录制最多60秒，选取单个完整句子≤30秒；样本文件名是原英文含义，识别结果仍需对照检查，不代表模型必然正确。

---

COMP2043 Software Engineering Group Project，Team202606。规划主线：**连续美国手语 ASL 视频 → 分段英文文字 → 用户确认**，首轮按约15秒延迟设计；技术路线见 [算法实施方案](docs/algorithm-plan.md)。原孤立词路径保留为基线，已有 v0.1 接口仍是标签契约，完整片段翻译已接入本机Web，自动连续断句/字幕尚未实现。目标词库为80词；实际支持范围以数据、模型和独立测试记录为准。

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
| 工作台：视频导入、三秒倒计时录制、保存裁剪、翻译确认、文字对话 | 已接本机真实ASL模型；沿用组员最新蓝色dist版本 |
| 数据规范、清单、划分说明 | 已有30条日常表达候选、标注模板、公开短片／上下文测试包；正式80词词表与自采训练尚未完成 |
| 预测契约 | 原v0.1标签草案保留；新v2完整片段文字API已实现，见 [说明](docs/video-translation-api.md) |
| 核心算法、训练、预测服务 | 阶段A文件CLI与长驻Web推理服务已实现；自采训练及自动连续处理待实现，见 [复现说明](docs/stage-a-reproduction.md) |
| 仓库/网页/契约检查 | 已建立，检查范围见下文 |

不能把脚本样例、fixture 或 80 词目标描述成识别能力。伦理材料完成不等于获批；人员采集和外部处理按实际批准开展。

## 三组工作区

```text
dist/                  第一组：现有静态网站与工作台
server.mjs             同源Web/API启动器；静态预览在scripts/serve-web.mjs
test_videoSample/      按英文句义命名的公开ASL视频，直接导入工作台测试
api/                   第一/三组：v2 HTTP、队列、裁剪、取消及临时媒体清理
data/                  第二组：词表、清单、来源、划分和质检规范
recognition/           第三组：ASL文件CLI、长驻模型适配；训练和自动连续处理待实现
contracts/             第一/三组共享：接口 schema 与手写示例
tests/                 各模块测试、契约和仓库检查的回归用例
docs/                  需求、架构、会议、实验、测试、决策、报告
.github/               CI、Issue/PR 模板、审核分工与期望保护配置
```

## 运行现有网站

先按 [视频工作台运行说明](docs/web-video-workflow.md) 准备阶段A环境并安装 `api/requirements.txt`，再安装Node.js 22（最低20）：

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

工作台支持导入视频，或摄像头预览、手动开始后三秒倒计时录制、保存后人工裁剪；点击Translate才发送到本机ASL后端。结果可编辑确认后加入对话。临时媒体任务结束删除，文本服务内存15分钟过期；离页释放摄像头。消息在当前工作台内存中，离开或刷新清空，需要时先导出。

只看网页用 `npm run web`。学校仅上传 `dist/` 只能提供静态页面，完整翻译需要Python后端与合适的HTTPS同源部署。学校地址、Sites和localhost是独立环境，见 [部署说明](DEPLOYMENT.md)。本仓库没有自动部署流程。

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
