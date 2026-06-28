# DjangoBlog + Firefly 双前端博客系统 · DeepSeek AI 赋能

一款基于 Python 的个人博客系统，采用 **"一后端双前端"** 架构：DjangoBlog 提供内容管理后台与完整前端页面，Firefly（Astro 静态站点）作为面向读者的第二前端，两者共享同一数据库，并通过 REST API 进行数据交互。集成 DeepSeek AI 实现文章摘要、智能问答与编辑润色。

## 项目架构

```
┌──────────────────────────────────────────────────────────────────┐
│                         Cloudflare CDN                           │
│                        blog.yourdomain.com                    │
└──────────────────────────┬───────────────────────────────────────┘
                           │
                        Nginx Proxy
                           │
              ┌────────────┴────────────┐
              │                         │
         ┌────▼────┐             ┌──────▼──────┐
         │ Firefly │   REST API  │  DjangoBlog │
         │  Astro  │◄───────────►│ (完整博客系统)│
         │ 静态前端  │  DRF/CORS  │             │
         │          │             │  ┌────────┐ │
         │ 访客阅读  │             │  │原生模板 │ │
         │ 无需注册  │             │  │前端页面  │ │
         │          │             │  └────────┘ │
         │ ✨ AI 摘要│             │  注册/评论  │
         └──────────┘             │  ⚡ 智能助手 │
                                  │  📝 AI建议   │
                                  └──────┬──────┘
                                         │
                      ┌──────────────────┼──────────────────┐
                      │                  │                  │
                 ┌────▼────┐      ┌──────▼──────┐    ┌─────▼─────┐
                 │ DeepSeek│      │   MySQL     │    │Elasticsearch│
                 │ Chat API│      │  数据库     │    │  全文搜索   │
                 └─────────┘      └─────────────┘    └───────────┘
```

### 数据流

```
管理员在后台写文章 → MySQL 存储
         │
         ├─ DjangoBlog 原生模板前端即时显示（注册用户可评论）
         │   └─ DeepSeek 智能助手（文章详情页 ⚡ 流式问答 + 原文溯源）
         │
         ├─ REST API 提供 JSON 数据
         │
         └─ sync_firefly 命令 → Firefly Astro 静态前端（访客阅读）
              └─ AI 摘要（折叠卡片，直调 DeepSeek）
```

## 核心亮点

### 1. 一后端双前端架构 (★ 自主设计)

| 前端 | DjangoBlog（原生） | Firefly（Astro） |
|------|-------------------|-----------------|
| 渲染方式 | Django 模板引擎服务端渲染 | Astro 静态站点生成 |
| 面向用户 | 注册用户、管理员 | 普通访客 |
| 功能特性 | 注册/登录/评论/管理后台 | 精美 UI / 无需注册即可评论 |
| 部署方式 | Nginx + Gunicorn | Vercel / Netlify / CF Pages |

两套前端共享同一个 Django 后端数据库，通过 REST API 获取数据。`sync_firefly` 命令将 Django 文章同步为 Firefly 所需的 Markdown 格式。

### 2. DeepSeek AI 集成 (★ 自主开发)

AI 功能按前端分布，两端各自独立调用 DeepSeek：

| 功能 | 所在端 | 说明 |
|------|--------|------|
| ⚡ **DeepSeek 智能助手** | Django 文章详情页 | 读者提问，流式回答，支持原文溯源滚动定位 |
| 📝 **AI 智能建议** | Django 后台编辑器 | 分析文章结构，勾选建议后一键润色 |
| ✨ **AI 摘要** | Firefly 文章详情页 | 可折叠卡片，自动生成 100-200 字摘要（localStorage 缓存 24h） |

### 3. REST API 层 (★ 自主开发)

基于 Django REST Framework 构建，为 Firefly 前端提供数据接口：

| API | 说明 |
|-----|------|
| `GET /api/articles/` | 文章列表（支持分页、分类/标签筛选、搜索） |
| `GET /api/articles/{id}/` | 文章详情 |
| `GET /api/categories/` | 分类列表 |
| `GET /api/tags/` | 标签列表 |

### 4. 其他特性

- **插件系统**：8 个内置插件（SEO、版权声明、推荐文章、懒加载、阅读时间、Cloudflare 缓存等）
- **全文搜索**：支持 Whoosh（开箱即用）和 Elasticsearch（生产环境）
- **OAuth 登录**：支持 GitHub、微博等第三方账号登录
- **评论系统**：支持嵌套评论 + 邮件通知
- **多语言**：简体中文、繁體中文、English、日本語、Русский
- **Firefly 特色**：双栏/瀑布流布局、音乐播放器、Live2D/Spine 看板娘、樱花特效

## 技术栈

| 层 | 技术 |
|----|------|
| **后端框架** | Python 3.10+ / Django 5.2 / DRF |
| **数据库** | MySQL / MariaDB |
| **搜索引擎** | Whoosh / Elasticsearch |
| **原生前端** | Django 模板引擎 / Bootstrap / Vite |
| **静态前端** | Astro 7.x / TypeScript / Firefly 主题 |
| **AI** | DeepSeek Chat API (OpenAI 兼容) |
| **部署** | Docker / Kubernetes / Nginx / Gunicorn |
| **CI** | GitHub Actions |

## 快速开始

### 环境要求

- Python 3.10+
- MySQL / MariaDB
- Node.js >= 22 + pnpm >= 9

### 1. 克隆项目

```bash
git clone https://github.com/bahua123/blog-dual-frontend.git
cd blog-dual-frontend
```

### 2. 配置环境变量

根据 `.env.example` 创建 `.env` 文件：

```bash
cp .env.example .env
```

编辑 `.env`，填入以下关键配置：

| 变量 | 说明 | 必填 |
|------|------|:----:|
| `DEEPSEEK_API_KEY` | DeepSeek API 密钥（[申请地址](https://platform.deepseek.com/)） | Django 端 ✅ |
| `PUBLIC_DEEPSEEK_API_KEY` | Firefly 端 DeepSeek 密钥（同上） | Firefly 端 ✅ |
| `EMAIL_HOST_USER` | SMTP 邮箱地址（用于评论通知） | ❌ |
| `EMAIL_HOST_PASSWORD` | SMTP 邮箱授权码 | ❌ |
| `DJANGO_SECRET_KEY` | Django 密钥（不填则使用默认值） | ❌ |

> **注意**：DeepSeek AI 需要有效的 API Key。Django 和 Firefly 端需分别配置 `DEEPSEEK_API_KEY` 和 `PUBLIC_DEEPSEEK_API_KEY`。不配置时 AI 功能会返回错误提示，不影响博客基础使用。

### 3. 配置数据库

```sql
CREATE DATABASE djangoblog CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

在 `django-blog/djangoblog/settings.py` 中修改 `DATABASES` 配置，或通过环境变量设置。

### 4. 启动 DjangoBlog（原生前端）

```bash
cd django-blog
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 0.0.0.0:8000
```

访问 `http://localhost:8000` 查看 DjangoBlog 原生前端效果，进入 `/admin/` 管理后台。

### 5. 启动 Firefly（Astro 前端）

```bash
cd firefly-frontend
pnpm install
pnpm dev
```

访问 `http://localhost:4321` 查看 Firefly 静态前端。

### 6. 同步文章到 Firefly

```bash
cd django-blog
python manage.py sync_firefly
```

## 部署

### Nginx 生产部署（DjangoBlog + Firefly 并行）

```nginx
# DjangoBlog（原生前端 + API）
upstream django {
    server 127.0.0.1:8000;
}

# Firefly（Astro 静态前端）
server {
    listen 80;
    server_name blog.yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:4321;
        proxy_set_header Host $host;
    }

    location /api/ {
        proxy_pass http://django;
        proxy_set_header Host $host;
    }
}
```

### Docker 部署

```bash
cd django-blog
docker-compose up -d
```

详见 `django-blog/deploy/` 目录下的 Docker/K8s 配置。

## 致谢

本项目基于以下开源项目二次开发：

- **[liangliangyy/DjangoBlog](https://github.com/liangliangyy/DjangoBlog)** (MIT) — Django 博客系统基础框架
- **[CuteLeaf/Firefly](https://github.com/CuteLeaf/Firefly)** — Astro 博客主题

### 自主开发内容

以下代码为本项目新增，不属于上游项目：

**DjangoBlog 后端改造：**
- `django-blog/blog/views.py` — DeepSeek 智能助手（`ai_assistant_api`）、AI 内容分析（`ai_analyze_content`）、AI 润色（`ai_polish_content`）
- `django-blog/blog/static/blog/js/ai_assistant.js` — AI 助手前端 UI 组件
- `django-blog/api/` — 完整的 REST API 层（views/serializers/urls）
- `django-blog/blog/management/commands/sync_firefly.py` — 文章同步命令
- `django-blog/djangoblog/settings.py` — CORS 配置、域名绑定、ES 环境变量支持

**Firefly 前端改造：**
- `firefly-frontend/src/components/DjangoArticlesLoader.astro` — 文章列表加载组件
- `firefly-frontend/src/utils/djangoApi.ts` — Django API 调用工具
- `firefly-frontend/src/components/widget/AiSummary.astro` — AI 摘要折叠卡片组件
- `firefly-frontend/src/pages/api/ai-summary.ts` — AI 摘要 API（Astro Serverless，直调 DeepSeek）
- `firefly-frontend/src/pages/django-test.astro` — 集成测试页面

**部署相关：**
- `deploy/deploy.sh` — 一键部署引导脚本

## License

MIT