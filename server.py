#!/usr/bin/env python3
"""
研究库静态网站服务器（带 UTF-8 支持 + 动态文件列表 API）
"""

import http.server
import socketserver
import os
import json
from pathlib import Path
from urllib.parse import unquote

BASE_DIR = "/home/okman/研究库/3_Permanent"

class UTF8HTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """自定义处理器，为文本文件添加 UTF-8 字符集"""

    def guess_type(self, path):
        mime_type = super().guess_type(path)
        if mime_type.startswith('text/'):
            mime_type += '; charset=utf-8'
        return mime_type

    def do_GET(self):
        self.path = unquote(self.path)
        if self.path.startswith('/api/files'):
            self.handle_api_files()
        elif self.path.startswith('/api/search'):
            # 解析查询参数
            from urllib.parse import urlparse, parse_qs
            parsed = urlparse(self.path)
            params = parse_qs(parsed.query)
            query = params.get('q', [''])[0]
            limit = int(params.get('limit', [10])[0])
            self.handle_api_search(query, limit)
            return
        else:
            return super().do_GET()

    def handle_api_files(self):
        """返回研究库文件结构的 JSON（从 nav.json 动态加载）"""
        nav_path = os.path.join(BASE_DIR, "nav.json")
        sections = []

        # 定义 emoji 图标映射（根据文件夹名自动匹配）
        ICON_MAP = {
            "投资体系": "💰",
            "方法论": "📐",
            "阅读笔记": "📖",
            "战略情报": "🎯",
            "行业报告": "🏢",
            "机会矩阵": "📊",
            "简版摘要": "📄",
            "碎片素材归档": "🗃️",
            "知识体系": "🧠",
            "专题研究": "🔬",
            "产品需求": "💡",
            "综合洞察": "💎",
            "briefings": "📰",
            "memory": "🧠",
            "其他": "📁",
        }

        try:
            with open(nav_path, 'r', encoding='utf-8') as f:
                nav_data = json.load(f)
        except Exception as e:
            # 回退到旧逻辑（硬编码）
            print(f"⚠️ nav.json 加载失败: {e}，使用硬编码逻辑")
            self.handle_api_files_legacy()
            return

        # 遍历 nav.json，转换为 sections 格式
        for category_node in nav_data:
            title = category_node.get("title", "未知")
            children = category_node.get("children", [])

            # 收集该分类下的所有 links
            links = []
            for child in children:
                child_title = child.get("title", "")
                for item in child.get("items", []):
                    # 构建 server.py 兼容的 link 对象
                    links.append({
                        "name": item["title"],
                        "path": f"3_Permanent/{item['path']}"
                    })

            if links:
                # 按名称排序
                links.sort(key=lambda x: x["name"])
                sections.append({
                    "id": title.lower().replace(" ", "_"),
                    "title": title,
                    "icon": ICON_MAP.get(title, "📄"),
                    "links": links
                })

        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps({"sections": sections}, ensure_ascii=False).encode('utf-8'))

    def handle_api_files_legacy(self):
        """回退：旧版硬编码导航生成（保持原有逻辑不变）"""
        sections = []

        # 1. 行业报告
        reports = []
        for f in os.listdir(BASE_DIR):
            if f.endswith('.md') and '深度研究报告' in f:
                base = f.split('深度研究报告')[0].strip('_').strip()
                if base.startswith('中国'):
                    base = base[2:]
                if '医疗美容' in base:
                    base = '医美行业'
                name = base + '深度研究报告'
                reports.append({"name": name, "path": f"3_Permanent/{f}"})
        if reports:
            sections.append({"id": "reports", "title": "行业深度报告", "icon": "🏢", "links": sorted(reports, key=lambda x: x['name'])})

        # 2. 简版摘要
        summaries = []
        sum_dir = os.path.join(BASE_DIR, "简版摘要")
        if os.path.exists(sum_dir):
            for f in os.listdir(sum_dir):
                if f.endswith('.md') and '简版摘要' in f:
                    base = f.split('简版摘要')[0].rstrip('_')
                    name = base + '简版摘要'
                    summaries.append({"name": name, "path": f"3_Permanent/简版摘要/{f}"})
        if summaries:
            sections.append({"id": "summaries", "title": "简版摘要", "icon": "📄", "links": sorted(summaries, key=lambda x: x['name'])})

        # 3. 机会矩阵
        matrices = []
        mat_dir = os.path.join(BASE_DIR, "机会矩阵")
        if os.path.exists(mat_dir):
            for f in os.listdir(mat_dir):
                if f.endswith('.md') and '机会矩阵' in f and '模板' not in f:
                    base = f.split('机会矩阵')[0].rstrip('_')
                    if base.endswith('行业'):
                        base = base[:-2]
                    name = base + '机会矩阵'
                    matrices.append({"name": name, "path": f"3_Permanent/机会矩阵/{f}"})
        if matrices:
            sections.append({"id": "matrices", "title": "机会矩阵", "icon": "📊", "links": sorted(matrices, key=lambda x: x['name'])})

        # 4. 战略框架
        frameworks = []
        framework_files = [
            ("决策框架_进入新市场的10个检查点_2026-03-15.md", "10个检查点"),
            ("战略原则_高确定性机会的5个特征_2026-03-15.md", "5大特征"),
            ("战略原则_跨行业协同的3种类型_2026-03-15.md", "3种协同类型"),
            ("投资组合建议_根据风险偏好配置_2026-03-15.md", "投资组合建议"),
            ("高优先级赛道总表_2026-03-15.md", "高优先级赛道总表"),
        ]
        for fname, title in framework_files:
            if os.path.exists(os.path.join(BASE_DIR, fname)):
                frameworks.append({"name": title, "path": f"3_Permanent/{fname}"})
        if frameworks:
            sections.append({"id": "frameworks", "title": "战略框架与决策工具", "icon": "🧭", "links": frameworks})

        # 5. 方法论
        methodologies = []
        meth_dir = os.path.join(BASE_DIR, "方法论")
        if os.path.exists(meth_dir):
            for f in sorted(os.listdir(meth_dir)):
                if f.endswith('.md'):
                    name = f
                    if name[:10].count('-') == 2 and (len(name) > 10 and name[10] == '_'):
                        name = name[11:]
                    name = name.replace('.md', '').replace('_', ' ')
                    methodologies.append({"name": name, "path": f"3_Permanent/方法论/{f}"})
        if methodologies:
            sections.append({"id": "methodologies", "title": "方法论", "icon": "📐", "links": methodologies})

        # 6. 跨行业洞察
        cross_files = []
        cross_main = "跨行业协同机会与高价值战略洞察_2026-03-15.md"
        if os.path.exists(os.path.join(BASE_DIR, cross_main)):
            cross_files.append({"name": "协同洞察全文", "path": f"3_Permanent/{cross_main}"})
        if os.path.exists(os.path.join(BASE_DIR, "跨行业协同机会图谱.mermaid")):
            cross_files.append({"name": "协同图谱（Mermaid）", "path": f"3_Permanent/跨行业协同机会图谱.mermaid"})
        if cross_files:
            sections.append({"id": "cross", "title": "跨行业协同洞察", "icon": "🔗", "links": cross_files})

        # 7. 英文资产
        english = []
        en_files = [
            "Investor_Summary_OnePager_EN_2026-03-16.md",
            "Decision_Framework_10_Checkpoints_EN_2026-03-16.md",
            "PPT_Deck_Outline_EN_2026-03-16.md"
        ]
        for f in en_files:
            if os.path.exists(os.path.join(BASE_DIR, f)):
                name = f.replace('_EN_', ' (EN) ').replace('.md', '').replace('_', ' ')
                english.append({"name": name, "path": f"3_Permanent/{f}"})
        if english:
            sections.append({"id": "english", "title": "English Assets", "icon": "🌍", "links": english})

        # 8. 专项商业计划
        projects = []
        for f in os.listdir(BASE_DIR):
            if f.endswith('.md') and f.startswith('专项商业计划_'):
                display_name = f[len('专项商业计划_'):].replace('.md', '').replace('_', ' ')
                projects.append({"name": display_name, "path": f"3_Permanent/{f}"})
        if projects:
            sections.append({"id": "projects", "title": "专项商业计划", "icon": "🚀", "links": sorted(projects, key=lambda x: x['name'])})

        # 9. 每日简报
        briefings = []
        brief_dir = os.path.join(BASE_DIR, "briefings")
        if os.path.exists(brief_dir):
            files = sorted([f for f in os.listdir(brief_dir) if f.endswith('.md')], reverse=True)
            for f in files[:10]:
                date = f.split('_')[-1].replace('.md', '')
                briefings.append({"name": f"简报 {date}", "path": f"3_Permanent/briefings/{f}"})
            if len(files) > 10:
                briefings.append({"name": "浏览所有历史简报", "path": f"3_Permanent/briefings/"})
        if briefings:
            sections.append({"id": "daily", "title": "每日战略简报", "icon": "📰", "links": briefings})

        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps({"sections": sections}, ensure_ascii=False).encode('utf-8'))

    def handle_api_search(self, query, limit=10):
        """全文搜索接口 (GET /api/search?q=xxx&limit=10)"""
        if not query or len(query.strip()) == 0:
            self.send_response(400)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps({"error": "缺少查询参数 q"}).encode('utf-8'))
            return

        query_lower = query.lower()
        results = []
        base_path = Path(BASE_DIR)

        # 遍历所有 .md 文件（排除 logs、.git 等）
        for md_file in base_path.rglob("*.md"):
            # 跳过日志、备份、索引文件
            if any(part in md_file.parts for part in ['logs', '.git', 'nav.json', 'INDEX.md']):
                continue
            # 只处理文件，大小限制（跳过超大文件，如完整数据集）
            try:
                if md_file.stat().st_size > 5 * 1024 * 1024:  # >5MB 跳过
                    continue
            except:
                continue

            try:
                with open(md_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                # 检查是否匹配
                if query_lower in content.lower():
                    # 生成摘要片段
                    idx = content.lower().find(query_lower)
                    start = max(0, idx - 100)
                    end = idx + 100 + len(query)
                    snippet = content[start:end].replace('\n', ' ').strip()
                    if len(snippet) > 200:
                        snippet = snippet[:200] + '...'
                    
                    # 相对路径
                    rel_path = str(md_file.relative_to(base_path))
                    
                    # 文件名作为标题
                    name = md_file.stem
                    
                    results.append({
                        "name": name,
                        "path": rel_path,
                        "snippet": snippet
                    })
            except Exception as e:
                # 静默跳过单个文件错误
                continue
            
            if len(results) >= limit:
                break

        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps({"query": query, "count": len(results), "results": results}, ensure_ascii=False).encode('utf-8'))

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        super().end_headers()

def run_server(port=8082, directory="/home/okman/website"):
    os.chdir(directory)
    with socketserver.TCPServer(("", port), UTF8HTTPRequestHandler) as httpd:
        print(f"🚀 研究库网站服务已启动")
        print(f"📍 端口: {port}")
        print(f"🌐 访问: http://localhost:{port}")
        print("按 Ctrl+C 停止")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 服务器已停止")

if __name__ == "__main__":
    run_server()
