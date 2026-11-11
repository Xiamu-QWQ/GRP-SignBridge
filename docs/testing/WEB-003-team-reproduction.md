# WEB-003：组员完整环境复现

2026-11-11已完成：从GitHub建立新克隆、取回核心LFS资源、创建全新Python3.12环境、自动安装模型/API依赖、下载固定源码，并独立启动HTTP后端完成真实ASL翻译。

功能代码commit为 `ca738f9e964f0047bd5a36e90394fe6296521743`。这是同一台M4/16GB macOS电脑上的独立环境测试，不表示另一位成员、Windows或Linux实体设备已验收。

## 实际执行

1. 在新的仓外测试目录从GitHub克隆 `feat/asl-web-video-workflow`，使用独立Git LFS对象目录从GitHub下载核心模型和样本，未复制原工作区权重。
2. 执行 `npm run setup`：在新目录生成 `.venv`、pip从发行源重新安装依赖、准备固定Uni-Sign commit `eed438bcb49e30405cd6ccdfcccca330c134e830`，返回0。
3. `npm run doctor`通过8组检查：隔离Python3.12、模型/API依赖版本、仓外runtime、固定源码、11项必需资产哈希、14段样本哈希、原生库导入和FFmpeg。两个可选模型ZIP没有重复下载，已存在经过校验的ONNX文件。
4. 通过 `PORT=4176 npm run test:local` 在新环境独立启动服务，验证6个HTTP网页文件与克隆中的文件字节相同，再提交公开感谢句子视频。
5. 视频42/42帧保留，真实输出 `Thank you very much.`，与原参考一致；原英文没有发送给模型。后端处理5.507秒，其中准备0.495、点位4.038、文字0.974；HTTP提交到结果约5.571秒，不含模型冷启动。不是独立准确率或普遍延迟指标。
6. 检查结束后关闭自己启动的临时服务；原工作台服务保留。新克隆工作区保持干净，虚拟环境没有system-site-packages；torch/cv2/transformers/fastapi/onnxruntime均从新环境导入。

精简公开证据见 [JSON记录](WEB-003-fresh-clone-result.json)。原始安装日志、服务日志和完整JSON在本机仓外 `runtime/team-reproduction-20261111/`，未上传个人环境、缓存或私人录像。测试入口显式使用本机已安装的Python3.12和Git LFS可执行文件；这些是安装前提，不是复制原模型环境。

## 自动检查与范围

Web12、仓库22、原契约8、算法16、环境准备6、API12，共76项本地测试通过；网页资源、Git索引和依赖检查通过。新增检查覆盖拒绝错误Python或全局环境、保护已有环境、阻止runtime写入代码库、Windows/POSIX路径、完整模型+API依赖、参考不输入模型、fixture拒绝和全帧要求。

代码已通过GitHub Actions的Web、Repository、Contracts和Video API四个任务。其他成员仍需实际复核摄像头权限、操作流程及其设备性能。当前没有自采训练、自动连续字幕、普遍1–3秒保证或学校部署。
