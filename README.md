# SignBridge Web

Team202606 的项目官网和双向交流界面框架。页面以英文呈现，适合课程展示。当前版本按确认后的范围实现页面与交互；识别模型、语音识别和真实 ASL 视频将在后续阶段接入。

## 开始使用

不需要安装依赖。Node.js 20 或以上运行：

```sh
node server.mjs
```

浏览器访问 `http://127.0.0.1:4173`。如本机未配置 Node 命令，本次电脑的内置运行时为：

```sh
/Users/xiamu/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node server.mjs
```

也可以在 `dist` 目录运行任意静态 HTTP 服务。不要直接双击 HTML 使用 `file://` 打开，浏览器可能禁止 ES 模块加载。

## 页面

| 地址 | 内容 |
| --- | --- |
| `#/` | 品牌首页、项目愿景、两种交流方向、路线概览 |
| `#/project` | 项目介绍、双向流程切换、模块架构、范围对照、FAQ |
| `#/studio` | 双向交流工作台，摄像头预览与文本输入 |
| `#/studio?direction=text` | 直接打开文本输入方向 |
| `#/progress` | 六个里程碑、状态筛选、交付物与验收条件 |
| `#/team` | 六位组员、导师、团队信息与协作原则 |

## 已实现的交互

- 响应式导航、当前页面标记、键盘跳转、手机菜单。
- 工作台方向切换、快捷短句、500 字符限制、Ctrl/Command + Enter 发送。
- 明确标注的样例消息与确认步骤；样例不是识别结果。
- 消息历史、删除、复制、TXT 导出、带确认的清空。
- 浏览器支持时可朗读消息；浏览器语音的处理方式取决于浏览器/系统，不承诺离线语音。
- 用户主动授权后的本机摄像头预览，不启用麦克风、不录制、不上传。
- 摄像头拒绝、缺失、被占用、不安全 HTTP 环境等错误提示；离页、切换方向、隐藏标签时释放摄像头。
- 项目流程选项卡、里程碑筛选和详情、FAQ 展开。
- 大字、高对比度、减少动态效果偏好。只持久保存显示偏好，不保存对话。

当前对话存在工作台的内存中，离开工作台或刷新会清空，导出后才有本地文件。页面内已说明这一行为。

## 文件结构

```text
dist/                   可直接部署的完整网站
  index.html            网站外壳、静态课程信息、导航和页脚
  styles.css            全局设计系统、首页、响应式与阅读设置
  pages.css             项目、进度、团队页面样式
  studio.css            工作台样式
  js/app.js             路由、首页、全局弹窗与偏好
  js/pages.js           项目内容、六个里程碑和团队名单
  js/studio.js          工作台渲染和交互生命周期
  assets/               本地图片、字体、品牌图形和字体许可
server.mjs              无依赖本机预览服务
scripts/check.mjs       静态完整性检查
tests/studio.test.mjs    输入与导出安全测试
.openai/hosting.json     Sites 托管标识
```

## 后续接入核心功能

`renderStudio()` 返回工作台 HTML；`mountStudio(root, {notify})` 绑定交互并返回清理函数。主路由在离开页面时调用清理函数。保留这个生命周期，避免摄像头或模型任务泄漏。

建议在 `dist/js/services/` 中实现独立服务，保持以下边界：

1. **识别服务**：输入经过授权的帧/关键点；输出 `{label, confidence, status}`；`status` 区分 `ready`、`unknown`、`error`。将候选结果放入确认区，用户确认后再加入历史。不要复用目前的 `sample` 类型保存真实识别。
2. **手语媒体服务**：输入已确认的文本，输出 `{clips, unsupportedTerms}`。每条素材应包含词条、来源、许可、版本和核验状态。输出区升级为真实播放器后才启用播放/重播。
3. **语音输入服务**：独立权限和错误状态，不随摄像头自动申请麦克风。
4. **持久化/后端**：本版未实现账户、云存储或数据采集。若新增，需同时更新页面中的数据处理说明。

80 词是目标，不是当前覆盖率。模型接入后分别维护词表、识别支持、输出素材、独立测试四类数量。

## 验证

```sh
node scripts/check.mjs
node --test tests/*.test.mjs
```

浏览器验收及已知边界见 `QA.md`；部署说明见 `DEPLOYMENT.md`；图片和字体来源见 `ASSETS.md`。

## 团队

Zhihan Yao、Zheyu Wang、Shuyi Li、Zhinan Zheng、Yunxi Dong、Chongji Zhao。导师：Kian Ming Lim。项目：P03 SignBridge — An AI-Powered Two-Way Sign Language Communication System。
