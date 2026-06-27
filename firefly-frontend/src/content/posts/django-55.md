---
title: Firefly 主题文章编写完整指南
published: 2026-05-08
pinned: false
description: "文章存放位置 文章文件放置在 目录中，支持直接放置 或 文件，也可以创建子目录来组织文章和资源。 Front-matter 每篇文章顶部使用 YAML 格式的 Front-matter 来定义元数据： 完整属性列表 | 属性 | 类型 | 必填 | 说明 | |------|------|-----"
tags: [Astro, Firefly, Markdown]
category: 技术
draft: false
---

## 文章存放位置

文章文件放置在 `src/content/posts/` 目录中，支持直接放置 `.md` 或 `.mdx` 文件，也可以创建子目录来组织文章和资源。

```
src/content/posts/
├── post-1.md
├── post-2/
│   ├── cover.png
│   └── index.md
└── category/
    └── post-3.md
```

## Front-matter

每篇文章顶部使用 YAML 格式的 Front-matter 来定义元数据：

```yaml
---
title: 我的第一篇文章
published: 2025-01-01
description: 这是文章的简短描述
image: ./cover.jpg
tags: [前端, 开发]
category: 前端开发
draft: false
---
```

### 完整属性列表

| 属性 | 类型 | 必填 | 说明 |
|------|------|------|------|
| title | string | 是 | 文章标题 |
| published | date | 是 | 发布日期 |
| updated | date | 否 | 更新日期，未设置则默认使用发布日期 |
| description | string | 否 | 文章简短描述 |
| image | string | 否 | 封面图片路径 |
| tags | string[] | 否 | 文章标签 |
| category | string | 否 | 文章分类 |
| draft | boolean | 否 | 是否为草稿，草稿不会对读者可见 |
| pinned | boolean | 否 | 是否置顶在文章列表顶部 |
| slug | string | 否 | 自定义 URL 路径 |
| lang | string | 否 | 文章语言代码 |
| author | string | 否 | 文章作者 |
| comment | boolean | 否 | 是否启用评论，默认 true |
| password | string | 否 | 文章密码，设置后将被加密保护 |
| passwordHint | string | 否 | 密码提示 |

### 封面图片路径

image 属性支持相对路径（`./cover.jpg`）、public 目录（`/assets/images/cover.webp`）、网络图片（`https://example.com/cover.jpg`）以及随机图 API。

## 自定义 URL

默认使用文件名作为 URL，可以通过 slug 属性自定义。建议使用英文和连字符，保持简洁，避免发布后更改以免影响 SEO。

## 草稿

设置 `draft: true` 可将文章标记为草稿，不会在网站上展示，正式发布时改为 `false` 即可。

## 数学公式

Firefly 内置 KaTeX 支持。行内公式用单个 `$` 包裹，块级公式用 `$$` 包裹居中显示。

欧拉公式 $e^{i\pi} + 1 = 0$ 是数学中最优美的公式之一。更多语法可参考 KaTeX 官方文档。

## Mermaid 图表

Firefly 支持 Mermaid 图表，在代码块中指定 `mermaid` 语言即可绘制流程图、时序图、甘特图、饼图、类图和状态图等多种图表类型。

基本流程图示例如下：

```mermaid
graph TD
    A[开始] --> B{条件检查}
    B -->|是| C[处理步骤 1]
    B -->|否| D[处理步骤 2]
    C --> E[结束]
    D --> E
```

## 提醒框

支持 GitHub、Obsidian、VitePress 三种风格的提醒框。GitHub 风格使用 `> [!NOTE]` 等语法，包含提示、建议、重要、警告、注意五种类型，可根据需要在站点配置中切换主题风格。

## GitHub 仓库卡片

使用 `::github{repo="owner/repo"}` 语法即可嵌入 GitHub 仓库信息卡片，数据从 GitHub API 动态获取。

## 嵌入视频

在 Markdown 中粘贴 iframe 嵌入代码即可插入视频，YouTube 和 Bilibili 均可支持，设置 `width="100%"` 可实现自适应宽度。

## 剧透文本

使用 `:spoiler[]` 语法隐藏文本内容，支持内嵌 Markdown 格式。

## MDX 格式

Firefly 同时支持 `.md` 和 `.mdx` 格式。MDX 允许在文章中导入和使用组件，也可以使用变量实现动态数据。推荐日常使用 Markdown 格式，需要嵌入 JSX 组件时才使用 MDX。

---

> 原文来源：Firefly 官方文档（docs-firefly.cuteleaf.cn），基于 CC BY-NC-SA 4.0 协议。