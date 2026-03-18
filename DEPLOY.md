# 🌐 研究库静态网站部署指南

## 快速启动（临时）

```bash
cd /home/okman/website
./start.sh
# 访问: http://localhost:8080
```

按 `Ctrl+C` 停止服务器。

---

## 永久运行（systemd 用户服务）

### 启用服务
```bash
systemctl --user daemon-reload
systemctl --user enable research-website.service
systemctl --user start research-website.service
```

### 查看状态
```bash
systemctl --user status research-website.service
```

### 停止/重启
```bash
systemctl --user stop research-website.service
systemctl --user restart research-website.service
```

---

## 访问方式

- **本地访问**：`http://localhost:8080`
- **局域网访问**：`http://<本机IP>:8080`（确保防火墙允许 8080 端口）
- **通过 OpenClaw 转发**（如有公网域名/端口转发）

---

## 目录结构

```
/home/okman/website/
├── index.html        # 导航首页
├── css/
│   └── style.css     # 样式
├── start.sh          # 启动脚本
└── （通过相对链接访问研究库内容）
    ↳ ../3_Permanent/
        ├── 行业报告/
        ├── 简版摘要/
        ├── 机会矩阵/
        ├── briefings/
        └── ...

```

---

## 注意事项

- 网站内容为**只读**，不提供编辑功能。
- 所有 Markdown 文件将在浏览器中显示为纯文本；如需渲染，建议使用 Markdown 查看器插件或转换为 HTML。
- 每日战略简报由 `daily-strategic-briefing.py` 自动生成到 `3_Permanent/briefings/`，网站自动包含最新链接。
- 如需修改端口，在 `start.sh` 或 `research-website.service` 中更改 `8080` 为其他端口。

---

## 安全建议

- 若需公网访问，请添加 HTTP 基本认证（可使用 `python3 -m http.server --bind 127.0.0.1` 限制本地访问）。
- 或在反向代理（如 Nginx、Caddy）后配置 HTTPS 与访问控制。

---

*部署时间：2026‑03‑16*  
*维护：弘一（AI Assistant）*
