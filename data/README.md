# 数据管理入口

新成员先读 [数据组 Git 与交付指南](../docs/groups/data.md)，按任务建立自己的分支并通过 PR 提交规范、清单和检查结果。

第二组负责词表、数据来源、采集规范、拍摄、质量检查与数据版本。当前 **ASL 80 词是规划目标**；本目录尚未包含已确认词表、真实样本、已完成评估或伦理审批结论。

## 本目录保存什么

| 路径 | 用途 |
| --- | --- |
| `vocabulary.csv` | 受控词表结构；目前只有表头，确认后逐条补充 |
| `manifest.csv` | 样本索引结构；目前只有表头，只能添加经过隐私及发布审查的元数据 |
| `sources/README.md` | 来源、许可和训练/展示权限的登记规范 |
| `splits/README.md` | 按人和源视频分组、验证集/最终测试集隔离的规范 |
| `raw/`、`processed/` | 本地挂载位置的占位目录；仓库只保留 `.gitkeep` |

原始或处理后真人视频、可识别图像、同意签名、身份对照表和受限制的衍生数据，均不得提交到代码库。模型、关键点或特征文件也需要单独判断是否可以发布，不能因为不是原始视频就默认公开。

实际数据、同意材料及身份映射使用团队落实并获批准的私有存储与访问控制。本框架没有建立该存储，也不表示已获得伦理批准。涉及参与者或数据收集的工作，应先确认课程要求的批准及适用许可。

## 表结构约定

`vocabulary.csv`：

- `label_id`：稳定的内部标签编号；改名称不改编号，删除后不复用。
- `asl_gloss`、`display_label`：ASL gloss 与界面显示文字；英文 gloss 不是手语语法或完整动作定义。
- `variant`、`description`：记录采用的变体与动作范围，避免同词异动作混成一个未解释的标签。
- `vocabulary_version`、`status`：词表版本和 `proposed` / `approved` / `retired` 状态。
- `source_id`：对应来源记录的非敏感编号；来源尚未查清时不可填造。

`manifest.csv`：

- `clip_id`：样本唯一编号；裁切、增强结果使用新编号，并保留 `parent_clip_id`。
- `participant_code`：不含姓名、学号等身份的编码；身份映射只放在单独受限存储。编码仍属可能关联个人的元数据，需要发布审查。
- `session_id`、`source_video_id`：拍摄场次和最初源视频编号。
- `leakage_group_id`：用于阻止数据泄漏的分组编号；同一源视频的切片及衍生样本不得跨划分。
- `relative_path`：相对数据根目录的路径；不记录本机绝对路径、私有下载地址、访问令牌或带签名URL。
- `sha256`：该样本文件的实际校验值；文件内容改变后重新计算。
- `qc_status`：`pending` / `accepted` / `rejected` / `quarantined`；`qc_notes_code` 使用预定义问题码，不写参与者身份或敏感自由文本。
- `frame_count`、`fps`、`width`、`height`：从文件实际读取；不要填估计值。
- `vocabulary_version`、`dataset_version`：样本采用的词表与数据版本。
- `split`：`unassigned` / `train` / `validation` / `test`；只能依据已审核的划分方案填写。
- `rights_record_id`、`consent_record_id`：指向受限记录的非敏感编号；不包含签名、联系方式或原始表单。
- `withdrawal_status`：`active` / `pending_review` / `withdrawn`；获准且可使用的样本才可标为 `active`。

不能共享的元数据使用同结构的私有索引管理，公开仓库可以继续只保存表头。空字段或 `unassigned` 不能被解读为已经通过审批或质量验收。

## 建议工作顺序

1. 确认项目伦理批准范围、参与者材料和私有存储访问责任人，记录真实状态。
2. 确认词表与动作定义，先少量试拍，审核采集规范和质量标准。
3. 核实来源、同意及用途权限；正式采集后完成文件校验和质量检查。
4. 发布数据版本前按 [划分规范](splits/README.md) 分组，锁定验证及最终测试用途。
5. 向算法组交付获准使用的数据版本、词表版本、划分版本和接口说明；Web组使用经过展示授权的素材。

版本、权限、撤回与交付责任详见 [数据治理](../docs/data-governance.md)。
