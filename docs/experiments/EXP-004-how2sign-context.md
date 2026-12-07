# EXP-004 完整原片与上下文段落检查

2026-11-07按用户后续要求，用完整ASL原片提取包含目标表达的连续多句段落，检查之前的低表现是否仅来自极短切片。新增数据与旧16段分别保存，本次不训练或修改模型权重。

## 数据与方法

[上下文测试包](../../data/public/how2sign-context/README.md)包含7段完整公开train原片，合计1,268,901,386字节；从单一原片真实时间轴提取8个连续段落，合计33,647,353字节。段落时长7–20.917秒，168–502帧；原片保留供回看，不能将其与段落样本混为相同输入。

来源为固定How2Sign原始录制镜像与官网重对齐英文，完整成员尺寸和CRC32核对后锁定SHA256，提取使用FFmpeg 9.0／imageio-ffmpeg 0.8.1，H.264 CRF18、原画幅／时序、去音轨。没有拼接短片、复制帧或减速。参考英文仅按真实源时间段组合官方已有句子，不作为模型输入。

推理入口允许1024帧预算，旧默认仍为256。该数据包明确要求全帧，预算不足时拒绝运行，实际解码若超过预算也拒绝抽样。调用时指定 `--max-frames 1024 --max-new-tokens 256`，原模型结构、How2Sign checkpoint、CPU float32和beam=4保持。权重SHA256仍为 `1bfd5f3312f04e4736f0a52f4ef9535916e6de9676a2a0d00c708748683fb00d`。

## 实际预检

运行：

```sh
../runtime/unisign-stage-a/.venv/bin/python -m recognition.stage_a infer --sample-manifest data/public/how2sign-context/manifest.json --device cpu --max-frames 1024 --max-new-tokens 256 --limit 2
```

报告：仓外 `runs/20261107T072407Z-cpu-float32/result.json`。C002实际359帧，C008实际205帧，均全量送入，未随机抽帧或只取开头。两段均执行完成，不等于翻译全部正确。

### C002 问候与自我介绍

参考：

> How are you? Jeff Klein here vodka connoisseur and resident bartender here at Beak's Old Florida in St. Petersburg. And I'm going to tell you about the best Smirnoff vodka.

实际输出：

> My name is Jeff Klein vodka connoisseur and owner of Beak's Old Florida Smirnoff vodka and I would like to talk to you about the best Smirnoff vodka.

14.958秒视频，片段处理36.570秒，不含启动。较旧0.417秒输入的Good，主题和名字更贴近完整段落；但漏掉How are you、地点，并把resident bartender变成owner，仍有明确语义错误。不能将它记为整段正确。

### C008 理解与后续表达

参考：

> I understand that, I just don't do it. I paint the way I feel intuitively that I should go.

实际输出：

> I understand that you do it, and I paint the way I feel intuitively that I should go.

8.542秒视频，片段处理21.024秒，不含启动。输出不再是旧错位切片的One, two, three, four，而是接近当前段落；但把I just don't do it变成you do it，否定和人称改变，属于关键错误。仍须结合原始ASL复核，不能只看文字相似就判成功。

## 检查与结论

- 7个完整原片核对成员大小／CRC32并保存本地SHA256；8个段落全部解码通过，源时间和完整英文已登记。
- `stage_a verify --sample-manifest data/public/how2sign-context/manifest.json` 通过。
- 15项识别边界检查通过，包含1024帧CLI与完整611帧保留；默认256帧调用此包实际被拒绝，未创建一个悄悄抽样的运行。
- 现有全部旧输入与结果保留，逐条分析见 [EXP-003](EXP-003-how2sign-daily-error-analysis.md)。

完整上下文能够排查旧片丢失信息的影响，但这两例仍存在否定、人称、角色和漏句问题，不能把全部错误归因于视频太短。基座主要针对句子片段训练，段落输入是新的诊断条件，单纯增大帧数／生成上限不等于获得段落翻译能力。其余6段完成数据检查，未声称全部已推理或正确。本轮不构成独立准确率、15秒连续目标或适配训练验收。

用户随后完整运行8段，报告 `20261107T073447Z-cpu-float32`。全部逐条复核及完整单句对照见 [EXP-005](EXP-005-context-full-review.md)；上面两段预检记录保持原样，不将后续运行混入本次预检。
