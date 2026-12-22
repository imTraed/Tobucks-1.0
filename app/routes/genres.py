from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from ..models import Genre
@login_required
def list_genres(request):
    return render(request, 'genres.html', {'genres': Genre.objects.order_by('name')})
@login_required
def edit_genre(request, genre_id=None):
    genre = get_object_or_404(Genre, pk=genre_id) if genre_id else Genre()
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if not name or len(name) > 50:
            messages.error(request, 'Escribe un género de hasta 50 caracteres.')
        elif Genre.objects.filter(name=name).exclude(pk=genre.pk).exists():
            messages.error(request, 'Ya existe un género con ese nombre.')
        else:
            genre.name = name
            genre.save()
            return redirect('genres.list_genres')
    return render(request, 'edit_genre.html' if genre_id else 'add_genre.html', {'genre': genre})
add_genre = edit_genre
@login_required
@require_POST
def delete_genre(request, genre_id):
    get_object_or_404(Genre, pk=genre_id).delete()
    return redirect('genres.list_genres')
