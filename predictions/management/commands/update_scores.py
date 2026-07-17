import requests
from django.core.management.base import BaseCommand
from predictions.models import Match


class Command(BaseCommand):
    help = "Vérifie et met à jour les scores des matchs terminés depuis Football-Data.org"

    def handle(self, *args, **options):
        API_KEY = "8a43fe79b8bd48c3af9834075a9bc9e0"
        headers = {"X-Auth-Token": API_KEY}

        # 1. On récupère les matchs de notre BDD qui ne sont pas encore marqués comme terminés
        active_matches = Match.objects.filter(status__in=['UPCOMING', 'LIVE'])

        if not active_matches.exists():
            self.stdout.write(self.style.SUCCESS("Aucun match en cours ou à venir à mettre à jour."))
            return

        self.stdout.write(self.style.SUCCESS(f"Vérification des scores pour {active_matches.count()} match(s)..."))

        # On regroupe par compétition pour optimiser les appels à l'API
        competitions = set(match.league.name for match in active_matches)

        # Dictionnaire pour faire correspondre le nom de la ligue dans ta BDD avec les codes de l'API
        comp_mapping = {
            'Premier League': 'PL',
            'La Liga': 'PD',
            'LaLiga': 'PD',
            'Serie A': 'SA',
            'UEFA Champions League': 'CL'
        }

        updated_count = 0

        for comp_name in competitions:
            comp_code = comp_mapping.get(comp_name)
            if not comp_code:
                continue

            # On demande à l'API tous les matchs terminés (FINISHED) de cette compétition
            url = f"https://api.football-data.org/v4/competitions/{comp_code}/matches?status=FINISHED"
            response = requests.get(url, headers=headers)

            if response.status_code != 200:
                self.stdout.write(self.style.ERROR(f"Impossible de vérifier les résultats pour la ligue {comp_name}"))
                continue

            data = response.json()
            api_matches = data.get('matches', [])

            # On crée un dictionnaire des scores retournés par l'API pour cette ligue
            # Clé : "Equipe Domicile vs Equipe Exterieur"
            scores_dict = {}
            for m in api_matches:
                key = f"{m['homeTeam']['name']} vs {m['awayTeam']['name']}"
                scores_dict[key] = {
                    'home_score': m['score']['fullTime']['home'],
                    'away_score': m['score']['fullTime']['away']
                }

            # 2. On applique les scores trouvés à nos matchs locaux
            league_matches = active_matches.filter(league__name=comp_name)
            for local_match in league_matches:
                match_key = f"{local_match.home_team} vs {local_match.away_team}"

                if match_key in scores_dict:
                    result = scores_dict[match_key]

                    local_match.home_score = result['home_score']
                    local_match.away_score = result['away_score']
                    local_match.status = 'FINISHED'

                    # La méthode save() de ton modèle Match va automatiquement
                    # calculer si la prédiction associée est gagnée (WON) ou perdue (LOST)
                    local_match.save()

                    self.stdout.write(self.style.SUCCESS(
                        f"✓ Score mis à jour : {match_key} ({result['home_score']}-{result['away_score']})"))
                    updated_count += 1

        self.stdout.write(self.style.SUCCESS(f"Mise à jour terminée. {updated_count} match(s) actualisé(s) !"))