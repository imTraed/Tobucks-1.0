from unittest.mock import patch
from io import BytesIO
from PIL import Image
from django.test import TestCase, Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from werkzeug.security import generate_password_hash
from .models import User, Genre, Movie, UserPreference
from .utils.trailers import get_trailer_logic

class ApplicationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='demo', password='password123')
        self.genre = Genre.objects.create(name='Acción')
        self.movie = Movie.objects.create(title='Matrix', poster='https://example.com/poster.jpg')
        self.movie.genres.add(self.genre)
        self.client.force_login(self.user)

    def test_all_pages_render_with_data(self):
        UserPreference.objects.create(user=self.user, genre=self.genre)
        paths = ['/', '/users/login', '/users/register', '/users/preferences', '/movies/', '/movies/add', f'/movies/edit/{self.movie.id}', '/genres/', '/genres/add', f'/genres/edit/{self.genre.id}', '/recommendations/']
        for path in paths:
            with self.subTest(path=path): self.assertEqual(self.client.get(path).status_code, 200)
        self.assertContains(self.client.get('/movies/'), 'https://example.com/poster.jpg')
        graph = self.client.get('/recommendations/graph.json').json()
        self.assertEqual(len(graph['nodes']), 3)
        self.assertEqual(len(graph['links']), 2)

    def test_registration_login_logout_and_legacy_hash(self):
        self.client.logout()
        self.client.post('/users/register', {'username': 'nuevo', 'password': 'test123'})
        self.assertTrue(User.objects.get(username='nuevo').check_password('test123'))
        self.user.password = generate_password_hash('old-pass')
        self.user.save()
        self.assertEqual(self.client.post('/users/login', {'username': 'demo', 'password': 'old-pass'}).status_code, 302)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('old-pass'))
        self.assertEqual(self.client.get('/users/logout').status_code, 405)
        self.client.post('/users/logout')
        self.assertEqual(self.client.get('/movies/').status_code, 302)

    @patch('app.routes.movies.get_trailer_logic', return_value='https://www.youtube.com/watch?v=abcdefghijk')
    def test_movie_crud_trailer_and_preferences(self, search):
        self.client.post('/movies/add', {'title': 'Nueva', 'genres': [self.genre.id]})
        movie = Movie.objects.get(title='Nueva')
        self.assertTrue(movie.trailer_url)
        self.assertEqual(movie.genres.count(), 1)
        self.client.post(f'/movies/edit/{movie.id}', {'title': 'Otra', 'genres': []})
        movie.refresh_from_db()
        self.assertEqual(movie.title, 'Otra')
        self.assertEqual(movie.genres.count(), 0)
        self.client.post('/users/preferences', {'genres': [str(self.genre.id), 'invalid', str(self.genre.id)]})
        self.assertEqual(self.user.preferences.count(), 1)
        self.assertEqual(self.client.post(f'/movies/trailer/{movie.id}').url, movie.trailer_url)
        self.client.post(f'/movies/delete/{movie.id}')
        self.assertFalse(Movie.objects.filter(pk=movie.id).exists())

    def test_csrf_and_genre_validation(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post('/genres/add', {'name': 'Drama'}).status_code, 403)
        self.client.post('/genres/add', {'name': 'Acción'})
        self.assertEqual(Genre.objects.count(), 1)
        self.assertEqual(self.client.get(f'/genres/delete/{self.genre.id}').status_code, 405)
        self.client.post(f'/genres/delete/{self.genre.id}')
        self.assertEqual(self.movie.genres.count(), 0)

    @patch('app.routes.movies.get_trailer_logic', return_value=None)
    def test_trailer_failure_does_not_prevent_saving(self, search):
        self.client.post('/movies/add', {'title': 'Sin tráiler'})
        self.assertEqual(Movie.objects.get(title='Sin tráiler').trailer_url, '')
        self.assertEqual(self.client.post('/movies/add_from_api', data='[]', content_type='application/json').status_code, 400)

    @patch('app.utils.trailers.urllib.request.urlopen')
    def test_v3_trailer_selection(self, urlopen):
        urlopen.return_value.__enter__.return_value.read.return_value = b'watch?v=abcdefghijk'
        self.assertEqual(get_trailer_logic('Matrix'), 'https://www.youtube.com/watch?v=abcdefghijk')
        urlopen.side_effect = TimeoutError()
        self.assertIsNone(get_trailer_logic('Matrix'))

    @patch('app.routes.movies.lookup_movie')
    def test_metadata_preview_is_read_only_and_matches_accents(self, lookup):
        lookup.return_value = {'title': 'The Matrix', 'year': '1999', 'description': 'Descripción', 'poster': '', 'trailer_url': 'https://www.youtube.com/watch?v=abcdefghijk', 'genres': ['Accion', 'Ciencia ficción']}
        with self.settings(OMDB_API_KEY='test'):
            response = self.client.post('/movies/metadata', data={'title': 'Matrix'}, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['genres'][0]['id'], self.genre.id)
        self.assertIsNone(response.json()['genres'][1]['id'])
        self.assertEqual(Movie.objects.count(), 1)
        self.assertEqual(Genre.objects.count(), 1)

    @patch('app.routes.movies.get_trailer_logic')
    def test_save_respects_manual_overrides_and_new_genres(self, search):
        response = self.client.post('/movies/add', {'title': 'Manual', 'description': 'Mi descripción', 'poster': 'https://example.com/custom.jpg', 'trailer_url': 'https://youtu.be/abcdefghijk', 'genres': [self.genre.id], 'new_genres': ['Ciencia ficción', 'Accion']})
        self.assertEqual(response.status_code, 302)
        movie = Movie.objects.get(title='Manual')
        self.assertEqual(movie.description, 'Mi descripción')
        self.assertEqual(movie.trailer_url, 'https://youtu.be/abcdefghijk')
        self.assertEqual(movie.genres.count(), 2)
        search.assert_not_called()
        self.client.post(f'/movies/edit/{movie.id}', {'title': 'Manual', 'description': '', 'trailer_url': '', 'genres': []})
        movie.refresh_from_db()
        self.assertEqual(movie.description, '')
        self.assertEqual(movie.trailer_url, '')
        self.assertEqual(movie.genres.count(), 0)

    @patch('app.routes.movies.lookup_movie', return_value=None)
    def test_missing_metadata_and_invalid_trailer(self, lookup):
        with self.settings(OMDB_API_KEY='test'):
            self.assertEqual(self.client.post('/movies/metadata', data={'title': 'Unknown'}, content_type='application/json').status_code, 404)
        self.assertEqual(self.client.post('/movies/add', {'title': 'Invalid', 'trailer_url': 'javascript:alert(1)'}).status_code, 400)
        self.assertFalse(Movie.objects.filter(title='Invalid').exists())
