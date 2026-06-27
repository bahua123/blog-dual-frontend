---
title: 新机环境初始化指南：从零搭建开发服务器
published: 2026-05-07
pinned: false
description: "前言 拿到一台新服务器或虚拟机后，第一件事就是初始化运行环境。本文梳理一套适用于 Debian 12 的标准初始化流程，涵盖用户创建、SSH 加固、基础工具安装和防火墙配置。 创建普通用户 root 直接操作风险较高，建议先创建一个普通用户并授予 sudo 权限： 切换到新用户后验证 sudo 是否"
tags: [Linux, VPS, 开发环境]
category: 技术
draft: false
---

## 前言

拿到一台新服务器或虚拟机后，第一件事就是初始化运行环境。本文梳理一套适用于 Debian 12 的标准初始化流程，涵盖用户创建、SSH 加固、基础工具安装和防火墙配置。

## 创建普通用户

root 直接操作风险较高，建议先创建一个普通用户并授予 sudo 权限：

```bash
adduser deploy
usermod -aG sudo deploy
```

切换到新用户后验证 sudo 是否生效：

```bash
su - deploy
sudo whoami
```

输出应为 root。

## SSH 安全加固

修改 SSH 默认端口并禁用密码登录，可有效减少暴力破解尝试。编辑 `/etc/ssh/sshd_config`：

```
Port 22822
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
```

将本地公钥上传至服务器：

```bash
ssh-copy-id -p 22822 deploy@服务器IP
```

重启 SSH 服务使配置生效：

```bash
sudo systemctl restart sshd
```

务必保留一个已连接的终端窗口不关闭，以防配置错误导致无法登录。

## 基础工具链

Debian 12 软件源默认已包含大部分常用工具，安装以下包即可覆盖日常运维需求：

```bash
sudo apt update && sudo apt install -y   curl wget git vim htop   build-essential python3-dev python3-pip python3-venv   mariadb-server nginx
```

各组件用途如下：

| 工具 | 用途 |
|------|------|
| curl / wget | 下载文件和测试 HTTP 接口 |
| git | 版本控制，拉取项目代码 |
| vim / htop | 文本编辑与进程监控 |
| build-essential | C/C++ 编译工具链，部分 Python 包的依赖 |
| python3-dev/venv | Python 开发头文件与虚拟环境 |
| mariadb-server | 关系型数据库 |
| nginx | Web 服务器与反向代理 |

## UFW 防火墙

UFW 是 iptables 的简化前端，适合快速配置：

```bash
sudo ufw allow 22822/tcp
sudo ufw allow 80,443/tcp
sudo ufw enable
sudo ufw status verbose
```

规则说明：22822 端口用于 SSH 登录，80 和 443 端口用于 Web 服务。其他端口按需开放即可。

## 小结

以上流程大约十分钟即可完成。初始化完成后建议重启一次服务器验证所有服务是否正常自启，之后就可以部署项目了。