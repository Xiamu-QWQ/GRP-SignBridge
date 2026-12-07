# 从ASL视频到文字：当前代码主流程

阶段A已经实现本地单片段推理。输入为做出连续ASL表达的MP4，输出为模型生成的英文句子及可检查的JSON报告。摄像头持续输入、分段拼接和Web API尚未实现，约15秒仍是后续验收目标。

```mermaid
flowchart TD
    V[ASL视频 MP4] --> D[OpenCV逐帧解码 保留时间戳]
    D --> P[YOLOX检测人 RTMW提取133点]
    P --> N[点位归一化 低置信度遮罩 保留时间顺序]
    N --> B[身体9点]
    N --> L[左手21点]
    N --> R[右手21点]
    N --> F[面部18点]
    B --> G[Uni-Sign 空间与时间图卷积]
    L --> G
    R --> G
    F --> G
    G --> E[四路特征拼接1024维 投影到768维]
    E --> T[mT5 生成英文tokens]
    T --> O[解码成文字 保存result.json]
```

| 阶段 | 主要函数 | 数据变化 |
| --- | --- | --- |
| 输入与编排 | `recognition/stage_a.py::main / infer` | 选择锁定公开视频或 `--video`，校验资源身份，创建独立运行目录 |
| 视频与点位 | `unisign_adapter.py::load_pose_model / extract_pose` | 每帧图像 → `keypoints[T,1,133,2]`、`scores[T,1,133]`、`timestamps_ms[T]` |
| 数据预处理 | `load_preprocessing / preprocess_pose` | 复用上游 `load_part_kp / crop_scale`；点位分四组，身体尺度归一化，双手相对各自手腕，面部相对锚点；低于阈值的点清零 |
| 模型推理 | `load_translation_model / translate` | 四组 `[1,T,点数,3]` 序列 → Uni-Sign时空特征 → mT5英文tokens；3代表x、y、置信度 |
| 结果输出 | `stage_a.py::infer` 内 `save` | tokens解码成字符串，保存译文、参考（如有）、模型身份、参数、分项时间与失败信息 |

这里的YOLOX负责找人，RTMW负责手指／身体／面部定位，Uni-Sign与mT5负责理解时间序列并翻译成句子。mT5输入的是姿态编码特征，不是把孤立词标签交给聊天API补句子。参考英文只写入报告，不作为推理答案传给模型。

```text
signbridge/
├── recognition/
│   ├── stage_a.py                # 命令行入口、资源准备、流程编排、报告
│   ├── unisign_adapter.py        # 解码、点位、预处理、模型加载和生成
│   ├── configs/stage-a-assets.json # ASL任务、上游版本、资源哈希
│   └── requirements-stage-a*.txt # 推理环境
├── artifacts/stage-a/            # 仓内公开模型、tokenizer、3个ASL视频
├── tests/recognition/            # ASL、时序、空输入及点位质量边界
├── api/                         # 已有契约；真实服务待实现
└── dist/                        # 已有Web原型；尚未接入该推理流程

../runtime/unisign-stage-a/
├── .venv/                       # 独立Python环境
├── upstream/Uni-Sign/            # 固定commit的原始模型结构／预处理源码
└── runs/<UTC时间>-<设备>-<精度>/
    ├── result.json              # 真正的模型译文及运行记录
    ├── sample-1-pose.npz         # 点位、置信度和时间戳
    └── sample-1-preview.jpg      # 原视频诊断帧
```

以自我介绍样本为例：2.583秒视频共62帧 → `[62,1,133,2]` 点位 → 四组输入 `[1,62,9/21/21/18,3]` → 英文 `My name is Dr. Art Bowler.`。2026-11-05迁移后CPU实际重跑输出相同，片段处理6.701秒，不含启动。其余样本含动作句义偏差，见 [EXP-001](experiments/EXP-001-asl-stage-a.md)。

复现命令、资产路径参数和环境边界见 [运行说明](stage-a-reproduction.md)。后续增加连续处理时，在视频输入与模型之间加入持续点位缓存和句界缓冲，在输出之后增加按片段修订与拼接；当前四个计算阶段继续复用。
