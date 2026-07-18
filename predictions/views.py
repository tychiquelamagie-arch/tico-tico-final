from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from .models import League, Match, Prediction


def home(request):
    """Affiche la page d'accueil avec les matchs et filtres par championnat"""
    leagues = League.objects.all()
    selected_league_id = request.GET.get('league_id')

    if selected_league_id:
        predictions = Prediction.objects.filter(match__league_id=selected_league_id)
    else:
        predictions = Prediction.objects.all()

    context = {
        'leagues': leagues,
        'predictions': predictions,
        'selected_league_id': int(selected_league_id) if selected_league_id else None,
    }
    return render(request, 'index.html', context)


def history_view(request):
    """Affiche l'historique des matchs terminés"""
    predictions = Prediction.objects.filter(status__in=['WON', 'LOST', 'REFUNDED'])
    return render(request, 'index.html', {'predictions': predictions, 'is_history': True})


def login_view(request):
    """Gère la connexion des utilisateurs"""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Bon retour, {username} !")
                return redirect('home')
        messages.error(request, "Identifiants invalides.")
    else:
        form = AuthenticationForm()
    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    """Gère la déconnexion proprement à coup sûr"""
    logout(request)
    messages.info(request, "Vous vous êtes déconnecté avec succès.")
    return redirect('home')


def register_view(request):
    """Gère l'inscription de nouveaux membres"""
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Inscription réussie ! Bienvenue sur Pronostic Tico Tico.")
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required(login_url='login')
def upgrade_vip_view(request):
    """Active le statut VIP de l'utilisateur"""
    profile = request.user.profile
    profile.is_vip = True
    profile.save()
    messages.success(request, "Félicitations ! Vous êtes maintenant Membre VIP ! 💎")
    return redirect('home')