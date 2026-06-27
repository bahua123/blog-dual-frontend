---
title: 参考级网络质量体检脚本 NetQuality 使用指南
published: 2026-05-07
pinned: false
description: "简介 NetQuality 是一个开源的网络质量检测 Shell 脚本，在单次运行中完成 BGP 信息查询、三网延迟测试、回程路由追踪、国内测速和国际互连检测共七大模块的自动化评估。脚本支持中英文双语、IPv4/IPv6 双栈，测试结果以终端可视化图表呈现，同时支持 JSON 格式输出以便于数据分析"
tags: [Shell, 测评脚本, 网络质量]
category: 测评
draft: false
---

## 简介

NetQuality 是一个开源的网络质量检测 Shell 脚本，在单次运行中完成 BGP 信息查询、三网延迟测试、回程路由追踪、国内测速和国际互连检测共七大模块的自动化评估。脚本支持中英文双语、IPv4/IPv6 双栈，测试结果以终端可视化图表呈现，同时支持 JSON 格式输出以便于数据分析和批量处理。

## 主要功能

- BGP 信息：基于 BGP.TOOLS 和 HE.NET 数据库，展示 ASN、上游接入及对等互联信息
- 本地策略：NAT 类型、TCP 拥塞控制算法、缓冲区参数
- 三网延迟：中国大陆 31 个省级行政区电信、联通、移动三网 TCP 大包延迟测试
- 回程路由：检测去往电信/联通/移动的回程线路，支持 TCP 和 UDP 协议分别测试
- 国内测速：基于 SPEEDTEST.NET 的三网下载速度测试
- 国际互连：全球五大洲主要节点延迟与带宽测试
- 中文/英文双语言界面，支持延迟模式、低数据模式和章节跳过等弹性运行方式

## 安装与运行

脚本无外部依赖，单次运行时间约 6-8 分钟。支持 Ubuntu、Debian、CentOS、Arch Linux、macOS 等主流操作系统。

默认双栈检测：

```bash
bash <(curl -sL Net.Check.Place)
```

交互式菜单模式：

```bash
bash <(curl -Ls Check.Place) -N
```

仅检测 IPv4：

```bash
bash <(curl -sL Net.Check.Place) -4
```

延迟模式（仅测延迟，不测路由）：

```bash
bash <(curl -sL Net.Check.Place) -P
```

完整路由模式（指定检测的省级行政区）：

```bash
bash <(curl -sL Net.Check.Place) -R 广东
```

低数据模式（减少流量消耗）：

```bash
bash <(curl -sL Net.Check.Place) -L
```

跳过指定章节（数字对应 1-7 模块）：

```bash
bash <(curl -sL Net.Check.Place) -S 1234567
```

输出 JSON 格式结果：

```bash
bash <(curl -sL Net.Check.Place) -j
```

## 输出示例

运行完成后终端输出分为七个章节，每章以分隔线区分。以下为 IPv4 双栈检测的典型输出节选：

```
BGP信息：AS3258, xTom Tokyo, Prefix/24, 活跃邻居 15/256
本地策略：NAT 开放网络, TCP BBR, 队列 fq
接入信息：上游 1 个, 对等互联 24 个（Cogent/NTT/GTT/Lumen 等）
三网延迟：北京 55/57/59ms  上海 32/41/35ms  广东 55/58/77ms（电信/联通/移动）
回程路由：电信 CTG GIA / 联通 9929 / 移动 CTG GIA
国内测速：苏州电信 974Mbps  杭州电信 985Mbps
国际互连：香港 53ms/943Mbps  东京 1ms/999Mbps  洛杉矶 120ms/538Mbps
```

## 项目信息

- GitHub 仓库：https://github.com/xykt/NetQuality
- 许可证：AGPL v3
- 作者：xy
- 原文出处：NodeSeek 技术板块 post-287967

## 适用场景

该脚本适用于 VPS 购入后的首次网络质量评估、不同线路方案的对比选型以及服务器网络状态的定期巡检。配合 JSON 输出功能，可批量采集多台机器的测试数据后进行横向对比分析。