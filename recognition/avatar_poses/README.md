# 2D 手语动作库

`npm run setup` 将此目录中的姿态与固定上游的 1,917 个动作合并到 `<SIGNBRIDGE_RUNTIME>/sign-production/Pose`。工作台通过同一个动作词库查找全部 1,918 个动作。

## HUNGRY

- 数据来源为 [WLASL v0.3](https://github.com/dxli94/WLASL) 的 `hungry` 条目，视频编号 `28377`，演示视频由 [Start ASL](https://s3-us-west-1.amazonaws.com/files.startasl.com/asldictionary/hungry.mp4) 提供。
- 使用 MediaPipe 的身体与手部关键点模型，经 LiteRT 提取原视频第 24 至 56 帧（从 0 开始计数），再将坐标调整至 SignBridge 虚拟人使用的坐标系。`hungry.json` 包含 33 帧、30 fps 的二维姿态坐标。
- SHA-256 为 `438d0512d2576efb58d6cb9415223cfe937e24df6cd128433c0b4e69b88bfa10`。

使用及再分发该姿态时适用 [WLASL 的学术和计算用途说明](https://dxli94.github.io/WLASL/)及 [C-UDA 1.0](https://github.com/Community-Data-License-Agreements/Releases/blob/main/C-UDA-1.0.md)。再分发时须保留以上署名和条款，并向接收者传递相同的使用条款。
