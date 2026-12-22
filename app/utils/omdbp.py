import requests
from django.conf import settings
from django.db import transaction
from ..models import Movie, Genre
from .trailers import get_trailer_logic

def obtener_datos_pelicula(titulo):
    response = requests.get('https://www.omdbapi.com/', params={'apikey': settings.OMDB_API_KEY, 't': titulo, 'plot': 'full'}, timeout=8)
    response.raise_for_status()
    return response.json()

def agregar_pelicula(titulo):
    if not settings.OMDB_API_KEY: return 'Configura OMDB_API_KEY en .env.', False
    try: datos = obtener_datos_pelicula(titulo)
    except (requests.RequestException, ValueError): return 'Error al consultar OMDb.', False
    if datos.get('Response') != 'True': return 'No se encontró la película.', False
    trailer = get_trailer_logic(datos['Title']) or ''
    with transaction.atomic():
        movie = Movie.objects.create(title=datos['Title'], description=datos.get('Plot', ''), poster='' if datos.get('Poster') == 'N/A' else datos.get('Poster', ''), trailer_url=trailer)
        for name in datos.get('Genre', '').split(', '):
            if name and name != 'N/A': movie.genres.add(Genre.objects.get_or_create(name=name)[0])
    return f'Película "{titulo}" agregada correctamente.', True
