from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from ..models import User, Genre, UserPreference

def register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        if not username or not password or len(username) > 150:
            messages.error(request, 'Se requieren nombre de usuario válido y contraseña.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Este nombre de usuario ya está en uso.')
        else:
            User.objects.create_user(username=username, password=password)
            messages.success(request, 'Registro exitoso. Por favor inicia sesión.')
            return redirect('users.login')
    return render(request, 'register.html')

def login(request):
    if request.method == 'POST':
        user = authenticate(request, username=request.POST.get('username', '').strip(), password=request.POST.get('password', ''))
        if user:
            auth_login(request, user)
            return redirect('index')
        messages.error(request, 'Nombre de usuario o contraseña inválidos.')
    return render(request, 'login.html')

@login_required
@require_POST
def logout(request):
    auth_logout(request)
    return redirect('users.login')

@login_required
def preferences(request):
    genres = Genre.objects.order_by('name')
    if request.method == 'POST':
        ids = [int(x) for x in request.POST.getlist('genres') if x.isdigit()]
        with transaction.atomic():
            request.user.preferences.all().delete()
            UserPreference.objects.bulk_create([UserPreference(user=request.user, genre=g) for g in genres.filter(id__in=ids)])
        messages.success(request, 'Preferencias actualizadas.')
        return redirect('users.preferences')
    return render(request, 'update_preferences.html', {'genres': genres, 'selected_ids': set(request.user.preferences.values_list('genre_id', flat=True))})
