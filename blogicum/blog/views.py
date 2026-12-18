"""View-функции приложения blog."""

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.timezone import now
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, UserEditForm
from .models import Category, Comment, Post

User = get_user_model()
POSTS_PER_PAGE = 10


def get_posts_queryset(
    manager=Post.objects,
    filter_published=True,
    annotate_comments=True,
):
    """Формирует базовый queryset публикаций."""
    queryset = manager.select_related('author', 'category', 'location')
    if filter_published:
        queryset = queryset.filter(
            is_published=True,
            pub_date__lte=now(),
            category__is_published=True,
        )
    if annotate_comments:
        queryset = queryset.annotate(
            comment_count=Count('comments')
        ).order_by('-pub_date')
    return queryset


def paginate_queryset(request, queryset, per_page=POSTS_PER_PAGE):
    """Разбивает queryset на страницы и возвращает объект текущей страницы."""
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)


def index(request):
    """Отображает главную страницу со списком публикаций."""
    post_list = get_posts_queryset()
    page_obj = paginate_queryset(request, post_list)
    return render(request, 'blog/index.html', {'page_obj': page_obj})


def category_posts(request, category_slug):
    """Отображает публикации выбранной категории."""
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True
    )
    post_list = get_posts_queryset(manager=category.posts)
    page_obj = paginate_queryset(request, post_list)
    return render(
        request,
        'blog/category.html',
        {'category': category, 'page_obj': page_obj},
    )


def post_detail(request, post_id):
    """Отображает отдельную публикацию и комментарии к ней."""
    post = get_object_or_404(
        get_posts_queryset(filter_published=False, annotate_comments=False),
        id=post_id,
    )
    if post.author != request.user:
        post = get_object_or_404(
            get_posts_queryset(filter_published=True, annotate_comments=False),
            id=post_id,
        )
    form = CommentForm()
    comments = post.comments.select_related('author')
    return render(
        request,
        'blog/detail.html',
        {'post': post, 'form': form, 'comments': comments},
    )


def profile(request, username):
    """Отображает страницу профиля пользователя и его публикации."""
    author = get_object_or_404(User, username=username)
    is_owner = request.user == author
    post_list = get_posts_queryset(
        manager=author.posts,
        filter_published=not is_owner,
    )
    page_obj = paginate_queryset(request, post_list)
    return render(
        request,
        'blog/profile.html',
        {'profile': author, 'page_obj': page_obj},
    )


@login_required
def edit_profile(request):
    """Редактирование профиля текущего пользователя."""
    form = UserEditForm(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/user.html', {'form': form})


@login_required
def create_post(request):
    """Создание новой публикации."""
    form = PostForm(request.POST or None, files=request.FILES or None)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, post_id):
    """Редактирование существующей публикации."""
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    form = PostForm(
        request.POST or None,
        files=request.FILES or None,
        instance=post,
    )
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, post_id):
    """Удаление публикации после подтверждения."""
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    form = PostForm(instance=post)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
@require_POST
def add_comment(request, post_id):
    """Добавление комментария к публикации."""
    post = get_object_or_404(
        get_posts_queryset(filter_published=False, annotate_comments=False),
        id=post_id,
    )
    if post.author != request.user:
        post = get_object_or_404(
            get_posts_queryset(filter_published=True, annotate_comments=False),
            id=post_id,
        )
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
    return redirect('blog:post_detail', post_id=post_id)


@login_required
def edit_comment(request, post_id, comment_id):
    """Редактирование комментария."""
    comment = get_object_or_404(Comment, id=comment_id, post_id=post_id)
    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)
    return render(
        request,
        'blog/comment.html',
        {'form': form, 'comment': comment},
    )


@login_required
def delete_comment(request, post_id, comment_id):
    """Удаление комментария после подтверждения."""
    comment = get_object_or_404(Comment, id=comment_id, post_id=post_id)
    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)
    return render(request, 'blog/comment.html', {'comment': comment})
