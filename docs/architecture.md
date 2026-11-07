# SignBridge 代码仓库与系统架构

2026-11-05状态：现有Web交互原型与本地ASL文件推理均可独立运行，HTTP预测API尚未实现。模型和三个公开ASL视频已按用户要求迁入 `artifacts/stage-a/`，二进制使用Git LFS。两个可运行入口是 `npm start` 和 `python -m recognition.stage_a infer`；两者尚未连接。

## 全仓模块关系

```mermaid
flowchart TD
    S[server.mjs 静态HTTP服务] --> W[dist 前端网站与工作台]
    W -. 计划上传与结果更新 .-> A[api 预测服务待实现]
    C[contracts v0.1接口规范] -. 共享接口定义 .-> A
    A -. 计划调用持久模型 .-> R[recognition 算法CLI]
    P[artifacts/stage-a 公开模型和ASL样本] --> R
    U[仓外固定Uni-Sign源码] --> R
    R --> O[仓外runs 点位和result.json]
    D[data 词表/索引/划分规范] -. 后续数据交付 .-> R
    Q[tests / scripts / GitHub CI] --> V[检查Web/契约/仓库与算法边界]
    DOC[docs 设计/实验/协作] --> E[版本与验收证据]
```

实线表示已经存在的读取、输出或检查关系；虚线表示计划接入或接口设计关系。当前网页摄像头只做本地预览；HTTP端点、录制上传和连续翻译尚未运行。算法部分的详细输入、点位张量、模型和结果文件见 [代码流程图解](code-flow.md)。

| 文件／目录 | 具体职责与当前边界 |
| --- | --- |
| `package.json`、`server.mjs` | Node运行及检查命令；原生HTTP静态预览，仅服务 `dist/` |
| `dist/index.html` | 页面外壳、导航、主内容容器和CSS／JS入口 |
| `dist/js/app.js` | Hash路由、主页、动态模块加载、提示及显示偏好 |
| `dist/js/pages.js` | 项目、进度与团队展示页及页面交互 |
| `dist/js/studio.js` | 对话工作台、摄像头预览、文字输入、标记的示例、朗读及导出 |
| `dist/*.css`、`dist/assets/` | 页面样式、字体和图片；`dist/` 是当前直接维护的前端代码 |
| `api/README.md` | 服务交付约定；尚无HTTP预测实现 |
| `contracts/` | v0.1标签接口的OpenAPI、Schema与手写示例；连续会话协议待共同确认 |
| `recognition/stage_a.py` | prepare／verify／infer入口、完整流程编排、独立报告与异常保存 |
| `recognition/unisign_adapter.py` | 本地模型加载、视频解码、133点抽取、四部位预处理和英文生成 |
| `recognition/configs/` | ASL任务、源码commit、模型与视频身份及哈希锁定 |
| `artifacts/stage-a/` | 仓内公开模型、tokenizer和三个ASL视频；不是自采完整数据集 |
| `data/` | 自采词表、索引、来源、划分规范，CSV仍仅表头；公开旧短片在 `public/how2sign-daily/`，新完整原片与上下文在 `public/how2sign-context/` |
| `tests/` | Web纯逻辑、契约、仓库保护与算法边界测试 |
| `scripts/` | 网页资源／语法及Git索引／链接／LFS身份检查 |
| `.github/` | CI工作流、Issue／PR模板与团队协作配置 |
| `docs/` | 需求、设计、分工、算法计划、决策及真实实验记录 |
| `.gitattributes`、`.gitignore` | 精确LFS规则、换行规范和本地文件排除 |

仓外 `../runtime/unisign-stage-a/` 包含独立 `.venv/`、固定官方 `upstream/Uni-Sign/`、动态缓存与 `runs/`。算法模型结构和两项原始预处理函数来自该固定官方源码；不是全部重新写在适配器里。公开权重／样本与运行环境的路径分别由 `--asset-root`、`--runtime-root` 指定，见 [运行说明](stage-a-reproduction.md)。

## 原v0.1基线与后续接入

连续 ASL与15秒级输出的算法规划见 [实施方案](algorithm-plan.md)。以下保留为v0.1孤立词接口规划的数据流；新会话、分段文字与数据交接通过 [DEC-001](decisions/DEC-001-continuous-asl-route.md) 协调，尚无运行服务。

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

现有 `server.mjs` 只是绑定 localhost 的静态预览服务，不是预测后端。学校静态网页部署与推理服务是两件事；浏览器到服务的 HTTPS、同源/CORS、鉴权和数据处理部署决定需后续记录。当前不增加自动部署或云端音视频传输。

训练与推理共享同一份特征定义和预处理版本。视频动作保留时序，先验证小词集；数据划分先于切片和增强。外部 API 若参与推理，必须先确认数据传输范围和许可，并在实验中记录供应商模型/接口版本。

前端可以使用 `contracts/examples/` 进行标注清楚的模拟联调；这些 JSON 不是模型输出证据。模型尚未就绪时后端应明确报不可用，不返回固定的“成功识别”。
