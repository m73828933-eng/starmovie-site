from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from .models import Movie, Genre, Actor, Comment
from .forms import RegistrationForm


def home(request):
    """
    Главная страница с каталогом фильмов.
    Поддерживает поиск, фильтрацию по жанрам, сортировку и пагинацию.
    Доступна всем пользователям без регистрации.
    """
    # Получаем параметры из GET-запроса
    query = request.GET.get('q', '')  # Поисковый запрос
    genre_slug = request.GET.get('genre', '')  # Slug выбранного жанра
    sort = request.GET.get('sort', 'new')  # Тип сортировки (по умолчанию - новые)
    
    # Получаем все фильмы из базы данных
    movies = Movie.objects.all()
    
    # 🔍 ПОИСК ПО НАЗВАНИЮ, ОПИСАНИЮ, ЖАНРАМ И АКТЕРАМ
    if query:
        movies = movies.filter(
            Q(title__icontains=query) |  # Поиск по названию (регистронезависимый)
            Q(description__icontains=query) |  # Поиск по описанию
            Q(genres__name__icontains=query) |  # Поиск по жанрам
            Q(actors__name__icontains=query)  # Поиск по актерам
        ).distinct()  # Удаляем дубликаты (т.к. могут быть множественные совпадения)
    
    # 🎭 ФИЛЬТРАЦИЯ ПО ЖАНРУ
    if genre_slug:
        # Фильтруем фильмы по slug выбранного жанра
        movies = movies.filter(genres__slug=genre_slug)
    
    # 🔽 СОРТИРОВКА РЕЗУЛЬТАТОВ
    if sort == 'year':
        # Сортировка по году (сначала новые)
        movies = movies.order_by('-year')
    elif sort == 'rating':
        # Сортировка по рейтингу (сначала высокие)
        movies = movies.order_by('-rating')
    else:
        # Сортировка по дате добавления (по умолчанию - сначала новые)
        movies = movies.order_by('-created_at')
    
    # 📄 ПАГИНАЦИЯ (разбивка на страницы по 8 фильмов)
    paginator = Paginator(movies, 8)  # Показываем по 8 фильмов на странице
    page_number = request.GET.get('page')  # Получаем номер текущей страницы
    page_obj = paginator.get_page(page_number)  # Получаем объект страницы
    
    # Получаем все жанры для отображения в фильтре
    genres = Genre.objects.all()
    
    # Передаем данные в шаблон
    return render(request, 'home.html', {
        'page_obj': page_obj,  # Объект пагинации с фильмами
        'query': query,  # Поисковый запрос (для сохранения в форме)
        'genres': genres,  # Список всех жанров
        'genre_slug': genre_slug,  # Выбранный жанр (для подсветки)
        'sort': sort,  # Текущая сортировка (для сохранения выбора)
    })


def movie_detail(request, slug):
    """
    Страница с детальной информацией о конкретном фильме.
    Принимает slug фильма из URL.
    Отображает комментарии к фильму.
    ТРЕБУЕТ РЕГИСТРАЦИИ для просмотра фильма.
    """
    # Проверяем, авторизован ли пользователь
    if not request.user.is_authenticated:
        # Если не авторизован - перенаправляем на страницу регистрации
        messages.warning(request, 'Для просмотра фильмов необходимо зарегистрироваться или войти в систему.')
        return redirect('registration')
    
    # Получаем фильм по slug или возвращаем 404, если не найден
    movie = get_object_or_404(Movie, slug=slug)
    
    # Получаем все комментарии к данному фильму, сортируем по дате (новые сначала)
    comments = movie.comments.all().order_by('-created_at')
    
    # Передаем фильм и комментарии в шаблон для отображения
    return render(request, 'movie_detail.html', {
        'movie': movie,
        'comments': comments  # Список комментариев к фильму
    })


@login_required(login_url='registration')  # Перенаправляет на страницу регистрации, если не авторизован
def add_comment(request, slug):
    """
    Функция для добавления комментария к фильму.
    Принимает POST-запрос с текстом комментария.
    Требует авторизации пользователя.
    """
    # Получаем фильм по slug
    movie = get_object_or_404(Movie, slug=slug)
    
    if request.method == 'POST':
        # Получаем текст комментария из формы
        text = request.POST.get('text')
        
        if text:
            # Создаем новый комментарий
            Comment.objects.create(
                movie=movie,
                user=request.user,
                text=text
            )
            # Показываем сообщение об успехе
            messages.success(request, 'Комментарий добавлен!')
        else:
            # Если текст пустой - показываем ошибку
            messages.error(request, 'Комментарий не может быть пустым.')
    
    # Перенаправляем обратно на страницу фильма
    return redirect('movie_detail', slug=slug)


def registration(request):
    """
    Страница регистрации нового пользователя.
    Обрабатывает POST-запрос с данными формы регистрации.
    """
    if request.method == 'POST':
        # Если форма отправлена (POST-запрос)
        form = RegistrationForm(request.POST)
        
        if form.is_valid():
            # Если форма валидна - сохраняем пользователя
            user = form.save()
            # Автоматически авторизуем пользователя после регистрации
            login(request, user)
            # Показываем сообщение об успешной регистрации
            messages.success(request, 'Регистрация прошла успешно!')
            # Перенаправляем на главную страницу
            return redirect('home')
        else:
            # Если форма содержит ошибки - показываем сообщение
            messages.error(request, 'Исправьте ошибки.')
    else:
        # Если GET-запрос - создаем пустую форму
        form = RegistrationForm()
    
    # Отображаем страницу регистрации с формой
    return render(request, 'users/reg.html', {
        'form': form
    })