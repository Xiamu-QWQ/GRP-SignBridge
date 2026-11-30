# ASL视频工作台：导入、录制、裁剪与翻译

本轮以组员2026-11-07上传的 `main` 提交 `bf14af1` 为最新前端。该提交是可直接部署的 `dist/` 源文件，包含蓝色主题及新版首页。功能在此基础上接入，没有另建旧版绿色网站。Web组与算法/API组共同复核入口、错误、数据处理和样式；其他成员的复核尚未发生。

## 在已经准备阶段A的电脑运行

需要Node.js 20+、Python 3.12阶段A环境、完整Git LFS模型和固定Uni-Sign源码。首次配置先按 [阶段A复现](stage-a-reproduction.md) 准备；只克隆代码或只有LFS指针不能运行模型。

```sh
cd signbridge
../runtime/unisign-stage-a/.venv/bin/python -m pip install -r api/requirements.txt
npm start
```

推荐在仓库根目录用 `npm run studio` 自动打开 `http://127.0.0.1:4174/#/studio`，若已有本机服务会复用。原 `npm start` 仍默认使用 `http://127.0.0.1:4173/#/studio`。模型后台加载一次，界面显示ready后可翻译。准备视频和录制不需要等待模型加载完成。启动失败到终端看实际原因，前端不会用固定词替代失败。

仅维护网页可运行 `npm run web`；此模式没有翻译服务，界面明确显示离线。两个模式默认占用同一端口，应关闭前一个再启动另一个。端口可用 `PORT` 调整。

| 环境变量 | 默认与用途 |
| --- | --- |
| `SIGNBRIDGE_RUNTIME` | 仓外 `../runtime/unisign-stage-a`；环境、源码、缓存、临时任务 |
| `SIGNBRIDGE_PYTHON` | 上述目录 `.venv/bin/python`；Windows为 `.venv/Scripts/python.exe` |
| `SIGNBRIDGE_ASSETS` | 仓内 `artifacts/stage-a`，锁定公开模型 |
| `SIGNBRIDGE_DEVICE` | `cpu`；可显式设 `cuda` 或 `mps`，可用性和耗时须另测 |
| `PORT` | `4173`，只监听 `127.0.0.1` |
| `SIGNBRIDGE_UI_TESTS` | 默认关闭；仅设为 `1` 时开放本机合成摄像头QA页 `/__test__/` |

同一runtime一次只运行一个模型服务，文件锁防止另一进程清理正在使用的任务。不要启动多个Uvicorn workers。服务不包含自动下载、训练或云端模型调用。

Windows PowerShell首次准备示例（尚未在Windows设备实测；需要已安装Python3.12、Node、Git与curl）：

```powershell
py -3.12 -m venv ..\runtime\unisign-stage-a\.venv
..\runtime\unisign-stage-a\.venv\Scripts\python.exe -m pip install -r recognition/requirements-stage-a.txt -r api/requirements.txt
..\runtime\unisign-stage-a\.venv\Scripts\python.exe -m recognition.stage_a prepare
..\runtime\unisign-stage-a\.venv\Scripts\python.exe -m recognition.stage_a verify
npm run studio
```

准备环境后用根目录 [test_videoSample/](../test_videoSample/README.md) 的可读标签视频试跑；首次clone先按README切到完整功能分支并拉取LFS文件。

## 两条用户流程

文件导入和摄像头录制都使用同一个 **Translate video** 按钮。后台按完整动作自动返回项目表达或句子译文，原有 `?mode=vocabulary` 网页链接也会进入统一工作台。[模型安装与混合视频实测](project-vocabulary.md)

**已有视频：**Import a video／拖放 → 完整预览 → 必要时Adjust trim → Translate video → 查看、编辑英文 → Add to conversation。超过30秒必须自行选择完整句子，不自动取最前面的30秒。

**现场录制：**Record with camera → 浏览器摄像头权限 → 本地预览、调整位置 → **Start recording** → 3、2、1倒计时 → 做完整ASL动作 → Save recording → 自动弹出裁剪窗口 → 滑杆或秒数确定起止 → Preview selection → Use this clip → Translate video → 结果确认。

进入摄像头只显示预览，等待多久都不会自动录制；只有点击Start recording才开始三秒倒计时。录制最长60秒，到时自动保存，之后选择不超过30秒的区间。只请求视频，不请求麦克风；现场预览用CSS镜像，保存和模型输入保持原始方向。选中片段使用contain完整展示，不裁掉画面两侧的手。取消、切换文字输入、离页和后台隐藏会停止现场摄像头；保存后也停止全部轨道。

短句应包含完整起落手动作，面部、上半身与双手保持入镜，一次尽量一名签者。裁剪是用户判断句界，当前没有自动断句或摄像头连续字幕。工作台的 **Text → Video** 标签支持[本机 2D ASL 动画](decisions/DEC-004-local-asl-avatar.md)，也可把文字加入本地对话。

## 代码如何连接

```mermaid
flowchart LR
    V[文件选择 / MediaRecorder] --> U[video-flow.js 预览与人工裁剪]
    C[capture.js 三秒倒计时 / 保存 / 释放摄像头] --> U
    U -->|视频 + start_ms/end_ms| A[api/server.py HTTP v2]
    A --> J[api/jobs.py 单模型队列]
    J --> P[api/video.py FFmpeg精确裁剪 / 去音轨]
    P --> E[recognition/service.py 长驻ASL模型]
    E --> R[RTMW133点 → 四部位时序模型 → mT5英文]
    R -->|文字 / 实际帧数 / 耗时 / 错误| U
    U --> S[用户编辑确认 → studio.js 对话 / 导出]
```

前端轮询阶段和真实解码帧数；生成阶段不伪造百分比或剩余时间。英文参考不作为请求字段，也不输入模型。返回模型原文，用户编辑单独保留在当前对话内存中，不能当成原模型输出评测。观察分数不是翻译正确率，界面不展示“置信度百分比”。

后端实际用FFmpeg按指定区间解码、转H.264并移除音轨；保留时序和区间内全部帧，最大边1280，保持宽高比。超过1,024帧直接拒绝，不悄悄抽样。当前实现与v0.1单词标签接口分开，见 [v2接口](video-translation-api.md)。

## 数据生命周期与部署边界

导入和保存录制只在浏览器生成对象URL；点击Translate后，原文件和所选时间范围才发送到当前同源服务。为保持准确裁剪，上传的是原文件，用户应避免把不打算交给服务器处理的内容录进原文件。

服务器临时文件在仓外 `runtime/web-jobs/<随机UUID>/`，不使用用户文件名作路径；正常完成、失败或取消后删除。异常退出的遗留UUID任务目录在下次独占启动时清理。文本结果仅在服务内存保留最多15分钟，再次轮询触发过期；空闲worker也定期回收。终端不记录原英文或用户文件名，不保存私有点位、帧预览或推理报告。浏览器中当前对话离页/刷新清空，用户可主动导出。

**学校只上传dist不能启动Python模型服务。**完整功能现在由本机同源FastAPI同时提供网页和API。学校HTTP地址也不能正常使用摄像头。后续上线需要明确的HTTPS、后端反向代理、访问控制和批准的数据处理位置；当前不开放跨域或公网端口，也未部署到学校。

## 验证入口与性能口径

```sh
npm run check
npm test
../runtime/unisign-stage-a/.venv/bin/python -m pip install -r api/requirements-test.txt
../runtime/unisign-stage-a/.venv/bin/python -m unittest discover -s tests/api -v
```

API用显式 `example_only=true` 的fixture测队列、取消、过期、请求限制和错误；FFmpeg用合成色块验证实际起止帧。模型正确性另用真实How2Sign公开视频验证。浏览器录制QA使用canvas模拟摄像头，验证MediaRecorder与裁剪，不冒充真人ASL测试。实际物理摄像头、Safari、Windows及第二成员设备仍需用户侧验证。

目标“短句结束后约1–3秒”仍需实测。当前人工保存和裁剪的时间不固定；页面分别报告后端处理时间和点击Translate到结果的时间。模型冷启动、上传、排队、点位抽取、文字生成和用户编辑应分开比较。单个短公开视频的成功不能证明所有句子或30秒输入达到同样速度；原模型的漏译、否定和人称错误不会因接上网页自动消失。实测见 [Web联调记录](testing/WEB-001-video-workflow.md)。
