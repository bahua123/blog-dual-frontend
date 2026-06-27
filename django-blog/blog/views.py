import logging
import os
import uuid
import openai  # DeepSeek 使用 openai 的库即可
import hashlib
import json
import requests

from django.conf import settings
from django.core.paginator import Paginator
from django.http import HttpResponse, HttpResponseForbidden, JsonResponse, StreamingHttpResponse
from django.shortcuts import get_object_or_404
from django.shortcuts import render
from django.templatetags.static import static
from django.db.models import Count, Sum
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.views.generic.detail import DetailView
from django.views.generic.list import ListView
from haystack.views import SearchView
from django.utils.html import strip_tags
from django.core.cache import cache  # 确保在顶部导入了 cache

from blog.models import Article, Category, LinkShowType, Links, Tag
from comments.forms import CommentForm
from djangoblog.plugin_manage import hooks
from djangoblog.plugin_manage.hook_constants import ARTICLE_CONTENT_HOOK_NAME
from djangoblog.utils import cache, get_blog_setting, get_sha256
from djangoblog.mixins import (
    SlugCachedMixin,
    ArticleListMixin,
    OptimizedArticleQueryMixin,
    CachedListViewMixin,
    PageNumberMixin
)

logger = logging.getLogger(__name__)


class ArticleListView(CachedListViewMixin, PageNumberMixin, ListView):
    """
    文章列表视图基类（重构版）

    使用 Mixin 简化代码，消除重复逻辑
    子类只需实现 get_queryset_data() 和 get_queryset_cache_key() 方法
    """
    # template_name属性用于指定使用哪个模板进行渲染
    template_name = 'blog/article_index.html'

    # context_object_name属性用于给上下文变量取名（在模板中使用该名字）
    context_object_name = 'article_list'

    # 页面类型，分类目录或标签列表等
    page_type = ''
    paginate_by = settings.PAGINATE_BY
    page_kwarg = 'page'
    link_type = LinkShowType.L

    def get_view_cache_key(self):
        return self.request.get['pages']

    def get_context_data(self, **kwargs):
        kwargs['linktype'] = self.link_type
        return super(ArticleListView, self).get_context_data(**kwargs)


class IndexView(OptimizedArticleQueryMixin, ArticleListView):
    """
    首页视图（重构版）

    继承 OptimizedArticleQueryMixin 获得优化的查询方法
    """
    # 友情链接类型
    link_type = LinkShowType.I

    def get_queryset_data(self):
        # 使用 Mixin 提供的优化查询方法
        return self.get_optimized_article_queryset().filter(
            type='a', status='p'
        )

    def get_queryset_cache_key(self):
        return f'index_{self.page_number}'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        blog_setting = get_blog_setting()
        # 提供基础SEO数据
        context['seo_title'] = f"{blog_setting.site_name} | {blog_setting.site_description}"
        context['seo_description'] = blog_setting.site_seo_description
        context['seo_keywords'] = blog_setting.site_keywords
        return context


class ArticleDetailView(DetailView):
    '''
    文章详情页面
    '''
    template_name = 'blog/article_detail.html'
    model = Article
    pk_url_kwarg = 'article_id'
    context_object_name = "article"

    def get_context_data(self, **kwargs):
        comment_form = CommentForm()

        # 优化：直接查询父评论，减少数据库查询
        from comments.models import Comment
        parent_comments = Comment.objects.filter(
            article=self.object,
            parent_comment=None,
            is_enable=True
        ).select_related('author').prefetch_related(
            'comment_set__author'  # 预加载子评论及其作者
        ).order_by('-id')

        # 获取所有评论用于总数显示
        article_comments = self.object.comment_list()

        blog_setting = get_blog_setting()
        paginator = Paginator(parent_comments, blog_setting.article_comment_count)
        page = self.request.GET.get('comment_page', '1')
        if not page.isnumeric():
            page = 1
        else:
            page = int(page)
            if page < 1:
                page = 1
            if page > paginator.num_pages:
                page = paginator.num_pages

        p_comments = paginator.page(page)
        next_page = p_comments.next_page_number() if p_comments.has_next() else None
        prev_page = p_comments.previous_page_number() if p_comments.has_previous() else None

        if next_page:
            kwargs[
                'comment_next_page_url'] = self.object.get_absolute_url() + f'?comment_page={next_page}#commentlist-container'
        if prev_page:
            kwargs[
                'comment_prev_page_url'] = self.object.get_absolute_url() + f'?comment_page={prev_page}#commentlist-container'
        kwargs['form'] = comment_form
        kwargs['article_comments'] = article_comments
        kwargs['p_comments'] = p_comments
        kwargs['comment_count'] = len(
            article_comments) if article_comments else 0

        kwargs['next_article'] = self.object.next_article
        kwargs['prev_article'] = self.object.prev_article

        context = super(ArticleDetailView, self).get_context_data(**kwargs)
        article = self.object
        
        # 添加基础SEO数据
        blog_setting = get_blog_setting()
        from django.utils.html import strip_tags
        from django.utils.text import Truncator
        from djangoblog.utils import CommonMarkdown
        
        # 处理description：markdown -> HTML -> 纯文本，彻底去除格式
        html_content = CommonMarkdown.get_markdown(article.body)
        description = strip_tags(html_content)
        description = ' '.join(description.split())  # 规范化空白字符
        description = Truncator(description).chars(150, truncate='...')
        
        # 处理keywords：去除空格，用逗号分隔
        tags = [tag.name.strip() for tag in article.tags.all()]
        keywords = ", ".join(tags) if tags else blog_setting.site_keywords
        
        context['seo_title'] = f"{article.title} | {blog_setting.site_name}"
        context['seo_description'] = description
        context['seo_keywords'] = keywords
        
        # 触发文章详情加载钩子，让插件可以添加额外的上下文数据
        from djangoblog.plugin_manage.hook_constants import ARTICLE_DETAIL_LOAD
        hooks.run_action(ARTICLE_DETAIL_LOAD, article=article, context=context, request=self.request)
        
        # Action Hook, 通知插件"文章详情已获取"
        hooks.run_action('after_article_body_get', article=article, request=self.request)
        return context


class CategoryDetailView(SlugCachedMixin, OptimizedArticleQueryMixin, ArticleListView):
    """
    分类目录列表（重构版）

    使用 SlugCachedMixin 避免重复查询 Category
    使用 OptimizedArticleQueryMixin 优化文章查询
    """
    page_type = "分类目录归档"
    slug_url_kwarg = 'category_name'
    slug_model = Category

    def get_queryset_data(self):
        # 使用 Mixin 缓存的对象，只查询一次
        category = self.get_slug_object()
        categorynames = [c.name for c in category.get_sub_categorys()]

        return self.get_optimized_article_queryset().filter(
            category__name__in=categorynames, status='p'
        )

    def get_queryset_cache_key(self):
        # 复用缓存的对象，不再重复查询数据库
        category = self.get_slug_object()
        return f'category_list_{category.name}_{self.page_number}'

    def get_context_data(self, **kwargs):
        category = self.get_slug_object()
        categoryname = category.name

        try:
            categoryname = categoryname.split('/')[-1]
        except BaseException:
            pass

        kwargs['page_type'] = CategoryDetailView.page_type
        kwargs['tag_name'] = categoryname
        
        # 添加基础SEO数据
        blog_setting = get_blog_setting()
        article_count = self.get_queryset().count()
        kwargs['seo_title'] = f"{categoryname} | {blog_setting.site_name}"
        kwargs['seo_description'] = f"浏览 {categoryname} 分类下的所有文章，共 {article_count} 篇文章。"
        kwargs['seo_keywords'] = f"{categoryname}, {blog_setting.site_keywords}"
        
        return super(CategoryDetailView, self).get_context_data(**kwargs)


class AuthorDetailView(OptimizedArticleQueryMixin, ArticleListView):
    """
    作者详情页（重构版）

    使用 OptimizedArticleQueryMixin 优化文章查询
    """
    page_type = '作者文章归档'

    def get_queryset_cache_key(self):
        from uuslug import slugify
        author_name = slugify(self.kwargs['author_name'])
        return f'author_{author_name}_{self.page_number}'

    def get_queryset_data(self):
        author_name = self.kwargs['author_name']
        return self.get_optimized_article_queryset().filter(
            author__username=author_name, type='a', status='p'
        )

    def get_context_data(self, **kwargs):
        author_name = self.kwargs['author_name']
        kwargs['page_type'] = AuthorDetailView.page_type
        kwargs['tag_name'] = author_name
        
        # 添加基础SEO数据
        blog_setting = get_blog_setting()
        article_count = self.get_queryset().count()
        kwargs['seo_title'] = f"{author_name} 的文章 | {blog_setting.site_name}"
        kwargs['seo_description'] = f"浏览 {author_name} 发表的所有文章，共 {article_count} 篇。"
        kwargs['seo_keywords'] = f"{author_name}, {blog_setting.site_keywords}"
        
        return super(AuthorDetailView, self).get_context_data(**kwargs)


class TagDetailView(SlugCachedMixin, OptimizedArticleQueryMixin, ArticleListView):
    """
    标签列表页面（重构版）

    使用 SlugCachedMixin 避免重复查询 Tag
    使用 OptimizedArticleQueryMixin 优化文章查询
    """
    page_type = '分类标签归档'
    slug_url_kwarg = 'tag_name'
    slug_model = Tag

    def get_queryset_data(self):
        # 使用 Mixin 缓存的对象，只查询一次
        tag = self.get_slug_object()
        return self.get_optimized_article_queryset().filter(
            tags__name=tag.name, type='a', status='p'
        )

    def get_queryset_cache_key(self):
        # 复用缓存的对象，不再重复查询数据库
        tag = self.get_slug_object()
        return f'tag_{tag.name}_{self.page_number}'

    def get_context_data(self, **kwargs):
        tag = self.get_slug_object()
        kwargs['page_type'] = TagDetailView.page_type
        kwargs['tag_name'] = tag.name
        
        # 添加基础SEO数据
        blog_setting = get_blog_setting()
        article_count = self.get_queryset().count()
        kwargs['seo_title'] = f"{tag.name} | {blog_setting.site_name}"
        kwargs['seo_description'] = f"浏览所有关于 {tag.name} 的文章，共 {article_count} 篇内容。"
        kwargs['seo_keywords'] = f"{tag.name}, {blog_setting.site_keywords}"
        
        return super(TagDetailView, self).get_context_data(**kwargs)


class ArchivesView(OptimizedArticleQueryMixin, ArticleListView):
    """
    文章归档页面（重构版）

    使用 OptimizedArticleQueryMixin 优化文章查询
    """
    page_type = '文章归档'
    paginate_by = None
    page_kwarg = None
    template_name = 'blog/article_archives.html'

    def get_queryset_data(self):
        return self.get_optimized_article_queryset().filter(status='p')

    def get_queryset_cache_key(self):
        return 'archives'


class LinkListView(ListView):
    model = Links
    template_name = 'blog/links_list.html'

    def get_queryset(self):
        return Links.objects.filter(is_enable=True)


class EsSearchView(SearchView):
    def build_form(self, form_kwargs=None):
        """Override to enable highlighting"""
        if form_kwargs is None:
            form_kwargs = {}

        # Enable highlighting for search results
        from haystack.query import SearchQuerySet
        if self.searchqueryset is None:
            sqs = SearchQuerySet().highlight()
        else:
            sqs = self.searchqueryset.highlight()

        form_kwargs['searchqueryset'] = sqs
        return super().build_form(form_kwargs=form_kwargs)

    def get_context(self):
        paginator, page = self.build_page()
        context = {
            "query": self.query,
            "form": self.form,
            "page": page,
            "paginator": paginator,
            "suggestion": None,
        }
        if hasattr(self.results, "query") and self.results.query.backend.include_spelling:
            context["suggestion"] = self.results.query.get_spelling_suggestion()
        context.update(self.extra_context())

        return context


def fileupload(request):
    """
    该方法需自己写调用端来上传图片，该方法仅提供图床功能
    :param request:
    :return:
    """
    if request.method == 'POST':
        sign = request.GET.get('sign', None)
        if not sign:
            return HttpResponseForbidden()
        if not sign == get_sha256(get_sha256(settings.SECRET_KEY)):
            return HttpResponseForbidden()
        response = []
        for filename in request.FILES:
            timestr = timezone.now().strftime('%Y/%m/%d')
            imgextensions = ['jpg', 'png', 'jpeg', 'bmp']
            fname = u''.join(str(filename))
            isimage = len([i for i in imgextensions if fname.find(i) >= 0]) > 0
            base_dir = os.path.join(settings.STATICFILES, "files" if not isimage else "image", timestr)
            if not os.path.exists(base_dir):
                os.makedirs(base_dir)
            savepath = os.path.normpath(os.path.join(base_dir, f"{uuid.uuid4().hex}{os.path.splitext(filename)[-1]}"))
            if not savepath.startswith(base_dir):
                return HttpResponse("only for post")
            with open(savepath, 'wb+') as wfile:
                for chunk in request.FILES[filename].chunks():
                    wfile.write(chunk)
            if isimage:
                from PIL import Image
                image = Image.open(savepath)
                image.save(savepath, quality=20, optimize=True)
            url = static(savepath)
            response.append(url)
        return HttpResponse(response)

    else:
        return HttpResponse("only for post")


# ===== 错误处理视图 =====
# 注意：这些函数保留是为了向后兼容
# 实际实现已经移动到 djangoblog.error_views
# 可以在 urls.py 中直接引用新的实现

from djangoblog.error_views import (
    page_not_found_view,
    server_error_view,
    permission_denied_view
)


def clean_cache_view(request):
    cache.clear()
    return HttpResponse('ok')

# ... 在文件末尾添加 ...

# 建议放在 blog/views.py 最后

def my_statistics(request):
    # 1. 基础图表数据 (保持不变)
    top_articles = Article.objects.filter(type='a', status='p').order_by('-views')[:10]
    names = list(top_articles.values_list('title', flat=True))
    views = list(top_articles.values_list('views', flat=True))
    
    category_data = Category.objects.annotate(count=Count('article')).filter(count__gt=0)
    pie_data = [{"name": item.name, "value": item.count} for item in category_data]
    
    # 2. 新增：全站概览指标数据
    total_articles = Article.objects.filter(type='a', status='p').count()
    # 使用 aggregate 计算所有文章阅读量的总和
    total_views = Article.objects.filter(type='a', status='p').aggregate(Sum('views'))['views__sum'] or 0
    total_categories = category_data.count()

    # ===== 新增统计数据 =====
    from comments.models import Comment
    from blog.models import Tag
    from accounts.models import BlogUser
    
    total_comments = Comment.objects.count()           # ✅ 评论总数
    total_likes = Article.objects.aggregate(Sum('likes'))['likes__sum'] or 0
    total_shares = Article.objects.aggregate(Sum('shares'))['shares__sum'] or 0
    total_tags = Tag.objects.count()
    total_users = BlogUser.objects.count()
    avg_views = total_views // total_articles if total_articles > 0 else 0
    articles_with_comments = Article.objects.filter(
        type='a', 
        status='p',
        comment__isnull=False
    ).distinct().count()




    blog_setting = get_blog_setting()
    
    context = {
        'names': names,
        'views': views,
        'pie_data': pie_data,
        'total_articles': total_articles, # 传递给模板
        'total_views': total_views,       # 传递给模板
        'total_categories': total_categories, # 传递给模板
        # ===== 新增 =====
        'total_comments': total_comments,               # ✅ 加上这一行
        'total_likes': total_likes,
        'total_shares': total_shares,
        'total_tags': total_tags,
        'total_users': total_users,
        'avg_views': avg_views,
        'articles_with_comments': articles_with_comments,
        'seo_title': f"站点统计看板 | {blog_setting.site_name}",
    }
    return render(request, 'blog/statistics.html', context)

DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")

# 无需 @csrf_exempt 了，因为 GET 请求天然免检
def ai_assistant_api(request):
    if request.method != "GET":
        return JsonResponse({"reply": "请使用 GET 请求"}, status=400)

    article_id = request.GET.get("article_id")
    user_message = request.GET.get("message", "").strip()
    
    if not user_message or not article_id:
        return JsonResponse({"reply": "参数不足哦"}, status=400)

    msg_hash = hashlib.md5(user_message.encode('utf-8')).hexdigest()
    cache_key = f"ai_cache_{article_id}_{msg_hash}"
    cached_reply = cache.get(cache_key)

    if cached_reply:
        return StreamingHttpResponse(iter([cached_reply]), content_type='text/plain; charset=utf-8')

    try:
        article = get_object_or_404(Article, id=article_id)
        
        # 1. 提取纯净正文（不带干扰标记，方便 AI 提取原文原句）
        from django.utils.html import strip_tags
        clean_content = strip_tags(article.body)[:6000] # 截取前6000字，防止 Token 超限

        client = openai.OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url="https://api.deepseek.com"
        )

        # 这里就是报错的地方，注意：stream_generator 内部的所有代码都要缩进
        def stream_generator():
            # 2. 修改 System Prompt：要求 AI 吐出隐藏的“文字指纹”
            system_prompt = (
                f"你是一个博客助手。正在协助读者阅读文章《{article.title}》。\n"
                f"【内容原文】：\n{clean_content}\n\n"
                "【回复规范】：\n"
                "1. 如果回复涉及文章具体段落，请在句末使用格式：[n](原文中的5-8个连续字符)。\n"
                "   例如：DeepSeek 能够显著降低创作门槛 [1](显著降低了创作门槛)。\n"
                "2. 括号里的文字必须是原文中**完全一致**的文字片段。\n"
                "3. 保持自然对话，只在关键事实处标注引用。"
            )

            # 3. 这里的 response 也要正确缩进
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                stream=True
            )
            
            collected_messages = []
            for chunk in response:
                content = chunk.choices[0].delta.content
                if content:
                    collected_messages.append(content)
                    yield content
            
            if collected_messages:
                full_reply = "".join(collected_messages)
                cache.set(cache_key, full_reply, 86400)

        # 这里回到与 def 同一级的缩进
        response = StreamingHttpResponse(stream_generator(), content_type='text/plain; charset=utf-8')
        response['X-Accel-Buffering'] = 'no'
        return response

    except Exception as e:
        return JsonResponse({"reply": f"AI 暂时走神了: {str(e)}"}, status=500)


@csrf_exempt
def ai_analyze_content(request):
    """AI 智能分析文章，返回改进建议"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            content = data.get('content', '')
            
            if not content or len(content.strip()) < 50:
                return JsonResponse({
                    'success': False,
                    'error': '文章内容太短，无法进行分析'
                }, status=400)

            # 截取前 8000 字符，防止 token 超限
            clean_content = content[:8000]

            client = openai.OpenAI(
                api_key=DEEPSEEK_API_KEY,
                base_url="https://api.deepseek.com"
            )

            system_prompt = """你是一个专业的文章编辑助手。请分析以下文章，识别可改进的地方。

请从以下常见维度考虑（但根据实际内容判断是否适用）：
1. 表达优化（重复词、口语化、模糊表述、冗余修饰）
2. 句式结构（长句难懂、句式单一、逻辑连接词缺失）
3. 段落组织（段落过长、逻辑跳跃、缺少过渡）
4. 语气风格（语气不统一）
5. 专业度（术语使用、论证严谨性）
6. 可读性（专业术语过多、抽象概念无解释）
7. 结构完整性（开头/结尾、论点、结论）

请以JSON数组格式返回建议，每条建议包含：
- type: 建议类型（2-4个字，如：表达优化、句式调整等）
- description: 简短描述（30-60字，要具体指出问题）
- original: 原文片段（问题部分，最多80字）
- example: 修改示例（最多80字）

只返回JSON数组，不要任何其他内容。如果没有问题，请返回空数组 []。"""

            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"请分析以下文章：\n\n{clean_content}"}
                ]
            )

            result_text = response.choices[0].message.content.strip()
            
            # 尝试解析 JSON
            import re
            # 去除可能的 markdown 代码块标记
            result_text = re.sub(r'^```json\s*', '', result_text)
            result_text = re.sub(r'\s*```$', '', result_text)
            
            suggestions = json.loads(result_text)
            
            # 限制返回的建议数量
            if isinstance(suggestions, list) and len(suggestions) > 8:
                suggestions = suggestions[:8]
            
            return JsonResponse({
                'success': True,
                'suggestions': suggestions
            })

        except json.JSONDecodeError as e:
            import traceback
            print(f"JSON 解析失败: {e}")
            print(f"原始响应: {result_text if 'result_text' in dir() else 'N/A'}")
            return JsonResponse({
                'success': False,
                'error': f'AI 返回格式解析失败: {str(e)}'
            }, status=500)
        except Exception as e:
            import traceback
            print(traceback.format_exc())
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)

    return JsonResponse({'success': False, 'error': '仅支持POST请求'}, status=400)


@csrf_exempt
def ai_polish_content(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            text = data.get('text', '')
            article_id = data.get('article_id')
            custom_prompt = data.get('custom_prompt')
            
            client = openai.OpenAI(
                api_key=DEEPSEEK_API_KEY,
                base_url="https://api.deepseek.com"
            )

            # 根据是否有自定义 prompt 决定使用哪种润色方式
            if custom_prompt:
                system_prompt = f"""你是一个专业的文字编辑。请根据以下要求修改文章：

{custom_prompt}

请直接返回修改后的完整文章内容，保持原文格式（Markdown等），不要添加任何解释或前缀。"""
            else:
                system_prompt = "你是一个专业的文字编辑，请润色以下文章，修正语法错误，提升表达流畅度，保持原意和Markdown格式。"

            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text}
                ]
            )

            polished_text = response.choices[0].message.content

            if polished_text:
                # 如果有 article_id，存缓存
                if article_id:
                    cache_key = f"ai_polish_article_{article_id}"
                    cache.set(cache_key, polished_text, 120)
                
                return JsonResponse({
                    'success': True,
                    'polished': polished_text
                })
            else:
                return JsonResponse({'success': False, 'error': 'API返回空内容'})

        except Exception as e:
            import traceback
            print(traceback.format_exc())
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': '仅支持POST请求'})


@require_POST
@csrf_exempt
def article_like(request, article_id):
    try:
        article = Article.objects.get(id=article_id)
        article.likes += 1
        article.save()
        return JsonResponse({'success': True, 'likes': article.likes})
    except Article.DoesNotExist:
        return JsonResponse({'success': False, 'error': '文章不存在'})


@require_POST
@csrf_exempt
def article_dislike(request, article_id):
    try:
        article = Article.objects.get(id=article_id)
        data = json.loads(request.body)
        cancel = data.get('cancel', False)
        
        if cancel:
            article.dislikes = max(0, article.dislikes - 1)  # 不能小于0
        else:
            article.dislikes += 1
            
        article.save()
        return JsonResponse({'success': True, 'dislikes': article.dislikes})
    except Article.DoesNotExist:
        return JsonResponse({'success': False, 'error': '文章不存在'})


@require_POST
@csrf_exempt
def article_share(request, article_id):
    try:
        article = Article.objects.get(id=article_id)
        article.shares += 1
        article.save()
        return JsonResponse({'success': True, 'shares': article.shares})
    except Article.DoesNotExist:
        return JsonResponse({'success': False, 'error': '文章不存在'})