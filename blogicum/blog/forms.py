"""Формы приложения blog."""

from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import Comment, Post

User = get_user_model()


class PostForm(forms.ModelForm):
    """Форма создания и редактирования публикации."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.initial.setdefault(
                'pub_date',
                timezone.localtime().strftime('%Y-%m-%dT%H:%M')
            )

    def clean_pub_date(self):
        pub_date = self.cleaned_data.get('pub_date')
        if not self.instance.pk and pub_date:
            now = timezone.now()
            if pub_date < now - timezone.timedelta(minutes=1):
                return now
        return pub_date

    class Meta:
        model = Post
        exclude = ('author',)
        widgets = {
            'pub_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={'type': 'datetime-local'}
            ),
        }


class CommentForm(forms.ModelForm):
    """Форма добавления и редактирования комментария."""

    class Meta:
        model = Comment
        fields = ('text',)


class UserEditForm(forms.ModelForm):
    """Форма редактирования профиля пользователя."""

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')
