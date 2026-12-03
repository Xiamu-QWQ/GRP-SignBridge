# GRP SignBridge

## ▶ 完整功能：前端＋后端＋ASL模型

**组员请克隆包含项目词汇识别和英文转手语视频的功能分支：**

```sh
git clone --branch feat/asl-avatar-video --single-branch https://github.com/Xiamu-QWQ/GRP-SignBridge.git
cd GRP-SignBridge
npm run setup
npm run studio
```

**[打开本机视频转文字工作台](http://127.0.0.1:4174/#/studio)** · [新电脑完整安装指南](docs/team-quickstart.md) · [整体架构图](docs/architecture.md) · [14段日常ASL测试视频](test_videoSample/README.md)

导入公开 ASL 片段或录下自己的动作，统一点击 **Translate video** 获取英文。`npm run setup` 从此私有仓库取回 WLASL 基座和组内的 ASL-20 权重，同时安装句子与词汇识别所需模型。[词汇权重安装与实测](docs/project-vocabulary.md)

首次运行前安装 **Node.js 20+（推荐22）、Python3.12、Git、Git LFS和curl**。私有仓库需要组员自己的GitHub访问权限。`npm run setup` 会在仓外创建独立Python环境，安装前后端依赖，拉取功能必需的LFS模型/样本，准备固定版本Uni-Sign源码并核对哈希。运行环境在每位组员电脑上自动生成。安装时也会从固定上游版本获取并校验 2D 手语动画的动作库，保存到本机仓外运行目录。

2D 动作库安装后包含 1,918 个动作，其中 `HUNGRY` 随此分支提供并在 setup 时自动合并。可在 **Text → Video** 输入 `I am hungry` 测试。[动作来源与使用条款](recognition/avatar_poses/README.md)

> 词汇分支基于 `feat/asl-web-video-workflow` 的句子工作台。localhost 指自己的电脑，先启动服务，再打开链接。只上传 dist 无法运行 Python 模型。

| 命令／测试 | 行为 |
| --- | --- |
| `npm run setup` | 首次安装完整环境；模型和测试资源使用仓库固定版本 |
| `npm run doctor` | 检查Python版本、模型/API依赖、模型哈希、固定源码和FFmpeg |
| `npm run test:local` | 自动启动本机后端（或复用已有服务），用真实公开ASL视频验证完整英文输出；检查后关闭自己启动的临时服务 |
| `npm run studio` | 启动完整Web/API，自动打开浏览器；保持终端运行 |
| 导入视频 | Import a video → 根目录 `test_videoSample/` 选择按英文含义命名的MP4 → Translate video |
| 摄像头 | Record with camera → 预览调整位置 → **Start recording** → 3秒倒计时 → Save recording → 裁剪 → Use this clip → Translate video |
| `npm run web` | 只预览静态网页，地址4173；没有识别服务 |

首次功能资源约2.6GB，建议预留10GB以上空闲空间；包括历史样本的全部 LFS 资源约3.85GB，可另用 `git lfs pull` 拉齐。当前默认CPU推理，录制最多60秒，分析完整句子≤30秒。macOS已实测；Windows/Linux安装分支和路径已提供，实际设备仍需复核。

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
| 工作台：文字生成视频 | 可将简短英文渲染为本机 2D 手语动画 MP4，见 [运行与接口说明](docs/decisions/DEC-004-local-asl-avatar.md) |
| 数据规范、清单、划分说明 | 已有模板、公开语料与20类自采识别实验；80词是后续目标 |
| 预测契约 | 原v0.1标签草案保留；新v2完整片段文字API已实现，见 [说明](docs/video-translation-api.md) |
| 核心算法、训练、预测服务 | How2Sign 句子翻译和自采20类词汇模型共用网页录制/导入流程；自动连续断句待实现 |
| 仓库/网页/契约检查 | 已建立，检查范围见下文 |

不能把脚本样例、fixture 或 80 词目标描述成识别能力。伦理材料完成不等于获批；人员采集和外部处理按实际批准开展。

## 三组工作区

```text
dist/                  第一组：现有静态网站与工作台
server.mjs             同源Web/API启动器；静态预览在scripts/serve-web.mjs
test_videoSample/      按英文句义命名的公开ASL视频，直接导入工作台测试
api/                   第一/三组：v2 HTTP、队列、裁剪、取消及临时媒体清理
data/                  第二组：词表、清单、来源、划分和质检规范
recognition/           第三组：ASL文件CLI、长驻模型、自采词汇训练和评估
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
