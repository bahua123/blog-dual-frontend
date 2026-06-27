"""
Django Management Command: sync_firefly
将 Django 文章同步到 Firefly Markdown 文件
"""
import os
import re
from django.core.management.base import BaseCommand
from blog.models import Article


def get_first_image_url(body):
    """从 Markdown 正文中提取第一个图片链接"""
    match = re.search(r'!\[.*?\]\((.+?)\)', body)
    if match:
        return match.group(1)
    return ""


def generate_firefly_markdown(article):
    """将 Django Article 转换为 Firefly Markdown 格式"""
    
    # 清理 description - 移除 Markdown 格式和特殊字符
    description = ""
    if article.body:
        # 移除标题标记 (# ## 等)
        description = re.sub(r'^#{1,6}\s+', '', article.body, flags=re.MULTILINE)
        # 移除代码块标记
        description = re.sub(r'```[\s\S]*?```', '', description)
        description = re.sub(r'`[^`]+`', '', description)
        # 移除图片语法
        description = re.sub(r'!\[.*?\]\(.*?\)', '', description)
        # 移除链接语法
        description = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', description)
        # 移除换行符
        description = description.replace('\n', ' ').replace('\r', ' ')
        # 移除多余空格
        description = ' '.join(description.split())
        # 截取前 150 字符（留空间给转义字符）
        description = description[:150]
    
    # 转义 description 中的特殊字符并用引号包裹
    safe_description = description.replace('\\', '\\\\').replace('"', '\\"').replace('\t', ' ')
    # 构建 frontmatter
    lines = [
        "---",
        f"title: {article.title}",
        f"published: {article.pub_time.strftime('%Y-%m-%d')}",
        f"pinned: {'true' if article.article_order > 0 else 'false'}",
        f'description: "{safe_description}"',
        f"tags: [{', '.join([t.name for t in article.tags.all()])}]" if article.tags.exists() else "tags: []",
        f"category: {article.category.name}" if article.category else "",
        f"draft: {'true' if article.status == 'd' else 'false'}",
    ]
    
    # 添加图片（如果存在）
    first_image = get_first_image_url(article.body)
    if first_image:
        lines.append(f"image: {first_image}")
    
    lines.append("---")
    lines.append("")
    lines.append(article.body if article.body else "")
    
    return '\n'.join(lines)


def sync_article_to_firefly(article, firefly_posts_dir):
    """同步单篇文章到 Firefly"""
    
    if article.status != 'p':
        print(f"  [跳过] 文章 '{article.title}' 状态为草稿，不同步")
        return False
    
    # 生成文件名
    filename = f"django-{article.id}.md"
    filepath = os.path.join(firefly_posts_dir, filename)
    
    # 生成 Markdown 内容
    content = generate_firefly_markdown(article)
    
    # 写入文件
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"  [同步] {filename} - {article.title}")
    return True


def delete_article_from_firefly(article_id, firefly_posts_dir):
    """从 Firefly 删除文章"""
    
    filename = f"django-{article_id}.md"
    filepath = os.path.join(firefly_posts_dir, filename)
    
    if os.path.exists(filepath):
        os.remove(filepath)
        print(f"  [删除] {filename}")
        return True
    
    return False


class Command(BaseCommand):
    help = '将 Django 文章同步到 Firefly Markdown 文件'

    def add_arguments(self, parser):
        parser.add_argument(
            '--all',
            action='store_true',
            help='同步所有已发布文章',
        )
        parser.add_argument(
            '--article-id',
            type=int,
            help='同步指定 ID 的文章',
        )
        parser.add_argument(
            '--delete',
            action='store_true',
            help='删除指定 ID 的文章（从 Firefly）',
        )
        parser.add_argument(
            '--firefly-path',
            type=str,
            default='/home/bahua/blog/Firefly/src/content/posts',
            help='Firefly 文章目录路径',
        )

    def handle(self, *args, **options):
        firefly_posts_dir = options['firefly_path']
        
        # 检查目录是否存在
        if not os.path.exists(firefly_posts_dir):
            self.stderr.write(self.style.ERROR(f"Firefly 文章目录不存在: {firefly_posts_dir}"))
            return
        
        self.stdout.write(self.style.SUCCESS(f"Firefly 文章目录: {firefly_posts_dir}"))
        
        # 删除模式
        if options.get('delete'):
            article_id = options.get('article_id')
            if not article_id:
                self.stderr.write(self.style.ERROR("删除模式需要指定 --article-id"))
                return
            
            delete_article_from_firefly(article_id, firefly_posts_dir)
            return
        
        # 同步所有文章
        if options.get('all'):
            articles = Article.objects.filter(status='p').order_by('-id')
            self.stdout.write(f"找到 {articles.count()} 篇已发布文章，开始同步...")
            
            success_count = 0
            for article in articles:
                if sync_article_to_firefly(article, firefly_posts_dir):
                    success_count += 1
            
            self.stdout.write(self.style.SUCCESS(f"同步完成！成功 {success_count} 篇"))
            return
        
        # 同步指定文章
        article_id = options.get('article_id')
        if article_id:
            try:
                article = Article.objects.get(id=article_id)
                sync_article_to_firefly(article, firefly_posts_dir)
                self.stdout.write(self.style.SUCCESS("同步完成！"))
            except Article.DoesNotExist:
                self.stderr.write(self.style.ERROR(f"文章 ID {article_id} 不存在"))
            return
        
        # 默认显示帮助
        self.print_help('manage.py', 'sync_firefly')