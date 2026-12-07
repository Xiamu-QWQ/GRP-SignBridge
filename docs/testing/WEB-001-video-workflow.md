# WEB-001：视频工作台真实模型联调

日期：2026-11-07。基准网页为组员提交 `bf14af1`（最新蓝色dist），集成分支 `feat/asl-web-video-workflow`。本机：Apple M4 MacBook Air、16GB，Python3.12／torch2.6.0／CPU。任务模型、固定上游源码和资产身份沿用 [阶段A](../stage-a-reproduction.md)，无训练、权重替换或英文参考输入。

## 真实API运行

以下不是手写fixture，返回均为 `example_only=false`。模型加载一次后串行提交，冷启动不计入。原始逐任务报告在仓外 `runtime/unisign-stage-a/web-qa/20261107T115107Z-api-benchmark.json`；仅公开数据及精简结果保存为 [测量JSON](WEB-001-api-benchmark.json)，含数据SHA256与实际推理源码SHA256。

| 输入 | 视频时长 | 全帧数 | 模型实际输出 | 后端处理 | HTTP提交到拿到结果 |
| --- | ---: | ---: | --- | ---: | ---: |
| 公开问候，第1次 | 0.50s | 12/12 | Hi. | 1.921s | 2.022s |
| 同一问候，第2次 | 0.50s | 12/12 | Hi. | 1.531s | 1.614s |
| 同一问候，第3次 | 0.50s | 12/12 | Hi. | 1.542s | 1.622s |
| 公开完整自我介绍 | 2.583s | 62/62 | My name is Dr. Art Bowler. | 6.667s | 6.676s |

自我介绍参考相同，问候参考为Hi；全部素材属于How2Sign **train**，不是独立准确率评测。只测两种内容，不能由此计算可靠准确率、p95或泛化性能。自我介绍的点位5.794s、文本0.684s、准备0.189s，仍以点位为主要开销。

最终浏览器真实上传同一公开问候，保留12/12帧，显示Hi.；页面记录服务器约1.99s，Translate点击到结果约2.04s。确认后进入右侧对话，标签为REVIEWED ASL TRANSLATION；没有自动把测试样例放入真实结果。截图在本机仓外 `runtime/unisign-stage-a/web-qa/web-video-workflow.jpg`。

## 浏览器交互验证

- 实际文件选择、预览、Translate、轮询、真实输出、确认加入对话已通过；浏览器没有新增JS错误。
- 用仅本机测试模式的canvas摄像头验证：三秒后MediaRecorder开始；保存后摄像头轨道stopped，自动出现裁剪dialog；输入0.10–0.60秒后成功提交WebM区间。
- 无人物的合成录制经真实视频准备和关键点流程，返回 `Insufficient body/hand observations; generation was not attempted`，没有固定成功句子。该测试不代表人体、手形或ASL精度。
- 360×800检查裁剪窗口：窗口328px，页面scrollWidth=360px，没有横向溢出；默认桌面布局保留原蓝色两栏工作台。已恢复临时viewport设置。
- 现场预览只用CSS镜像，上传数据不镜像；录制无麦克风。真人物理摄像头、其他浏览器及第二成员电脑未实测。
- 浏览器文件选择工具有长时间等待；这不计入模型处理数据。HTTP测量独立记录。

## 自动检查

Web10项；API12项（含实际FFmpeg颜色帧裁剪、字节/范围/格式限制、chunked超限、队列、取消、单模型复用、过期、独占runtime和OpenAPI同步）；原契约8项；仓库21项；阶段A算法15项。具体最终运行结果以本次提交前的命令输出和CI为准，fixture测试不能证明模型准确性。

```sh
npm run check
npm test
.venv/bin/python -m unittest discover -s tests/repository -v
.venv/bin/python -m unittest discover -s tests/contracts -v
../runtime/unisign-stage-a/.venv/bin/python -m unittest discover -s tests/recognition -v
../runtime/unisign-stage-a/.venv/bin/python -m unittest discover -s tests/api -v
```

## 结论与边界

两种用户输入和真实模型后端已接通，完整选区不再暗中缩为一秒或抽样。0.5秒问候可在本机约2秒返回；2.58秒输入已约6.67秒，**不能承诺所有短句句尾1–3秒完成**。人工保存、裁剪和确认用时不固定，不能当成自动连续字幕延迟。模型仍有此前 [完整段落实验](../experiments/EXP-005-context-full-review.md) 的漏译、否定和人称风险。

当前完整功能仅localhost，正常运行不开放合成QA路由。学校dist尚未部署这次更改，也没有学校Python推理服务、HTTPS和多用户鉴权。本次未实际训练自采集或修改已有公开样本、参考和旧运行报告；跨组其他成员review待完成。
