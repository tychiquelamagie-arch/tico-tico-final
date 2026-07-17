from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from .models import Prediction, Match

from .models import Prediction, League  # Assure-toi que League est bien importé


def home(request):
    # 1. On récupère toutes les ligues disponibles pour afficher les boutons de filtre
    leagues = League.objects.all()

    # 2. On commence par récupérer tous les pronostics en cours
    predictions = Prediction.objects.filter(match__status__in=['UPCOMING', 'LIVE'])

    # 3. On regarde si l'utilisateur a cliqué sur un filtre de ligue (ex: ?league_id=2)
    selected_league_id = request.GET.get('league_id')
    if selected_league_id:
        predictions = predictions.filter(match__league_id=selected_league_id)

    # 4. On trie par date de création
    predictions = predictions.order_by('-created_at')

    context = {
        'predictions': predictions,
        'leagues': leagues,
        'selected_league_id': int(selected_league_id) if selected_league_id and selected_league_id.isdigit() else None
    }
    return render(request, 'predictions/home.html', context)

def history_view(request):
    # Option A: Page Historique et Bilan
    finished_predictions = Prediction.objects.filter(match__status='FINISHED').order_by('-match__match_date')

    total = finished_predictions.count()
    gagnes = finished_predictions.filter(status='WON').count()

    # Calcul du taux de réussite
    success_rate = round((gagnes / total) * 100) if total > 0 else 0

    context = {
        'predictions': finished_predictions,
        'total': total,
        'gagnes': gagnes,
        'success_rate': success_rate
    }
    return render(request, 'predictions/history.html', context)


@login_required
def upgrade_vip_view(request):
    # Option C: Simulation d'activation VIP
    profile = request.user.profile
    profile.is_vip = True
    profile.vip_expires_at = timezone.now() + timedelta(days=30)  # Abonnement de 30 jours
    profile.save()

    messages.success(request, "🎉 Félicitations ! Votre abonnement VIP a été activé avec succès pour 30 jours.")
    return redirect('home')


def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Inscription réussie ! Bienvenue sur PRONO-PRO.")
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'predictions/register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Ravi de vous revoir, {username} !")
                return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'predictions/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "Vous vous êtes déconnecté.")
    return redirect('home')