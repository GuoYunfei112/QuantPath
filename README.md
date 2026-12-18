# QuantPath R18

量化研究与开发实习备考。浏览器版支持岗位匹配、按来源组卷、十轮面试、三轮专项追问、复盘与35篇论坛面经。数据为2026年12月15日快照，投递前请核对公告。

## 启动与验证

双击 index.html 或在根目录执行 python3 -m http.server 8080 --bind 127.0.0.1 并访问 http://127.0.0.1:8080/ 。部署时只发布 index.html。无需账号或密钥。前端使用 HTML、CSS、JavaScript 和本机存储，追问由本地规则驱动。论坛新帖和回复不会跨设备同步。PDF 解析组件的许可见 web/vendor。

解压 QuantPath-R18.zip 后，使用 Python 3.11+ 在 web 目录运行 python3 build.py，再将 dist/index.html 复制到根目录。安装 Node 22+ 后在 web 下运行 node test_release.cjs 验证论坛筛选和三轮专项，node test_r17.cjs 验证组卷及记录还原。

## 原有命令行工具

在根目录执行 python3 quantpath.py --jobs --role QD，python3 -m unittest -v 运行独立测试。命令行数据与浏览器快照独立。
