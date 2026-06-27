from rest_framework import serializers
from blog.models import Article, Category, Tag


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'get_absolute_url']


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug', 'get_absolute_url']


class ArticleListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    author = serializers.CharField(source='author.username', read_only=True)
    url = serializers.SerializerMethodField()
    
    class Meta:
        model = Article
        fields = [
            'id',
            'title',
            'body',
            'pub_time',
            'views',
            'likes',
            'dislikes',
            'shares',
            'author',
            'category',
            'tags',
            'url',
            'get_first_image_url'
        ]
    
    def get_url(self, obj):
        return obj.get_absolute_url()


class ArticleDetailSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    author = serializers.CharField(source='author.username', read_only=True)
    next_article = serializers.SerializerMethodField()
    prev_article = serializers.SerializerMethodField()
    
    class Meta:
        model = Article
        fields = [
            'id',
            'title',
            'body',
            'pub_time',
            'views',
            'likes',
            'dislikes',
            'shares',
            'author',
            'category',
            'tags',
            'next_article',
            'prev_article',
            'show_toc',
            'get_absolute_url'
        ]
    
    def get_next_article(self, obj):
        next_article = obj.next_article()
        if next_article:
            return {
                'id': next_article.id,
                'title': next_article.title,
                'url': next_article.get_absolute_url()
            }
        return None
    
    def get_prev_article(self, obj):
        prev_article = obj.prev_article()
        if prev_article:
            return {
                'id': prev_article.id,
                'title': prev_article.title,
                'url': prev_article.get_absolute_url()
            }
        return None
