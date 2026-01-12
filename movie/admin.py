from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import Movie, Genre, Actor, Comment, CustomUser

# -----------------------------
# Отмена регистрации стандартных моделей (если уже были)
# -----------------------------
for model in [Movie, Genre, Actor]:
    try:
        admin.site.unregister(model)
    except admin.sites.NotRegistered:
        pass

# -----------------------------
# Кастомизация заголовков админки
# -----------------------------
admin.site.site_header = "🎬 Кинотеатр - Панель управления"
admin.site.site_title = "Админка Кинотеатра"
admin.site.index_title = "Добро пожаловать в панель управления"

# -----------------------------
# CustomUserAdmin
# -----------------------------
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ['photo_preview', 'username_colored', 'email', 'phone_num', 'date_joined_display']
    search_fields = ['username', 'email', 'phone_num', 'first_name', 'last_name']
    list_filter = ['is_staff', 'is_active']  # только существующие поля
    date_hierarchy = 'date_joined'
    list_per_page = 20
    ordering = ['-date_joined']

    fieldsets = UserAdmin.fieldsets + (
        ('📱 Доп. информация', {
            'fields': ('phone_num', 'photo', 'card_number', 'bio', 'birth_date')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('📱 Доп. информация', {
            'fields': ('phone_num', 'photo', 'email')
        }),
    )

    # filter_horizontal = ('favorite_movies',)  # убрано

    # Превью фото
    def photo_preview(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" style="width: 40px; height: 40px; object-fit: cover; border-radius: 50%; border: 2px solid #667eea;" />',
                obj.photo.url
            )
        return '👤'
    photo_preview.short_description = '📷'

    # Цветное имя пользователя
    def username_colored(self, obj):
        icon = '👤'
        color = '#6c757d'
        return format_html('{} <strong style="color: {}; font-size: 14px;">{}</strong>', icon, color, obj.username)
    username_colored.short_description = '👤 Пользователь'

    # Статус премиум — убрано, так как поля нет
    def premium_status(self, obj):
        return format_html(
            '<span style="background: #6c757d; color: white; padding: 4px 10px; border-radius: 15px;">Free</span>'
        )
    premium_status.short_description = '⭐ Статус'

    # Количество избранных фильмов — убрано, так как поля нет
    def movies_count(self, obj):
        return format_html('<span style="color: #999;">0</span>')
    movies_count.short_description = '❤️ Избранное'

    # Дата регистрации
    def date_joined_display(self, obj):
        return format_html(
            '<span style="color: #6c757d; font-size: 12px;">📅 {}</span>',
            obj.date_joined.strftime('%d.%m.%Y')
        )
    date_joined_display.short_description = '📅 Регистрация'

# -----------------------------
# Комментарии Inline для фильма
# -----------------------------
class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ['user', 'text', 'created_at']
    can_delete = True
    verbose_name = 'Комментарий'
    verbose_name_plural = 'Комментарии'


# -----------------------------
# MovieAdmin
# -----------------------------
@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ['poster_preview', 'title_colored', 'year', 'age', 'genres_display', 'actors_count', 'updated_display']
    search_fields = ['title', 'description']
    list_filter = ['year', 'age']  # исправлено
    date_hierarchy = 'updated_at'
    list_per_page = 15
    ordering = ['-updated_at']
    inlines = [CommentInline]

    fieldsets = (
        ('📝 Основная информация', {
            'fields': ('title', 'slug', 'year', 'time', 'age', 'description')
        }),
        ('🎬 Медиа файлы', {
            'fields': ('image', 'film'),
            'classes': ('wide',)
        }),
        ('🎭 Жанры и актеры', {
            'fields': ('genres', 'actors'),
            'classes': ('collapse',)
        }),
        ('📅 Служебная информация', {
            'fields': ('rating', 'updated_at', 'created_at'),
            'classes': ('collapse',)
        }),
    )

    readonly_fields = ['slug', 'updated_at', 'created_at']

    # Превью постера
    def poster_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="width: 50px; height: 70px; object-fit: cover; border-radius: 5px; box-shadow: 0 2px 8px rgba(0,0,0,0.3);" />', obj.image.url)
        return '🖼️ Нет'
    poster_preview.short_description = '📷 Постер'

    # Цветное название
    def title_colored(self, obj):
        return format_html('<strong style="color: #667eea; font-size: 14px;">{}</strong>', obj.title)
    title_colored.short_description = '🎬 Название'

    # Жанры в виде бейджей
    def genres_display(self, obj):
        genres = obj.genres.all()
        if genres:
            badges = ''.join([f'<span style="background: #667eea; color: white; padding: 3px 8px; border-radius: 12px; font-size: 11px; margin-right: 4px; display: inline-block;">{g.name}</span>' for g in genres])
            return format_html(badges)
        return '—'
    genres_display.short_description = '🎭 Жанры'

    # Количество актеров
    def actors_count(self, obj):
        count = obj.actors.count()
        if count > 0:
            return format_html('<span style="background: #28a745; color: white; padding: 4px 10px; border-radius: 15px; font-weight: bold;">👥 {}</span>', count)
        return format_html('<span style="color: #999;">0</span>')
    actors_count.short_description = '👥 Актеров'

    # Красивая дата обновления
    def updated_display(self, obj):
        return format_html('<span style="color: #6c757d; font-size: 12px;">📅 {}</span>', obj.updated_at.strftime('%d.%m.%Y %H:%M'))
    updated_display.short_description = '📅 Обновлено'


# -----------------------------
# GenreAdmin
# -----------------------------
@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ['name_colored', 'movies_count_badge']
    search_fields = ['name']
    list_per_page = 20

    def name_colored(self, obj):
        return format_html('<strong style="color: #764ba2; font-size: 15px;">🎭 {}</strong>', obj.name)
    name_colored.short_description = 'Жанр'

    def movies_count_badge(self, obj):
        count = obj.movies.count()
        color = '#28a745' if count > 5 else '#ffc107' if count > 0 else '#dc3545'
        return format_html('<span style="background: {}; color: white; padding: 5px 12px; border-radius: 15px; font-weight: bold;">🎬 {} фильмов</span>', color, count)
    movies_count_badge.short_description = 'Фильмы'


# -----------------------------
# ActorAdmin
# -----------------------------
@admin.register(Actor)
class ActorAdmin(admin.ModelAdmin):
    list_display = ['name_colored', 'movies_count_badge']
    search_fields = ['name']
    list_per_page = 20

    def name_colored(self, obj):
        return format_html('<strong style="color: #e83e8c; font-size: 15px;">⭐ {}</strong>', obj.name)
    name_colored.short_description = 'Актер'

    def movies_count_badge(self, obj):
        count = obj.movies.count()
        color = '#28a745' if count > 3 else '#ffc107' if count > 0 else '#dc3545'
        return format_html('<span style="background: {}; color: white; padding: 5px 12px; border-radius: 15px; font-weight: bold;">🎬 {} фильмов</span>', color, count)
    movies_count_badge.short_description = 'Фильмы'


# -----------------------------
# CommentAdmin
# -----------------------------
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['movie', 'user', 'short_text', 'created_at']
    search_fields = ['text', 'user__username', 'movie__title']
    list_filter = ['created_at']
    date_hierarchy = 'created_at'
    list_per_page = 20
    ordering = ['-created_at']

    def short_text(self, obj):
        return obj.text[:50] + ('...' if len(obj.text) > 50 else '')
    short_text.short_description = 'Комментарий'
