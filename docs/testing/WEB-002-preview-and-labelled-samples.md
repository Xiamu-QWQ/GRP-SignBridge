# WEB-002：摄像头预览与手动开始录制

2026-11-08，用户指出进入摄像头就倒计时不方便准备；现改为 `idle → requesting → preview → 用户Start recording → countdown → recording → saving → 人工裁剪`。保存及裁剪后的真实v2接口保持一致，没有替换模型或修改权重。

验证结果：

- Web12项测试通过。包括预览等待120秒不会出现倒计时/录制、只有手动开始才倒计时三秒、重复点击不创建第二个倒计时，以及取消、迟到权限返回与轨道清理。
- 浏览器通过合成摄像头检查预览持续保持、独立Start按钮、手动倒计时、保存后自动弹出裁剪、停止轨道及Use this clip；8.46秒合成录制可以正常进入裁剪，没有新增JS错误。合成画面不用于ASL效果评价。
- 仓库22项测试通过。根目录视频例外限清单里的平铺MP4，其他私人视频、越界路径和模型仍被拒绝。
- 新 [test_videoSample](../../test_videoSample/README.md) 有14段完整发布句子文件，986帧、约37.88秒、8.92MiB；全部完整解码、文件SHA256与提供方一致。只改文件名，没有本地再切片。原英文及源时间保留在清单；语义和手语边界仍待熟练者认证。
- 从新目录经真实API提交 `Thank you very much.mp4`，42/42帧保留，模型输出 `Thank you very much.`。这是train样本功能检查，不是对全部14段的准确率结论。原始记录在仓外 `runtime/unisign-stage-a/web-qa/20261108-labelled-sample-check.json`。
- `npm run studio -- --no-open` 已检查可复用正在运行的本机服务；启动器在4174提供测试入口，正常使用自动打开默认浏览器。首次环境准备在README顶部说明，Windows步骤尚未实测。

预览按钮截图在仓外 `runtime/unisign-stage-a/web-qa/camera-preview-manual-start.jpg`。正常服务不开放合成QA路由；当前没有部署学校服务器、开放公网或新增外部视频处理。

原极短视频与上下文测试包均保留，未修改参考或旧运行结果。新样本先按源英文选定，再做功能测试；一个单词Hello对应较长多动作的候选为避免标签范围不清未纳入，排除依据与原文件保留在仓外curation，未按模型得分筛选。
