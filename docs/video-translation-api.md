# 视频到英文 API v2

版本 `2.1.0`，支持完整片段的 ASL 句子翻译及[项目词汇识别](project-vocabulary.md)。原 [v0.1单词标签草案](api-contract.md) 保留。源码边界见 [DEC-002](decisions/DEC-002-web-video-workflow.md)。

请求/响应定义由 [api/schemas.py](../api/schemas.py) 和路由生成，冻结副本为 [OpenAPI v2](../contracts/openapi-v2.json)。运行时同源 `/docs` 和 `/openapi.json` 可查看实际定义。

| 方法与路径 | 行为 |
| --- | --- |
| `GET /api/v2/status` | 模型loading/ready/failed、容量与限制；未完成加载不能提交 |
| `POST /api/v2/translations` | multipart上传，202返回任务；异步处理 |
| `GET /api/v2/translations/{id}` | 任务阶段、已抽取帧数、最终文字或明确错误 |
| `DELETE /api/v2/translations/{id}` | 202请求取消；抽点逐帧检查，正在运行的文字生成结束后丢弃结果 |

POST字段：`video`原始MP4/MOV/WebM文件；`start_ms`、`end_ms`有限毫秒数，`0 <= start < end`，所选区间不超过30秒；`source_type`为 `upload`（默认）或 `recording`。不接受英文参考、目标答案或手写成功词。字段类型校验失败返回422。

`mode=sentence` 是默认值，`mode=vocabulary` 选择词汇分类器。状态中的 `vocabulary.available/labels/revision` 描述本机实际安装的头。选词汇模式且缺少该模型时返回 503。任务返回选定的 `mode`。抽点后，词汇任务进入 `recognizing`。完成时 `decision=recognized` 返回 `label_id` 和原始显示英文，`decision=unknown` 返回空文字、空 label_id，前端提示重新录制。句子模式返回 `decision=translated`。结果的 `model_revision` 是实际权重的 SHA256；词汇推理的 `token_count` 为 0，`generation_seconds` 在该模式记录词级编码与分类耗时。后台只读视频内容和时间范围来预测。

上传限128MiB，multipart整体额外容许1MiB封装；在解析前和写入时都限制实际字节。容器魔数初检后仍须真实FFmpeg解码；不能仅凭文件扩展名通过。最多3个未结束任务，一个worker串行处理，重复上传不会并行争用模型。格式415、超限413、范围422、队列满429、模型未ready503；任务ID不存在或过期404。额外跨站Origin被拒绝403。

任务状态：`uploading → queued → preparing → extracting → translating → completed`，也可进入 `failed`／`cancelled`。progress只有抽点时的 `frames_done`／`frames_total`；不存在可解释的生成百分比。id是随机UUID，不含用户文件名。

完成的result包含 `text`、`sign_language=ASL`、`text_language=en`、模型名称、device、实际帧数与selected_frames、观察质量、timings、真实裁剪范围和警示。真实模型返回 `example_only=false`，测试fixture必须为true，生产前端拒绝把fixture当译文。没有正确率字段；`mean_hand_score`仅为关键点观察得分。

`timings.processing_seconds`从worker领取任务到生成结束，含视频准备、点位抽取和文字生成；`queue_seconds`单列；上传、模型启动和前端轮询另计。前端另计Translate点击到可见结果的耗时。范围有效但不能解码、超帧或观察不足等为任务 `failed`，不是一个成功空句子。

取消为协作式：准备阶段可杀FFmpeg，抽点在下一帧检查；已提交的单次模型生成不能安全强制中断，在完成时丢弃输出。取消queued任务立即删除其临时目录。完成后DELETE也清空服务内存中的结果。文件每任务结束删除，文本默认15分钟过期，具体说明见 [数据生命周期](web-video-workflow.md#数据生命周期与部署边界)。

这是单用户本机原型，没有共享服务器登录与多租户隔离。前端和API同源使用，监听localhost；不要直接暴露到公网。学校静态部署的接入方式须由Web和算法/API组确定，不在本次更改中自动开放CORS或部署。
