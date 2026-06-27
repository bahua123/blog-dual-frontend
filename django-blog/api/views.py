from rest_framework import generics, filters
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from blog.models import Article, Category, Tag
from .serializers import ArticleListSerializer, ArticleDetailSerializer, CategorySerializer, TagSerializer


class ArticleListView(generics.ListAPIView):
    """文章列表API"""
    queryset = Article.objects.filter(status='p', type='a').order_by('-pub_time')
    serializer_class = ArticleListSerializer
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'tags']
    search_fields = ['title', 'body']
    ordering_fields = ['pub_time', 'views', 'likes']
    ordering = ['-pub_time']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        # 支持按分类slug过滤
        category_slug = self.request.query_params.get('category_slug', None)
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # 支持按标签slug过滤
        tag_slug = self.request.query_params.get('tag_slug', None)
        if tag_slug:
            queryset = queryset.filter(tags__slug=tag_slug)
        
        return queryset


class ArticleDetailView(generics.RetrieveAPIView):
    """文章详情API"""
    queryset = Article.objects.filter(status='p')
    serializer_class = ArticleDetailSerializer
    permission_classes = [AllowAny]
    lookup_field = 'id'


class CategoryListView(generics.ListAPIView):
    """分类列表API"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]
    pagination_class = None  # 禁用分页，直接返回列表


class TagListView(generics.ListAPIView):
    """标签列表API"""
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [AllowAny]
    pagination_class = None  # 禁用分页，直接返回列表
