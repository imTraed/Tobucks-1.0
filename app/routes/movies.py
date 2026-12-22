import json, uuid
import requests
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError
from ..utils.movie_metadata import lookup_movie, normalized
from pathlib import Path
from PIL import Image, UnidentifiedImageError
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.storage import FileSystemStorage
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from ..models import Movie, Genre
from ..utils.trailers import get_trailer_logic
from ..utils.omdbp import agregar_pelicula

@login_required
def list_movies(request):
    return render(request, 'movies.html', {'movies': Movie.objects.prefetch_related('genres').order_by('id')})

@login_required
def edit_movie(request, movie_id=None):
    movie = get_object_or_404(Movie, pk=movie_id) if movie_id else Movie()
    template = 'edit_movie.html' if movie_id else 'add_movie.html'
    if request.method == 'POST':
        try:
            data = json.loads(request.body) if request.content_type == 'application/json' else request.POST
            if not isinstance(data, dict) and not hasattr(data, 'getlist'): raise ValueError()
        except (ValueError, TypeError): return JsonResponse({'error': 'Datos inválidos.'}, status=400)
        title = data.get('title', data.get('titulo', ''))
        if not isinstance(title, str) or not title.strip() or len(title.strip()) > 100:
            messages.error(request, 'El título es obligatorio (máximo 100 caracteres).')
            return render(request, template, {'movie': movie, 'genres': Genre.objects.all()}, status=400)
        changed = movie.title != title.strip()
        movie.title = title.strip()
        for field in ('description', 'poster'):
            if field in data: setattr(movie, field, str(data.get(field) or '').strip())
        if 'trailer_url' in data:
            trailer_url = str(data.get('trailer_url') or '').strip()
            try:
                if trailer_url: URLValidator(schemes=['http', 'https'])(trailer_url)
                if len(trailer_url) > 200: raise ValidationError('URL demasiado larga')
            except ValidationError:
                messages.error(request, 'Introduce un enlace de tráiler válido (http o https).')
                movie.trailer_url = trailer_url
                return render(request, template, {'movie': movie, 'genres': Genre.objects.all()}, status=400)
            movie.trailer_url = trailer_url
        elif changed or not movie.trailer_url:
            movie.trailer_url = get_trailer_logic(movie.title) or ''
        ids = data.getlist('genres') if hasattr(data, 'getlist') else data.get('genres', [])
        ids = [int(x) for x in ids if str(x).isdigit()] if isinstance(ids, list) else []
        with transaction.atomic():
            movie.save()
            movie.genres.set(Genre.objects.filter(id__in=ids))
            names = data.getlist('new_genres') if hasattr(data, 'getlist') else data.get('new_genres', [])
            if isinstance(names, list):
                for name in names[:30]:
                    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 50: continue
                    name = name.strip()
                    genre = next((g for g in Genre.objects.all() if normalized(g.name) == normalized(name)), None)
                    movie.genres.add(genre or Genre.objects.get_or_create(name=name)[0])
        messages.success(request, 'Película guardada.' if movie.trailer_url else 'Película guardada. No se encontró un tráiler; puedes reintentarlo desde Ver tráiler.')
        return redirect('movies.list_movies')
    return render(request, template, {'movie': movie, 'genres': Genre.objects.order_by('name')})
add_movie = edit_movie

@login_required
@require_POST
def delete_movie(request, movie_id):
    get_object_or_404(Movie, pk=movie_id).delete()
    return redirect('movies.list_movies')

@login_required
@require_POST
def trailer(request, movie_id):
    movie = get_object_or_404(Movie, pk=movie_id)
    if not movie.trailer_url:
        movie.trailer_url = get_trailer_logic(movie.title) or ''
        movie.save(update_fields=['trailer_url'])
    if movie.trailer_url: return redirect(movie.trailer_url)
    messages.info(request, 'No se pudo encontrar el tráiler. Inténtalo más tarde.')
    return redirect('movies.list_movies')

@login_required
@require_POST
def upload_poster(request):
    file = request.FILES.get('file')
    if not file or file.size > 5 * 1024 * 1024:
        return JsonResponse({'error': 'Selecciona una imagen de hasta 5 MB.'}, status=400)
    try:
        img = Image.open(file)
        ext = {'JPEG': 'jpg', 'PNG': 'png', 'GIF': 'gif', 'WEBP': 'webp'}.get(img.format)
        img.verify()
        if not ext: raise ValueError()
        file.seek(0)
    except (UnidentifiedImageError, OSError, ValueError):
        return JsonResponse({'error': 'Formato de imagen no permitido.'}, status=400)
    storage = FileSystemStorage(location=settings.BASE_DIR / 'app/static/uploads')
    name = storage.save(f'{uuid.uuid4().hex}.{ext}', file)
    return JsonResponse({'filename': f'uploads/{name}'})

@login_required
@require_POST
def add_movie_from_api(request):
    try:
        data = json.loads(request.body)
        title = data.get('title') if isinstance(data, dict) else None
        if not isinstance(title, str) or not title.strip(): raise ValueError()
    except (ValueError, TypeError): return JsonResponse({'error': 'Se debe proporcionar un título.'}, status=400)
    message, ok = agregar_pelicula(title.strip())
    return JsonResponse({'message' if ok else 'error': message}, status=200 if ok else 400)


@login_required
@require_POST
def metadata(request):
    try:
        data = json.loads(request.body)
        title = data.get('title') if isinstance(data, dict) else None
        if not isinstance(title, str) or not title.strip() or len(title) > 100: raise ValueError()
    except (ValueError, TypeError):
        return JsonResponse({'error': 'Escribe un título de hasta 100 caracteres.'}, status=400)
    if not settings.OMDB_API_KEY:
        return JsonResponse({'error': 'La búsqueda automática no está configurada. Puedes completar los datos manualmente.'}, status=503)
    try: result = lookup_movie(title.strip())
    except (requests.RequestException, ValueError):
        return JsonResponse({'error': 'No se pudo consultar la película. Puedes completar los datos manualmente.'}, status=502)
    if not result: return JsonResponse({'error': 'No se encontró esa película. Revisa el título o completa los datos manualmente.'}, status=404)
    existing = {normalized(g.name): g for g in Genre.objects.all()}
    result['genres'] = [{'id': existing[normalized(name)].id if normalized(name) in existing else None, 'name': existing[normalized(name)].name if normalized(name) in existing else name} for name in result['genres']]
    return JsonResponse(result)
