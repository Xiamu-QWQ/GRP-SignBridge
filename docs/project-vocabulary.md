# 项目词汇识别 · ASL-20

[打开本机词汇工作台](http://127.0.0.1:4174/#/studio?mode=vocabulary)。运行 `npm run studio`，在 Sign → Text 选择 **Project vocabulary**。展开 **Supported expressions** 可查看本机模型的 20 项英文。导入一段完整动作后点 **Recognize sign**。摄像头模式先预览，点 **Start recording**，三秒倒计时后开始，保存、裁剪后同样点 **Recognize sign**。结果可编辑、确认后加入对话。证据不足时显示 **No vocabulary match**。

## 模型与数据

每段输入表达一个项目词或固定意思，类别由稳定词条 ID 映射到采集组的英文提示。视频先经与训练一致的裁剪、RTMW 133 点提取和四部位预处理。词汇分支加载作者的 [Uni-Sign WLASL Pose ISLR](https://huggingface.co/ZechengLi19/Uni-Sign/blob/eab251b7fe7e8521afc0e67be98add670ea40a0d/wlasl_pose_only_islr.pth)，使用四部位图卷积及其时间特征。全片均值、85% 分位数和前后半段均值组成 3,072 维特征。编码器固定，20 类线性分类头以按类别、来源均衡的岭回归拟合。拒识同时检查第一与第二候选分差、与预测类中心的余弦相似度。这两个量没有概率含义。

本版分类头用 **80 段自采训练录像和 64 条 WLASL train 点位**。公开词条为 Hello、Thank you、Sorry、Please、Drink，按上游标签与项目英文精确匹配。这些映射还没有接受独立的 ASL 变体审查。其他 15 项依靠项目训练录像学习。WLASL 上游权重已用于全部类别的特征提取。How2Sign 句子翻译是工作台另一个模式。

新电脑在本仓运行 `npm run setup`，再激活仓外 Python 环境。默认 macOS/Linux 用 `source ../runtime/unisign-stage-a/.venv/bin/activate`，Windows PowerShell 用 `../runtime/unisign-stage-a/.venv/Scripts/Activate.ps1`。按以下命令准备作者公开权重，通过项目内部渠道取得获准使用的已训练分类头：

```sh
python -m recognition.train_vocabulary prepare
python -m recognition.train_vocabulary install --head "/path/to/private/asl20-head.npz" --sha256 6c3bd3e109053609f59d22cd932dbd48f159a5ae2fed6ac8d056115b4323c076
npm run studio
```

替换示例中的外部文件路径。若服务已运行，先退出再启动。使用自定义运行目录时给训练/安装命令加 `--runtime`，与服务器的 `SIGNBRIDGE_RUNTIME` 一致。只有推理需要公开词级权重（约 1.19 GB）和私有头（约 468 KiB），无需拷贝训练录像或下载 WLASL 全部视频。状态接口会报告是否已装好词汇模型、其 SHA256 和实际支持的词表。

## 复现训练与留出评估

训练命令接受算法组的受限目录。里面的 `video-index.csv` 使用 `clip_id,participant_code,word_id,take_id,intended_label,sha256,decoded_frames`，每个 `poses/<clip_id去扩展名>.npz` 保存 `keypoints,scores,timestamps_ms`。自采缓存来自本项目同一套网页归一化、RTMW 和完整帧配置。此版本的划分器专门检查 2 个录制者编号 × 20 类 × 3 次录制。扩充规模时应创建新划分并保留原评估。

```sh
python -m recognition.train_vocabulary prepare --include-poses
python -m recognition.train_vocabulary train --samples "/path/to/private/samples" --output "/path/to/private/new-run"
python -m recognition.train_vocabulary evaluate --samples "/path/to/private/samples" --output "/path/to/private/new-run"
```

训练先登记所有源片、点位哈希和划分。每词的前两次录制共 80 段用于开发，按录制者编号互换训练/验证。以逐折首选正确数比较“只用自采”和“混合公开训练样本”，并用折外预测与 51 段 WLASL 开发集词表外动作选拒识阈值。模型和阈值写入 `locked-model.json` 后，独立评估命令才读取第三次录制的 40 段特征及另外 33 段公开词表外点位。所有私有逐段结果、分组文件和模型都保存在仓外。

| 2026-11-12 实验 | 结果 |
| --- | --- |
| 录制者互换的开发验证，只用自采 / 混合训练 | 首选 72/80 / **74/80**，选择混合模型 |
| 同一开发验证应用最终拒识阈值 | 74/80 给出文字，其中 69 段正确、5 段错误，另 6 段拒识；开发数据参与选型和阈值选择 |
| 两位已见录制者，各词第 3 次录制 | **40/40** 给出正确英文，每类 2 段；本版拟合、选型和定阈值均未使用这 40 段 |
| 16 个词表外 ASL 词，公开 test 的 33 段 | 22 段拒识，11 段误接收；这些词与校准用词不同 |
| 同样五个公开对应词、同样 10 段留出录像，在五个词中选 | 仅公开样本训练为 10/10，加自采后也是 10/10 |

这 40 段来自同一采集包，早前用于诊断旧 How2Sign 翻译模型。开发时换录制者较容易将 **I understand / I don't understand** 判成 **See you tomorrow**，也有 **I'm hungry / I feel tired** 判成 **Thank you**。隔天重录和新签者还需单独测量。

同一份已锁定的头已安装到本机工作台。从 40 个留出原始 MP4 重新调用真实网页 API，全部使用上传名 `camera.mp4`。后端重新解码、提点，保留 4,273/4,273 帧并给出 **40/40** 正确文字。M4 CPU 热服务下，从 HTTP 提交到客户端轮询获得文字，中位 10.93 秒、P95 14.87 秒、最慢 22.53 秒，38/40 在 15 秒内完成。该时段另有两次交互验收共用队列。浏览器单独导入一段否定表达，保留 124 帧，点击到结果 14.20 秒，正确输出 `I don't understand` 并可加入对话。句子模式公开对照保留 42 帧，实际输出 `Thank you very much.`。

在最终界面另选一段留出的问候录像，手动将起点设为 0.10 秒，确认 2.57 秒的选区，再点 **Recognize sign**。网页隐去原文件名后提交，模型保留选区的 77/77 帧，返回 `Hello`，点击到可见文字共 8.10 秒。这次交互单独计时。

## 在新录像上验收

模型固定后，原两位成员分别隔天录 20 项各一次，再请新成员录每项两次，分开报告这两种场景。加入一些词表外手势，记录被错认的次数。单段可直接走网页。批量验收可在本机已启动的同一个服务上运行：

```sh
python -m recognition.evaluate_videos --video-root "/path/to/new-videos" --manifest "/path/to/new-index.csv" --output "/path/to/private/new-results.jsonl"
```

CSV 表头为 `relative_path,intended_label,duration_seconds`，填写原片的完整视频轨时长；词表外样本的目标英文留空。脚本将每段的上传文件名设为 `camera.mp4`，只在响应返回后核对预期英文，逐段保存实际决策、输出、帧数与耗时。首次采集的新录像应先验收，再决定哪些录像可以加入下一版训练。
