# 视频翻译API工作区

新电脑先按 [完整组员指南](../docs/team-quickstart.md) 执行 `npm run setup`，再用 `npm run doctor` 和 `npm run test:local` 检查。

已实现v2完整ASL片段到英文服务，与最新dist工作台同源运行。入口 `npm start` 或模型环境 `python -m api.server`；静态预览改用 `npm run web`。

- [运行及数据生命周期](../docs/web-video-workflow.md)
- [v2请求、状态、取消与响应](../docs/video-translation-api.md)
- [生成的OpenAPI](../contracts/openapi-v2.json)
- [跨组决策](../docs/decisions/DEC-002-web-video-workflow.md)

`server.py`负责HTTP与请求限制，`jobs.py`负责单worker和临时任务，`video.py`负责真实裁剪，`schemas.py`定义响应。算法适配在 `recognition/service.py`，复用原Uni-Sign适配器。模型未ready返回503，不返回固定成功词；测试fixture明确标记example_only。

原 [v0.1孤立词草案](../docs/api-contract.md) 未实现，其路径和schema保留，不与v2文字接口混用。Web组与算法/API组需共同复核接口与部署；参与者素材不进Git、日志或外部服务。
