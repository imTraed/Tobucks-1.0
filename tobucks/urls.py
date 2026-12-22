from django.urls import path
from django.shortcuts import render
from app.routes import users, movies, genres, recommendations
urlpatterns = [path('', lambda request: render(request, 'index.html'), name='index')]
for prefix, module, routes in [
    ('users', users, [('register', 'register'), ('login', 'login'), ('logout', 'logout'), ('preferences', 'preferences')]),
    ('movies', movies, [('', 'list_movies'), ('add', 'add_movie'), ('edit/<int:movie_id>', 'edit_movie'), ('delete/<int:movie_id>', 'delete_movie'), ('upload_poster', 'upload_poster'), ('metadata', 'metadata'), ('add_from_api', 'add_movie_from_api'), ('trailer/<int:movie_id>', 'trailer')]),
    ('genres', genres, [('', 'list_genres'), ('add', 'add_genre'), ('edit/<int:genre_id>', 'edit_genre'), ('delete/<int:genre_id>', 'delete_genre')]),
    ('recommendations', recommendations, [('', 'recommendations'), ('graph.json', 'graph_data')]),
]:
    for suffix, view in routes:
        urlpatterns.append(path(f'{prefix}/{suffix}', getattr(module, view), name=f'{prefix}.{view}'))
