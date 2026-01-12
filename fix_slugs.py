import os
import django

# Замените 'config' на имя папки где находится settings.py
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'projct.settings')
django.setup()

from django.utils.text import slugify
from movie.models import Movie  # Замените 'movies' на имя вашего приложения

empty_slugs = Movie.objects.filter(slug='')
print(f"Найдено фильмов без slug: {empty_slugs.count()}")

for movie in empty_slugs:
    base_slug = slugify(movie.title)
    slug = base_slug
    counter = 1
    
    while Movie.objects.filter(slug=slug).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1
    
    movie.slug = slug
    movie.save()
    print(f"Обновлён: {movie.title} -> {slug}")

print("Найдено фильмов без slug:", empty_slugs.count())
# и
print("Обновлён:", movie.title, "->", slug)