# 日常ASL连续短句数据

完整的拍摄、标注、划分和混合训练标准见 [建库方案](../../docs/dataset-plan.md)。本目录保存可以共享的候选表达与空模板，不代表已有采集、语言核验、人员批准或训练结果。

| 文件 | 用途 |
| --- | --- |
| [sentence-catalog.v0.1.proposed.json](sentence-catalog.v0.1.proposed.json) | 30条日常语义提示、首批10条清单，以及6条项目微调留出的新组合；所有ASL复核均待完成 |
| [video-manifest.template.json](video-manifest.template.json) | 视频身份、来源、时间范围、质量、用途和划分的字段说明 |
| [utterance.template.json](utterance.template.json) | 逐句英文、毫秒边界、动作变体和语言复核的字段说明 |

这两份模板有 `template_only=true` 和空值，不能直接送进训练，也不能把清单英文自动复制成视频真值。采集后用实际视频信息填充 `record` 对应字段，真实索引写成 `video_manifest.jsonl`，逐句标注写成 `utterances.jsonl`；每行只保存实际记录对象。真实参与者索引、素材、点位、同意及身份映射留在获准的仓外存储，按 [数据治理](../../docs/data-governance.md) 管理。

原词级 [vocabulary.csv](../vocabulary.csv)、[manifest.csv](../manifest.csv) 不更改；句子需要通过核验后的词条ID关联，不能把整句塞进单个 `label_id`。当前模板和JSONL格式是待数据组／算法组共同复核的交付提议，尚未有训练加载器读取它们。

开工顺序：先分配签者用途，核验10条完整ASL表达；6人方案从拟训练人员选3人、分两场采60段，总人数不足时缩减试采并保留测试签者。逐条核对技术与语言，再扩到30条、3–6人、每人每条3次。按签者和源视频分配train／validation／test，留出签者的长视频和组合视频也不能进入训练。
