# 孤立词视频预测接口草案

契约版本 `0.1.0`。本目录用于两组提前联调，**本页所述v0.1接口尚未实现**。API 技术栈由第一组、第三组通过 Issue/决策记录确认；以下约定变化需同步 schema、示例和客户端。

连续 ASL到文字的会话与分段结果规划见 [算法实施方案](algorithm-plan.md) 和 [DEC-001](decisions/DEC-001-continuous-asl-route.md)。本页及当前 schema/OpenAPI 仍定义 v0.1 单词标签接口，本页未扩大下述输入限制。现有完整ASL片段翻译另见 [v2文字接口](video-translation-api.md)，不沿用此标签响应。

## 请求

`POST /api/v1/predict`，`multipart/form-data`，字段 `video`。

首轮建议上限：一个视频、MP4、最大 20 MiB、最长 10 秒。上述是待实现和实测的初始限制；后端需按实际解码内容校验格式、大小、时长和像素上限，不能只相信扩展名或 Content-Type。手机转码流程由数据组和 API 组先做小样验证。

## 响应

统一结构定义于 [JSON Schema](../contracts/prediction-result.schema.json)，端点定义于 [OpenAPI 草案](../contracts/openapi.json)。

| HTTP | status | label/text | 含义 |
| --- | --- | --- | --- |
| 200 | `recognized` | 有值 | 模型给出候选词，仍由用户确认 |
| 200 | `unknown` | `null` | 当前策略未给出可用候选；不是未知动作检测已验证的保证 |
| 400/413/415/422 | `error` | `null` | 请求、容量、格式或视频内容不合要求 |
| 503 | `error` | `null` | 预测服务或模型未就绪 |
| 500 | `error` | `null` | 内部失败，客户端只见通用原因和 request_id |

字段 `model_version` 未加载时为 `null`；`score` 是模型内部得分或 `null`，不能直接当作正确率或可靠概率展示。只有经验证且版本化的阈值策略才能用于拒识。

示例是纯手写 fixture，标明 `example_only: true`：

- [recognized](../contracts/examples/recognized.json)
- [unknown](../contracts/examples/unknown.json)
- [service unavailable](../contracts/examples/unavailable.json)

真实响应必须将 `example_only` 设为 `false`。客户端不得把示例模式的消息记录为识别结果。错误详情不回传堆栈、参与者文件名、私有路径或凭据。

## 测试与数据处理

接口实现后至少测试空请求、空文件、格式不支持、超限、解码失败、模型不可用、正常识别和不确定结果；与 REQ-01/04/06 关联。错误请求的具体 HTTP 状态在实现 Issue 中确认，不由前端猜测。

后端默认仅为当前请求处理视频；是否保存、日志中记录哪些内容及清理方式必须按实际方案说明。参与者数据不经仓库或 CI 上传；外部服务处理需另行核实批准范围。这个文档不是数据采集或传输的授权。
