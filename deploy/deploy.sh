#!/bin/bash

#=================================================================
#  Django 博客系统部署脚本
#  作者：自动化部署
#  功能：将 Django 项目部署到远程 VPS
#=================================================================

# 设置文字颜色
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印带颜色的文字
print_color() {
    echo -e "${2}${1}${NC}"
}

# 打印分隔线
print_line() {
    echo "============================================================"
}

#=================================================================
#  步骤 1: 收集 VPS 连接信息
#=================================================================
print_step1() {
    clear
    print_line
    print_color "     欢迎使用 Django 博客系统部署脚本" $BLUE
    print_line
    echo ""
    print_color "请输入远程 VPS 的连接信息：" $YELLOW
    echo ""
}

# 获取 VPS 信息
get_vps_info() {
    print_step1
    
    # VPS IP 地址
    read -p "请输入 VPS IP 地址: " VPS_IP
    while [[ -z "$VPS_IP" ]]; do
        print_color "IP 地址不能为空，请重新输入: " $RED
        read -p "请输入 VPS IP 地址: " VPS_IP
    done
    
    # SSH 端口
    read -p "请输入 SSH 端口 [默认 22]: " VPS_PORT
    VPS_PORT=${VPS_PORT:-22}
    
    # SSH 用户名
    read -p "请输入 SSH 用户名 [默认 root]: " VPS_USER
    VPS_USER=${VPS_USER:-root}
    
    # 验证连接
    print_color "\n正在验证 SSH 连接..." $YELLOW
    ssh -o ConnectTimeout=10 -o StrictHostKeyChecking=no -p $VPS_PORT ${VPS_USER}@${VPS_IP} "echo '连接成功'" 2>/dev/null
    
    if [ $? -ne 0 ]; then
        print_color "\nSSH 连接失败，请检查信息是否正确" $RED
        print_color "是否重试? (y/n): " $YELLOW
        read -r REPLY
        if [[ "$REPLY" =~ ^[Yy]$ ]]; then
            get_vps_info
        else
            exit 1
        fi
    fi
    
    print_color "SSH 连接验证成功！" $GREEN
    echo ""
}

#=================================================================
#  步骤 2: 上传部署文件到 VPS
#=================================================================
print_step2() {
    print_line
    print_color "步骤 2: 上传部署文件到 VPS" $BLUE
    print_line
    echo ""
}

# 上传文件
upload_files() {
    print_step2
    
    # 获取脚本所在目录
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    DEPLOY_PACKAGE="$SCRIPT_DIR"
    
    # 检查数据库文件
    if [ ! -f "$SCRIPT_DIR/database.sql" ]; then
        print_color "警告: 未找到 database.sql 文件" $YELLOW
        print_color "是否跳过数据库导入? (y/n): " $YELLOW
        read -r SKIP_DB
        if [[ ! "$SKIP_DB" =~ ^[Yy]$ ]]; then
            print_color "请将 database.sql 放到当前目录下后重试" $RED
            exit 1
        fi
    else
        print_color "找到数据库文件: database.sql" $GREEN
    fi
    
    # 显示待上传的文件
    print_color "\n待上传的文件:" $YELLOW
    echo "  - DjangoBlog/ (项目代码)"
    [ -f "$SCRIPT_DIR/database.sql" ] && echo "  - database.sql (数据库)"
    echo ""
    
    # 确认上传
    print_color "确认上传到 ${VPS_USER}@${VPS_IP}:${VPS_PORT}? (y/n): " $YELLOW
    read -r CONFIRM
    if [[ ! "$CONFIRM" =~ ^[Yy]$ ]]; then
        print_color "已取消上传" $RED
        exit 0
    fi
    
    # 创建远程目录
    print_color "\n正在创建远程目录..." $YELLOW
    ssh -o StrictHostKeyChecking=no -p $VPS_PORT ${VPS_USER}@${VPS_IP} "mkdir -p /home/your_user/blog/python/DjangoBlog" 2>/dev/null
    
    # 上传项目文件
    print_color "正在上传项目文件 (可能需要几分钟)..." $YELLOW
    rsync -avz --progress -e "ssh -p $VPS_PORT" \
        --exclude='venv' \
        --exclude='.git' \
        --exclude='__pycache__' \
        --exclude='*.pyc' \
        --exclude='.github' \
        --exclude='docs' \
        --exclude='node_modules' \
        "$SCRIPT_DIR/DjangoBlog/" \
        ${VPS_USER}@${VPS_IP}:/home/bahua/blog/python/DjangoBlog/ 2>/dev/null
    
    if [ $? -eq 0 ]; then
        print_color "项目文件上传成功！" $GREEN
    else
        print_color "项目文件上传失败，请检查 rsync 是否安装" $RED
        exit 1
    fi
    
    # 上传数据库文件
    if [ -f "$SCRIPT_DIR/database.sql" ]; then
        print_color "正在上传数据库文件..." $YELLOW
        scp -P $VPS_PORT "$SCRIPT_DIR/database.sql" ${VPS_USER}@${VPS_IP}:/home/bahua/blog/python/DjangoBlog/ 2>/dev/null
        if [ $? -eq 0 ]; then
            print_color "数据库文件上传成功！" $GREEN
        else
            print_color "数据库文件上传失败" $RED
        fi
    fi
}

#=================================================================
#  步骤 3: 在 VPS 上执行部署
#=================================================================
print_step3() {
    print_line
    print_color "步骤 3: 在 VPS 上执行部署" $BLUE
    print_line
    echo ""
}

# 执行远程部署
execute_remote_deploy() {
    print_step3
    
    # 数据库密码
    read -p "请输入 MariaDB root 密码: " -s DB_PASSWORD
    echo ""
    
    # 显示部署信息
    echo ""
    print_color "部署信息:" $YELLOW
    echo "  项目路径: /home/bahua/blog/python/DjangoBlog"
    echo "  数据库名: djangoblog"
    echo "  SSH 用户: ${VPS_USER}"
    echo ""
    
    print_color "确认执行远程部署? (y/n): " $YELLOW
    read -r CONFIRM
    if [[ ! "$CONFIRM" =~ ^[Yy]$ ]]; then
        print_color "已取消部署" $RED
        exit 0
    fi
    
    print_color "\n正在执行远程部署 (可能需要 5-10 分钟)..." $YELLOW
    echo ""
    
    # 执行远程脚本
    ssh -o StrictHostKeyChecking=no -p $VPS_PORT ${VPS_USER}@${VPS_IP} << 'REMOTE_SCRIPT'
#!/bin/bash

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo_color() { echo -e "${2}${1}${NC}"; }

echo_color "\n========== 开始部署 Django 博客系统 ==========\n" $BLUE

# 1. 更新系统
echo_color "1. 更新系统包..." $YELLOW
apt-get update -qq

# 2. 安装 Python 和依赖
echo_color "2. 安装 Python 和相关依赖..." $YELLOW
apt-get install -y -qq python3 python3-pip python3-venv python3-dev default-libmysqlclient-dev build-essential pkg-config

# 3. 安装 MariaDB 服务器 (如果未安装)
echo_color "3. 检查 MariaDB..." $YELLOW
if ! command -v mysql &> /dev/null; then
    echo_color "MariaDB 未安装，正在安装..." $YELLOW
    apt-get install -y -qq mariadb-server mariadb-client
    systemctl start mariadb
    systemctl enable mariadb
fi

# 4. 创建数据库
echo_color "4. 创建数据库..." $YELLOW
mysql -u root << 'EOF'
CREATE DATABASE IF NOT EXISTS djangoblog CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'djangoblog'@'localhost' IDENTIFIED BY 'djangoblog123';
GRANT ALL PRIVILEGES ON djangoblog.* TO 'djangoblog'@'localhost';
FLUSH PRIVILEGES;
EOF
echo_color "数据库创建完成" $GREEN

# 5. 导入数据库 (如果存在)
echo_color "5. 导入数据库..." $YELLOW
if [ -f /home/bahua/blog/python/DjangoBlog/database.sql ]; then
    mysql -u root djangoblog < /home/bahua/blog/python/DjangoBlog/database.sql 2>/dev/null
    echo_color "数据库导入完成" $GREEN
else
    echo_color "未找到数据库文件，跳过导入" $YELLOW
fi

# 6. 创建 Python 虚拟环境
echo_color "6. 创建 Python 虚拟环境..." $YELLOW
cd /home/bahua/blog/python/DjangoBlog
python3 -m venv venv

# 7. 安装 Python 依赖
echo_color "7. 安装 Python 依赖包..." $YELLOW
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
deactivate

# 8. 收集静态文件
echo_color "8. 收集静态文件..." $YELLOW
source venv/bin/activate
python manage.py collectstatic --noinput -q
deactivate

echo_color "\n========== 部署完成 ==========\n" $GREEN

echo_color "项目路径: /home/bahua/blog/python/DjangoBlog" $YELLOW
echo_color "虚拟环境: /home/bahua/blog/python/DjangoBlog/venv" $YELLOW
echo_color "数据库: djangoblog (本地 MySQL)" $YELLOW
echo ""
echo_color "启动服务命令:" $BLUE
echo "  cd /home/bahua/blog/python/DjangoBlog"
echo "  source venv/bin/activate"
echo "  python manage.py runserver 0.0.0.0:8000"
echo ""
echo_color "或使用 Gunicorn:" $BLUE
echo "  pip install gunicorn -q"
echo "  gunicorn djangoblog.wsgi:application --bind 0.0.0.0:8000"
echo ""

REMOTE_SCRIPT

    if [ $? -eq 0 ]; then
        print_color "\n远程部署执行成功！" $GREEN
    else
        print_color "\n远程部署执行失败，请检查错误信息" $RED
    fi
}

#=================================================================
#  步骤 4: 完成
#=================================================================
print_step4() {
    print_line
    print_color "          部署完成！" $GREEN
    print_line
    echo ""
    print_color "在 VPS 上启动 Django 服务:" $BLUE
    echo ""
    echo "  ssh ${VPS_USER}@${VPS_IP} -p ${VPS_PORT}"
    echo "  cd /home/bahua/blog/python/DjangoBlog"
    echo "  source venv/bin/activate"
    echo "  python manage.py runserver 0.0.0.0:8000"
    echo ""
    print_color "或使用 Gunicorn (推荐用于生产):" $BLUE
    echo ""
    echo "  pip install gunicorn"
    echo "  gunicorn djangoblog.wsgi:application --bind 0.0.0.0:8000"
    echo ""
    print_color "数据库信息:" $YELLOW
    echo "  数据库名: djangoblog"
    echo "  用户名: djangoblog"
    echo "  密码: djangoblog123"
    echo ""
}

#=================================================================
#  主程序
#=================================================================
main() {
    # 检查是否以 root 运行
    if [ "$EUID" -ne 0 ]; then
        echo "请使用 root 权限运行此脚本: sudo $0"
        exit 1
    fi
    
    # 检查 rsync
    if ! command -v rsync &> /dev/null; then
        echo "请先安装 rsync: apt-get install rsync"
        exit 1
    fi
    
    # 获取 VPS 信息
    get_vps_info
    
    # 上传文件
    upload_files
    
    # 执行远程部署
    execute_remote_deploy
    
    # 完成
    print_step4
}

# 运行主程序
main "$@"