from django import forms
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

# Register your models here.
from .models import Article, Category, Tag, Links, SideBar, BlogSettings, SidebarMusic

from django.core.cache import cache  # ✅ 添加这一行
from datetime import datetime  # ✅ 添加这一行


class ArticleForm(forms.ModelForm):
    # body = forms.CharField(widget=AdminPagedownWidget())

    class Meta:
        model = Article
        fields = '__all__'


def makr_article_publish(modeladmin, request, queryset):
    queryset.update(status='p')


def draft_article(modeladmin, request, queryset):
    queryset.update(status='d')


def close_article_commentstatus(modeladmin, request, queryset):
    queryset.update(comment_status='c')


def open_article_commentstatus(modeladmin, request, queryset):
    queryset.update(comment_status='o')


makr_article_publish.short_description = _('Publish selected articles')
draft_article.short_description = _('Draft selected articles')
close_article_commentstatus.short_description = _('Close article comments')
open_article_commentstatus.short_description = _('Open article comments')


class ArticlelAdmin(admin.ModelAdmin):
    list_per_page = 20
    search_fields = ('body', 'title')
    form = ArticleForm
    list_display = (
        'id',
        'title',
        'author',
        'link_to_category',
        'creation_time',
        'views',
        'status',
        'type',
        'article_order')
    list_display_links = ('id', 'title')
    list_filter = ('status', 'type', 'category')
    date_hierarchy = 'creation_time'
    filter_horizontal = ('tags',)
    exclude = ('creation_time', 'last_modify_time')
    view_on_site = True
    actions = [
        makr_article_publish,
        draft_article,
        close_article_commentstatus,
        open_article_commentstatus]
    raw_id_fields = ('author', 'category',)


    def save_model(self, request, obj, form, change):
        # ✅ 从这里开始，所有行都要缩进4个空格
        cache_key = f"ai_polish_article_{obj.id}"
        ai_content = cache.get(cache_key)

        with open('/tmp/ai_polish_debug.log', 'a') as f:
            f.write(f"Time: {datetime.now()}\n")
            f.write(f"Cache key: {cache_key}\n")
            f.write(f"Cache hit: {ai_content is not None}\n")
            f.write(f"Article ID: {obj.id}\n")
            f.write(f"Title: {obj.title}\n")
            f.write("-" * 50 + "\n")
        
        if ai_content:
            obj.body = ai_content
            cache.delete(cache_key)
            self.message_user(request, "✨ AI 润色已成功应用到数据库！")
        
        super().save_model(request, obj, form, change)

        try:
            from djangoblog.utils import cache as djangoblog_cache, delete_sidebar_cache
            from djangoblog.constants import CacheKey

            djangoblog_cache.delete(f'get_absolute_url_{obj.id}')
            djangoblog_cache.delete(CacheKey.ARTICLE_COMMENTS.format(article_id=obj.id))
            djangoblog_cache.delete(f'next_article_{obj.id}')
            djangoblog_cache.delete(f'prev_article_{obj.id}')
            delete_sidebar_cache()
        except Exception as e:
            print(f"缓存清理失败: {e}")

        # ========== 同步到 Firefly ==========
        try:
            if obj.status == 'p':
                from blog.management.commands.sync_firefly import sync_article_to_firefly
                firefly_posts_dir = '/home/bahua/blog/Firefly/src/content/posts'
                sync_article_to_firefly(obj, firefly_posts_dir)
                print(f"✅ 已同步文章到 Firefly: django-{obj.id}.md")
        except Exception as e:
            print(f"⚠️ 同步到 Firefly 失败: {e}")

    def delete_model(self, request, obj):
        # 删除前先删除 Firefly 中的 Markdown 文件
        try:
            import os
            firefly_posts_dir = '/home/bahua/blog/Firefly/src/content/posts'
            filename = f"django-{obj.id}.md"
            filepath = os.path.join(firefly_posts_dir, filename)
            if os.path.exists(filepath):
                os.remove(filepath)
                print(f"✅ 已从 Firefly 删除文章: {filename}")
        except Exception as e:
            print(f"⚠️ 从 Firefly 删除文章失败: {e}")
        
        super().delete_model(request, obj)


    class Media:
        js = (
            'blog/js/ai_assistant.js',
        )

    def link_to_category(self, obj):
        info = (obj.category._meta.app_label, obj.category._meta.model_name)
        link = reverse('admin:%s_%s_change' % info, args=(obj.category.id,))
        return format_html(u'<a href="%s">%s</a>' % (link, obj.category.name))

    link_to_category.short_description = _('category')

    def get_form(self, request, obj=None, **kwargs):
        form = super(ArticlelAdmin, self).get_form(request, obj, **kwargs)
        form.base_fields['author'].queryset = get_user_model(
        ).objects.filter(is_superuser=True)
        return form

    def get_view_on_site_url(self, obj=None):
        if obj:
            url = obj.get_full_url()
            return url
        else:
            from djangoblog.utils import get_current_site
            site = get_current_site().domain
            return site


class TagAdmin(admin.ModelAdmin):
    exclude = ('slug', 'last_mod_time', 'creation_time')


class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent_category', 'index')
    exclude = ('slug', 'last_mod_time', 'creation_time')


class LinksAdmin(admin.ModelAdmin):
    exclude = ('last_mod_time', 'creation_time')


class SidebarMusicInline(admin.StackedInline):
    """背景音乐设置 - 内联编辑"""
    model = SidebarMusic
    extra = 0
    fieldsets = (
        ('基本设置', {
            'fields': ('enable', 'server', 'type', 'mode')
        }),
        ('歌单信息', {
            'fields': ('play_id', 'home_url'),
            'description': '从音乐平台URL中获取ID。例如网易云音乐的链接：https://music.163.com/#/playlist?id=2700450552'
        }),
        ('播放选项', {
            'fields': ('autoplay',)
        }),
    )


@admin.register(SidebarMusic)
class SidebarMusicAdmin(admin.ModelAdmin):
    """背景音乐设置管理页面"""
    list_display = ('id', 'get_sidebar_name', 'enable', 'server', 'type', 'mode', 'autoplay')
    list_filter = ('enable', 'server', 'type', 'mode')
    search_fields = ('sidebar__name', 'play_id')
    fieldsets = (
        ('基本设置', {
            'fields': ('sidebar', 'enable', 'server', 'type', 'mode')
        }),
        ('歌单信息', {
            'fields': ('play_id', 'home_url'),
            'description': '从音乐平台URL中获取ID。例如网易云音乐的链接：https://music.163.com/#/playlist?id=2700450552'
        }),
        ('播放选项', {
            'fields': ('autoplay',)
        }),
    )
    
    def get_sidebar_name(self, obj):
        return obj.sidebar.name if obj.sidebar else '未关联侧边栏'
    get_sidebar_name.short_description = '关联侧边栏'
    
    def has_add_permission(self, request):
        """如果已经存在配置，则禁止添加"""
        return not SidebarMusic.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        """禁止删除配置"""
        return False
    
    def changelist_view(self, request, extra_context=None):
        """列表页直接显示编辑页面"""
        obj = SidebarMusic.objects.first()
        if obj:
            # 直接调用changeform_view来渲染编辑页面，而不是重定向
            return self.changeform_view(request, object_id=str(obj.pk), extra_context=extra_context)
        # 如果不存在配置，显示添加页面
        return self.add_view(request, extra_context=extra_context)
    
    def change_view(self, request, object_id, form_url='', extra_context=None):
        """编辑页面也使用相同的逻辑，确保一致性"""
        # 直接调用父类的change_view，但URL会保持为有ID的版本
        # 或者我们可以重定向到无ID的版本，但用户说不要重定向
        return super().change_view(request, object_id, form_url, extra_context)


@admin.register(SideBar)
class SideBarAdmin(admin.ModelAdmin):
    list_display = ('name', 'content', 'is_enable', 'sequence', 'link_to_music_config')
    exclude = ('last_mod_time', 'creation_time')
    
    def link_to_music_config(self, obj):
        """显示链接到关联的背景音乐设置"""
        try:
            music_config = obj.music_config
            if music_config:
                url = reverse('admin:blog_sidebarmusic_change', args=[music_config.id])
                return format_html('<a href="{}">编辑背景音乐设置</a>', url)
        except SidebarMusic.DoesNotExist:
            pass
        
        # 如果没有音乐配置，显示添加链接
        url = reverse('admin:blog_sidebarmusic_add')
        return format_html('<a href="{}?sidebar={}">添加背景音乐设置</a>', url, obj.id)
    
    link_to_music_config.short_description = '背景音乐设置'


class BlogSettingsAdmin(admin.ModelAdmin):
    """单例配置Admin - 直接跳转到编辑页面"""

    def has_add_permission(self, request):
        """如果已经存在配置，则禁止添加"""
        return not BlogSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        """禁止删除配置"""
        return False

    def changelist_view(self, request, extra_context=None):
        """列表页直接跳转到编辑页面"""
        from django.http import HttpResponseRedirect
        obj = BlogSettings.objects.first()
        if obj:
            return HttpResponseRedirect(
                reverse('admin:blog_blogsettings_change', args=[obj.pk])
            )
        # 如果不存在配置，跳转到添加页面
        return HttpResponseRedirect(
            reverse('admin:blog_blogsettings_add')
        )

    def save_model(self, request, obj, form, change):
        """保存设置时清除缓存"""
        super().save_model(request, obj, form, change)
        # 确保缓存被清除
        from djangoblog.utils import cache
        cache.clear()
        self.message_user(request, '设置已保存，缓存已清除')
