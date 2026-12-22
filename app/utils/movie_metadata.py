import unicodedata
import requests
from .omdbp import obtener_datos_pelicula
from .trailers import get_trailer_logic

GENRES = {'Action': 'Acción', 'Adventure': 'Aventura', 'Animation': 'Animación', 'Biography': 'Biografía', 'Comedy': 'Comedia', 'Crime': 'Crimen', 'Documentary': 'Documental', 'Drama': 'Drama', 'Family': 'Familia', 'Fantasy': 'Fantasía', 'History': 'Historia', 'Horror': 'Terror', 'Music': 'Música', 'Musical': 'Musical', 'Mystery': 'Misterio', 'Romance': 'Romance', 'Sci-Fi': 'Ciencia ficción', 'Sport': 'Deportes', 'Thriller': 'Suspenso', 'War': 'Guerra', 'Western': 'Western', 'Short': 'Cortometraje', 'Film-Noir': 'Cine negro'}
def normalized(text):
    return ''.join(c for c in unicodedata.normalize('NFD', text.casefold()) if not unicodedata.combining(c)).strip()

def translate_plot(text):
    if not text or text == 'N/A': return ''
    try:
        response = requests.get('https://translate.googleapis.com/translate_a/single', params={'client': 'gtx', 'sl': 'auto', 'tl': 'es', 'dt': 't', 'q': text}, timeout=5)
        response.raise_for_status()
        return ''.join(part[0] for part in response.json()[0] if part[0]) or text
    except (requests.RequestException, ValueError, TypeError, IndexError): return text

def lookup_movie(title):
    data = obtener_datos_pelicula(title)
    if data.get('Response') != 'True': return None
    return {'title': data.get('Title', title), 'year': data.get('Year', ''),
            'description': translate_plot(data.get('Plot', '')),
            'poster': '' if data.get('Poster') == 'N/A' else data.get('Poster', ''),
            'genres': [GENRES.get(g, g) for g in data.get('Genre', '').split(', ') if g and g != 'N/A'],
            'trailer_url': get_trailer_logic(data.get('Title', title)) or ''}
