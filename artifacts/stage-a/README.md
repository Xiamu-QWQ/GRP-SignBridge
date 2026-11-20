# Stage-A 公开模型与ASL视频

2026-11-05按用户要求，将已经下载并验证的资源迁入本代码仓库。这里只包含固定公开模型和三个How2Sign训练片段，不存放自采参与者材料。

```text
artifacts/stage-a/
├── assets/
│   ├── how2sign_pose_only_slt.pth   # 完整ASL翻译模型，含mT5参数
│   ├── mt5-base/                  # 模型配置和tokenizer
│   └── pose/
│       ├── yolox_tiny.onnx        # 检测画面中的人
│       └── rtmw_lightweight.onnx  # 提取133个全身关键点
└── samples/
    ├── manifest.json             # 原始英文标签、来源、哈希
    └── *.mp4                     # 三个真实ASL训练片段
```

7个二进制文件使用Git LFS：翻译checkpoint、两个ONNX、SentencePiece tokenizer和三个MP4，合计1,343,457,087字节。小型配置和样本清单作为普通文本管理。原下载ZIP仅作本地归档，被Git忽略；有完整ONNX即可推理。虚拟环境、官方源码及运行输出仍保存在仓外。

文件来源、固定revision、字节数和SHA256以 [资产锁定清单](../../recognition/configs/stage-a-assets.json) 为准。推理前逐文件校验，Git索引检查只接受匹配的LFS指针，避免把1.19GB模型直接写进Git历史。新电脑安装Git LFS后执行 `git lfs pull`；尚未共享资产提交时可按 [准备命令](../../docs/stage-a-reproduction.md) 下载固定版本。

三个样本来自How2Sign公开镜像，原始标签与固定Uni-Sign `labels.train` 匹配。只用于功能复现，不是独立准确率测试。模型CC BY-NC 4.0、How2Sign非商业研究条款及点位模型各自条款继续适用；存入仓库不改变其许可。参见 [来源记录](../../NOTICE.md) 和 [实际实验](../../docs/experiments/EXP-001-asl-stage-a.md)。

运行入口：`python -m recognition.stage_a infer --device auto`。输入、处理、模型和输出的对应关系见 [代码流程图解](../../docs/code-flow.md)。
