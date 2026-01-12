from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    phone_num = models.CharField(max_length=13, help_text='+998XXXXXXX')
    photo = models.ImageField(upload_to='users/', blank=True, null=True)
    card_number = models.CharField(max_length=16, help_text='9860yyyyxxxx0101', blank=True, null=True)

    # добавляем недостающие поля
    bio = models.TextField(blank=True, verbose_name="О себе")
    birth_date = models.DateField(blank=True, null=True, verbose_name="Дата рождения")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата регистрации")



class Genre(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название жанра")
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Жанр"
        verbose_name_plural = "Жанры"


class Actor(models.Model):
    name = models.CharField(max_length=200, verbose_name="Имя актёра")
    photo = models.ImageField(upload_to='actors/', blank=True, null=True)
    bio = models.TextField(blank=True)
    birth_date = models.DateField(blank=True, null=True)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Актёр"
        verbose_name_plural = "Актёры"
        ordering = ['name']


from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse
from datetime import datetime


class Movie(models.Model):
    AGE_CHOICES = [
        (0, '0+'),
        (6, '6+'),
        (12, '12+'),
        (16, '16+'),
        (18, '18+'),
    ]
    
    title = models.CharField(max_length=200, verbose_name="Название")
    slug = models.SlugField(unique=True)  # slug обязателен
    description = models.TextField(verbose_name="Описание")
    year = models.IntegerField(
        verbose_name="Год выпуска",
        validators=[
            MinValueValidator(1888),
            MaxValueValidator(datetime.now().year + 5)
        ]
    )
    time = models.CharField(
        max_length=20, 
        verbose_name="Длительность",
        help_text="Формат: ЧЧ:ММ"
    )
    age = models.IntegerField(
        verbose_name="Возрастное ограничение",
        choices=AGE_CHOICES,
        default=0
    )
    image = models.ImageField(upload_to='movies/', verbose_name="Постер")
    film = models.FileField(upload_to='films/', blank=True, null=True)
    trailer_url = models.URLField(
        blank=True, 
        null=True, 
        verbose_name="Ссылка на трейлер"
    )
    genres = models.ManyToManyField('Genre', related_name='movies')
    actors = models.ManyToManyField('Actor', related_name='movies')
    rating = models.DecimalField(
        max_digits=3, 
        decimal_places=1, 
        default=0.0,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        return reverse('movie_detail', kwargs={'slug': self.slug})
    
    class Meta:
        verbose_name = "Фильм"
        verbose_name_plural = "Фильмы"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['-rating']),
            models.Index(fields=['-created_at']),
        ]


class Comment(models.Model):
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    user = models.ForeignKey(
        CustomUser,
        on_delete=models.CASCADE
    )
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.user} → {self.movie}'

    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ['-created_at']

