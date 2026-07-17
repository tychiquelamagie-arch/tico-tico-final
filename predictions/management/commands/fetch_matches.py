import requests
from datetime import datetime
from django.core.management.base import BaseCommand
from django.utils.timezone import make_aware
from predictions.models import Match, League


class Command(BaseCommand):
    help = "Récupère automatiquement les prochains matchs et logos depuis Football-Data.org"

    def handle(self, *args, **options):
        API_KEY = "8a43fe79b8bd48c3af9834075a9bc9e0"
        headers = {"X-Auth-Token": API_KEY}

        # On va récupérer les matchs des 4 grands championnats inclus dans l'offre gratuite :
        # PL = Premier League (Angleterre), PD = La Liga (Espagne), SA = Serie A (Italie), CL = Ligue des Champions
        competitions = ['PL', 'PD', 'SA', 'CL']

        self.stdout.write(self.style.SUCCESS("Début de la récupération des matchs..."))

        for comp_code in competitions:
            url = f"https://api.football-data.org/v4/competitions/{comp_code}/matches?status=SCHEDULED"
            response = requests.get(url, headers=headers)

            if response.status_code != 200:
                self.stdout.write(self.style.ERROR(f"Impossible de récupérer la compétition {comp_code}"))
                continue

            data = response.json()
            comp_name = data.get('competition', {}).get('name', comp_code)

            # 1. On récupère ou crée la ligue correspondante dans ta BDD
            league, created = League.objects.get_or_create(name=comp_name)

            matches = data.get('matches', [])
            count = 0

            for m in matches:
                # Limiter à 15 matchs par championnat pour ne pas surcharger ton site au début
                if count >= 15:
                    break

                home_team_name = m['homeTeam']['name']
                away_team_name = m['awayTeam']['name']

                # Récupération des logos officiels fournis par l'API
                home_logo = m['homeTeam'].get('crest')
                away_logo = m['awayTeam'].get('crest')

                # Conversion de la date au format Django
                utc_date = datetime.strptime(m['utcDate'], "%Y-%m-%dT%H:%M:%SZ")
                django_date = make_aware(utc_date)

                # 2. On enregistre ou met à jour le match en base de données
                match_obj, match_created = Match.objects.update_or_create(
                    league=league,
                    home_team=home_team_name,
                    away_team=away_team_name,
                    match_date=django_date,
                    defaults={
                        'home_logo_url': home_logo,
                        'away_logo_url': away_logo,
                        'status': 'UPCOMING'
                    }
                )
                count += 1

            self.stdout.write(self.style.SUCCESS(f"✓ {count} matchs ajoutés pour {comp_name}"))

        self.stdout.write(self.style.SUCCESS("Mise à jour des matchs terminée avec succès !"))