# EXP-002 How2Sign日常公开片段入口检查

- 日期：2026-11-07。
- 用途：为用户手动运行测试准备真实视频、原始英文和显式清单，检查入口；不是独立准确率或连续延迟验收。
- 数据：[日常测试包](../../data/public/how2sign-daily/README.md)，16段均为官方train；候选在模型推理前按源标注选定，原文未改写。
- 模型：沿用固定How2Sign checkpoint，SHA256 `1bfd5f3312f04e4736f0a52f4ef9535916e6de9676a2a0d00c708748683fb00d`；CPU float32，627个state项严格恢复。

## 来源与筛选

官网train／val／test重对齐标注逐字节核对镜像，合计35,263行。在30条提议语句中，词面完整匹配仅有Hello、How are you、Are you ready三条。本包包含这三条的6个视频，以及10个明确标记的问候变体或相关上下文；其余缺口见 [coverage.json](../../data/public/how2sign-daily/coverage.json)。

ZIP源中的部分旧句子片段极短，抽查Hello片段仅有休息姿态。改用可取得的9个重对齐视频，按提供方LFS SHA256和尺寸校验，其余7段仍标原始切片／边界待复核。所有16段完整解码通过；语言和边界尚未由熟练ASL使用者逐条认证。

## 保留的实际运行

第一轮旧切片入口报告：仓外 `runs/20261107T064217Z-cpu-float32/result.json`。前四段结果如下，作为边界问题证据保留：

| ID | 原始英文 | 实际输出 |
| --- | --- | --- |
| D001 | Hello. | That's good. |
| D002 | Hello! | Hi! |
| D003 | Hi. | That's good. |
| D004 | How are you? | My name is Robert Segundo. |

旧清单快照和被替换文件保存在仓外 `curation/how2sign-daily/original-source-manifest.json` 与 `original-sentence-clips/`；不覆盖旧报告，也不将上述输出当作正确。

第二轮在替换后只运行前三个问候片段，报告 `runs/20261107T064635Z-cpu-float32/result.json`：

| ID | 原始英文 | 实际输出 | 片段处理 |
| --- | --- | --- | ---: |
| D001 | Hello. | Hi! | 1.655秒 |
| D002 | Hello! | Hi! | 1.178秒 |
| D003 | Hi. | Hi. | 1.617秒 |

片段时间不含启动，问候词面与语义分开理解，不能据此报告准确率或15秒连续目标达标。其余片段仅完成文件及解码校验，未声称全部推理正确。入口会打印逐条reference／prediction并保存失败，参考句不传给生成模型。

## 检查

- 16段公开文件大小／SHA256校验及完整解码通过。
- `stage_a verify --sample-manifest data/public/how2sign-daily/manifest.json` 通过。
- 14项识别输入／语言／资源边界测试通过，含原文不被目标提示替换、路径边界、文件篡改和split保留。
- 20项仓库保护测试通过，含新的公开测试包LFS登记范围。

模型、数据、adapter、清单身份与具体分项时间以原始JSON报告为准。用户随后已完整运行16段，报告为 `20261107T065108Z-cpu-float32`，逐条结论见 [EXP-003](EXP-003-how2sign-daily-error-analysis.md)；又要求改测 [完整上下文](../../data/public/how2sign-context/README.md)。没有训练、提交、推送或远端上传。
