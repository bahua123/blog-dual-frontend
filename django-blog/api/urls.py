from django.urls import path
from . import views

app_name = 'api'

urlpatterns = [
    # 文章相关API
    path('articles/', views.ArticleListView.as_view(), name='article-list'),
    path('articles/<int:id>/', views.ArticleDetailView.as_view(), name='article-detail'),
    
    # 分类相关API
    path('categories/', views.CategoryListView.as_view(), name='category-list'),
    
    # 标签相关API
    path('tags/', views.TagListView.as_view(), name='tag-list'),
]
