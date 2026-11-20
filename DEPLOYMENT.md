# 部署说明

## 学校服务器

指定地址：`http://csubuntu.nottingham.edu.cn/~Team202606/`。校园外可能需要学校 VPN/VDI。网站使用相对资源路径和 hash 路由，支持此类用户子目录，无需 Apache rewrite 或 Node 后端。

正式上传的内容仅为 `dist/` 内的文件，通常放入团队账户的 `public_html/`。不上传项目工作文档、`.git`、本地测试、配置凭据或其他课程资料。先检查和备份已有网站，再更新；本次远端实际结果记录在交付记录中。

学校地址使用 HTTP，因此浏览器通常不开放真实摄像头。页面会给出明确说明。完整录制需要HTTPS或localhost，翻译另需Python模型后端；只上传dist不会提供该服务，界面会显示服务离线。

## Sites

`.openai/hosting.json` 固定项目标识，`static.directory` 为 `dist`。新建 Site 默认私有；学校地址和 Sites 地址是两个独立部署，不应把私有预览地址当作课程提交地址。

## 更新和验收

1. 修改代码后运行 `node scripts/check.mjs` 和 `node --test tests/*.test.mjs`。
2. 用 `npm run web` 检查静态页面；完整视频翻译按 [运行说明](docs/web-video-workflow.md) 使用 `npm start` 联调。
3. 上传 `dist/` 内容，保留目录结构。
4. 实际打开部署地址，检查团队信息和静态资源，并从首页进入工作台。
5. 按课程要求维持指定地址可用至 2027 年 6 月。网站没有自动维护或定时监控任务。

不要把学校账户密码、AI API 密钥或其他凭据写进静态 JavaScript。未来需要外部服务的功能应通过有权限控制的后端调用。
