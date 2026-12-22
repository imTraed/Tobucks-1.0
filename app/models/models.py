from django.contrib.auth.models import AbstractUser
from django.db import models
from django.templatetags.static import static
class User(AbstractUser):
    password = models.CharField(max_length=256)
class Genre(models.Model):
    name = models.CharField(max_length=50, unique=True)
    def __str__(self): return self.name
class Movie(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True, default='')
    poster = models.CharField(max_length=500, blank=True, default='')
    trailer_url = models.URLField(blank=True, default='')
    genres = models.ManyToManyField(Genre, related_name='movies', blank=True)
    @property
    def poster_url(self):
        return self.poster if self.poster.startswith(('https://', 'http://')) else static(self.poster) if self.poster else ''
    def __str__(self): return self.title
class UserPreference(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='preferences')
    genre = models.ForeignKey(Genre, on_delete=models.CASCADE)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'genre'], name='unique_user_genre')]
