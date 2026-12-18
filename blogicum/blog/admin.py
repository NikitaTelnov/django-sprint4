"""Настройки административной панели приложения blog."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils.html import format_html

from .models import Category, Comment, Location, Post, User
from .views import POSTS_PER_PAGE

admin.site.unregister(User)


@admin.action(description='Скрыть выбранные объекты')
def hide_selected(modeladmin, request, queryset):
    """Массово снимает выбранные записи с публикации."""
    queryset.update(is_published=False)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Административный интерфейс для модели пользователей."""

    list_display = (
        'id', 'username', 'email', 'first_name', 'last_name', 'posts_count'
    )
    search_fields = ('username', 'email')
    list_filter = ('username', 'email')
    list_display_links = ('username', 'id')
    list_per_page = POSTS_PER_PAGE
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password')}),
        ('Личная информация', {'fields': ('first_name', 'last_name')}),
    )

    @admin.display(description='Постов у пользователя')
    def posts_count(self, obj):
        return obj.posts.count()


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """Административный интерфейс для модели публикаций."""

    search_fields = ('text',)
    list_display = (
        'id', 'title', 'author', 'text', 'category',
        'pub_date', 'location', 'is_published', 'created_at',
    )
    list_display_links = ('title',)
    list_editable = ('category', 'is_published', 'location')
    list_filter = ('created_at',)
    list_per_page = POSTS_PER_PAGE
    actions = (hide_selected,)
    empty_value_display = '-пусто-'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Административный интерфейс для модели категорий."""

    search_fields = ('title',)
    list_display = (
        'pk', 'title', 'description', 'slug', 'is_published', 'created_at'
    )
    list_editable = ('slug', 'is_published')
    list_filter = ('created_at',)
    list_per_page = POSTS_PER_PAGE
    actions = (hide_selected,)
    empty_value_display = '-пусто-'


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    """Административный интерфейс для модели местоположений."""

    search_fields = ('name',)
    list_display = ('pk', 'name', 'is_published', 'created_at')
    list_editable = ('is_published',)
    list_filter = ('created_at',)
    list_per_page = POSTS_PER_PAGE
    actions = (hide_selected,)
    empty_value_display = '-пусто-'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Административный интерфейс для модели комментариев."""

    list_display = ('id', 'text', 'post_link', 'author', 'created_at')
    list_display_links = ('id', 'text')
    search_fields = ('text',)
    list_filter = ('created_at',)
    list_per_page = POSTS_PER_PAGE
    empty_value_display = '-пусто-'

    @admin.display(description='Публикация')
    def post_link(self, obj):
        url = reverse('admin:blog_post_change', args=(obj.post.pk,))
        return format_html('<a href="{}">{}</a>', url, obj.post)


admin.site.unregister(Group)
