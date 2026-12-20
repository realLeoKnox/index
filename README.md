# Leo's Index

网络工具与常用站点导航。大家可添加链接，添加后所有人可见，无删除入口。

## 构成

- `server.py` — 单文件 Python 标准库后端（无第三方依赖）。默认链接内嵌在文件里；页面 HTML 由后端直接渲染。响应式滚动式布局：Web 端左侧独立液态玻璃分类胶囊、移动端底部玻璃胶囊栏，长按卡片弹出详情预览，亮/暗主题切换（默认暗），点阵物理背景、开屏动画。
- `index.html` — 早期静态版页面，保留作参考。
- `build.py` — 早期构建脚本，保留作参考。

## 运行

```bash
python3 server.py            # 监听 127.0.0.1:8796
python3 server.py --fetch-icons   # 只预抓 favicon 后退出
```

启动时会在后台线程预抓全部链接的 favicon，缓存到 `./icons/`，页面只引用本地 `/icons/<hash>.<ext>`，避免浏览器并发外连。抓不到的站点用字母占位。

## 数据文件（运行时生成，不入仓库）

- `added.json` — 访客通过页面添加的链接（标题/URL/分类/介绍/时间戳）。`POST /api/add` 校验：标题 ≤80、URL ≤500 且 http/https、分类 ≤40、每 IP 每小时 ≤10 次。新链接的 favicon 由服务端抓取（仅公网地址、校验图片魔数与大小）。
- `icons/` — favicon 缓存。

## 部署（systemd 示例）

```ini
[Unit]
Description=Leo's Index nav
After=network.target

[Service]
WorkingDirectory=/opt/index-static
ExecStart=/usr/bin/python3 /opt/index-static/server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

前面再挂一层反向代理或隧道（如 Cloudflare Tunnel）把域名指向 `127.0.0.1:8796` 即可。首页响应带 `Cache-Control: no-store`，改版后刷新即见新版；`/icons/` 长缓存。
