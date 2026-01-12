from django.urls import path
from .views import home, movie_detail,add_comment,registration

urlpatterns = [
    path('', home, name='home'),
    path('movie/<slug:slug>/', movie_detail, name='movie_detail'),
    path('movie/<slug:slug>/comment/', add_comment, name='add_comment'),
    path('registration/', registration, name='registration')
]
