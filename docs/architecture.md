# SignBridge 代码仓库与系统架构

工作台接受文件导入和摄像头录制裁剪，通过同一个按钮输出英文。后台结合自采 20 类词汇识别与 How2Sign 句子翻译，共享完整选区的关键点。当前提交单位是用户选定的片段。

完整新电脑准备、自检及真实API检查见 [组员运行指南](team-quickstart.md)。`npm run setup` 重建仓外环境；`npm run doctor` 检查依赖、源码与资源；`npm run test:local` 验证实际视频输出。

## 全仓模块关系

```mermaid
flowchart TD
    S[server.mjs 启动模型环境Python] --> A[api/server.py FastAPI同源HTTP]
    A --> W[dist 前端网站与工作台]
    W --> V[video-flow.js 导入/预览/人工裁剪/结果]
    C[capture.js 倒计时/MediaRecorder/释放摄像头] --> V
    V -->|POST视频和时间区间 / GET进度| A
    A --> J[api/jobs.py 单worker队列/取消/清理]
    J --> F[api/video.py FFmpeg真实裁剪]
    F --> E[recognition/service.py 长驻ASL模型]
    E --> K[RTMW 提取完整选区点位并作部位归一化]
    K -->|无词汇模型| R[How2Sign 四部位GCN与mT5]
    K --> B[vocabulary.py WLASL时序视觉特征]
    B --> H{20类分类头和自动匹配阈值}
    TT[train_vocabulary.py 公开与自采训练折] --> H
    H -->|明确匹配的项目英文| V
    H -->|其余片段复用完整点位| R
    P[artifacts/stage-a 公开模型和ASL样本] --> R
    U[仓外固定Uni-Sign源码] --> R
    R -->|英文/实际帧数/耗时| V
    V --> T[studio.js 用户确认/对话/导出]
    J --> X[仓外web-jobs 临时视频 任务结束删除]
    CLI[recognition/stage_a.py 文件复现入口] --> R
    CLI --> O[仓外runs 点位和result.json]
    D[data 词表/标注模板/公开测试包] --> CLI
    Q[tests/scripts/CI] --> CHECK[Web/契约/队列/真实裁剪/仓库保护]
```

完整运行用 `npm start`；仅静态预览用 `npm run web`；原文件命令见 [阶段A说明](stage-a-reproduction.md)。前端与API不再是两个独立未连接入口。学校只上传dist仍不提供Python模型，见 [部署说明](../DEPLOYMENT.md)。

| 文件／目录 | 具体职责与当前边界 |
| --- | --- |
| `package.json`、`server.mjs` | setup/doctor/test:local/studio入口；启动仓外Python环境中的同源Web/API服务 |
| `scripts/runtime.mjs`、`team_runtime.py` | 自动选择Python3.12、建立隔离环境、安装依赖及拉取固定资源 |
| `requirements-runtime.txt` | 合并模型和HTTP依赖的安装入口 |
| `recognition/readiness.py`、`smoke.py` | 环境/资源自检及完整公开视频到真实英文的HTTP功能检查 |
| `recognition/vocabulary.py`、`train_vocabulary.py`、`vocabulary_data.py`、`evaluate_videos.py` | 词级特征、模型训练与安装、按录制者/源片划分、新 MP4 实际 API 验收；见 [词汇指南](project-vocabulary.md) |
| `scripts/serve-web.mjs` | 仅静态预览，无模型和预测接口 |
| `dist/index.html` | 页面外壳、导航、主容器和CSS/JS入口 |
| `dist/js/app.js` | Hash路由、动态加载、页面生命周期、提示及显示偏好 |
| `dist/js/home.js`、`project.js`、`pages.js` | 组员新版首页、项目、进度及团队内容 |
| `dist/js/studio.js` | 对话、译文确认、文字输入、朗读及导出 |
| `dist/js/video-flow.js` | 视频导入、预览、裁剪弹窗、上传、轮询、错误及结果审阅 |
| `dist/js/capture.js` | 摄像头授权、预览、手动开始后三秒倒计时、录制、保存、取消、轨道释放 |
| `dist/*.css`、`dist/assets/` | 原蓝色主题、字体、素材；新增video-flow.css匹配现有风格 |
| `api/server.py`、`schemas.py` | HTTP v2、请求限制、状态/响应校验、同源限制、静态网页 |
| `api/jobs.py`、`video.py` | 单worker队列、独占runtime、取消/过期/文件清理、真实裁剪 |
| `contracts/openapi-v2.json` | 从实际路由和响应模型生成的片段翻译v2契约 |
| `contracts/openapi.json`等 | 原v0.1标签草案与手写fixture，端点未实现 |
| `recognition/service.py` | 预热一次、长驻真实ASL模型、逐帧进度和实际耗时 |
| `recognition/stage_a.py` | 原prepare/verify/infer文件CLI、公开输入校验和独立报告 |
| `recognition/unisign_adapter.py` | 严格模型加载、133点抽取、四部位预处理和英文生成，两种入口共同复用 |
| `recognition/configs/` | ASL任务、固定源码commit、模型/样本哈希 |
| `artifacts/stage-a/` | Git LFS公开模型、tokenizer和三个原始ASL样本 |
| `data/` | 自采词表/清单/划分模板及用户授权的公开短片和完整上下文包；正式采集未完成 |
| `tests/api/` | 显式fixture服务测试、真实FFmpeg色块裁剪测试 |
| `tests/browser/` | 仅本机测试模式开放的合成摄像头，验证录制UI，非ASL样本 |
| `tests/`、`scripts/`、`.github/` | 其他Web、契约、算法和仓库检查及CI |
| `docs/` | 设计、协作、来源、测试和实验记录 |

仓外 `../runtime/unisign-stage-a/` 包含 `.venv/`、固定官方 `upstream/Uni-Sign/`、缓存、CLI实验 `runs/`、临时Web任务 `web-jobs/` 和本机QA证据 `web-qa/`。模型原图结构和预处理仍来自固定源码，不是由Web代码重新定义。用户新录制/上传的原片和点位不进入代码仓，也不自动成为训练集。

完整用户交互和数据生命周期见 [Web工作台](web-video-workflow.md)，请求和响应见 [v2文字接口](video-translation-api.md)。

## 原v0.1基线与后续接入

连续 ASL与15秒级输出的算法规划见 [实施方案](algorithm-plan.md)。以下保留为v0.1孤立词接口规划的数据流；新会话、分段文字与数据交接通过 [DEC-001](decisions/DEC-001-continuous-asl-route.md) 协调；新的完整片段服务使用独立v2契约。

```text
Web 选择并预览单词视频
  -> API 校验请求和视频
  -> 与训练一致的预处理/时序特征
  -> 版本化模型或经批准的推理服务
  -> 统一结果结构
  -> Web 显示候选/不确定/错误
  -> 用户确认后进入对话
```

| 范围 | 目录 | 负责 |
| --- | --- | --- |
| Web 与课程展示网站 | `dist/`、`server.mjs` | 第一组 |
| 请求、输入验证、响应和服务集成 | `api/` | 第一组与第三组共同确认；第三组交付预测适配 |
| 数据说明、清单和划分 | `data/` | 第二组 |
| 特征、训练、模型加载和预测 | `recognition/` | 第三组 |
| 组间共享的接口 | `contracts/` | 第一组 + 第三组；影响采集时第二组参与 |
| 验收与结果证据 | `tests/`、`docs/testing/`、`docs/experiments/` | 三组各自负责，一人统筹 |

现有 `server.mjs` 启动同源Python后端，默认仅localhost；`scripts/serve-web.mjs`保留独立静态预览。学校静态部署与推理服务仍需分别安排，HTTPS、反向代理、访问控制和数据处理位置需实际核验。当前不自动部署或开放跨域。

训练与推理共享同一份特征定义和预处理版本。视频动作保留时序，先验证小词集；数据划分先于切片和增强。外部 API 若参与推理，必须先确认数据传输范围和许可，并在实验中记录供应商模型/接口版本。

前端可以使用 `contracts/examples/` 进行标注清楚的模拟联调；这些 JSON 不是模型输出证据。模型尚未就绪时后端应明确报不可用，不返回固定的“成功识别”。
