from django.db import models


class League(models.Model):
    name = models.CharField(max_length=100, unique=True)
    country = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name


class Match(models.Model):
    STATUS_CHOICES = [
        ('UPCOMING', 'À venir'),
        ('LIVE', 'En cours'),
        ('FINISHED', 'Terminé'),
    ]

    league = models.ForeignKey(League, on_delete=models.CASCADE, related_name='matches')
    home_team = models.CharField(max_length=100)
    away_team = models.CharField(max_length=100)

    # Nouveaux champs pour les liens des logos (optionnels pour ne pas bloquer)
    home_logo_url = models.URLField(max_length=500, blank=True, null=True, verbose_name="Lien Logo Équipe Domicile")
    away_logo_url = models.URLField(max_length=500, blank=True, null=True, verbose_name="Lien Logo Équipe Extérieur")

    match_date = models.DateTimeField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='UPCOMING')

    home_score = models.IntegerField(blank=True, null=True)
    away_score = models.IntegerField(blank=True, null=True)

    class Meta:
        verbose_name_plural = "Matches"

    def __str__(self):
        return f"{self.home_team} vs {self.away_team}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.status == 'FINISHED' and self.home_score is not None and self.away_score is not None:
            predictions = self.predictions.all()
            for prono in predictions:
                bet = prono.bet_type.lower()
                if "victoire" in bet:
                    if self.home_score > self.away_score and self.home_team.lower() in bet:
                        prono.status = 'WON'
                    elif self.away_score > self.home_score and self.away_team.lower() in bet:
                        prono.status = 'WON'
                    else:
                        prono.status = 'LOST'
                elif "les deux" in bet or "2 équipes" in bet or "btts" in bet:
                    if self.home_score > 0 and self.away_score > 0:
                        prono.status = 'WON'
                    else:
                        prono.status = 'LOST'
                prono.save()


class Prediction(models.Model):
    ACCESS_CHOICES = [
        ('FREE', 'Gratuit'),
        ('PREMIUM', 'Premium / VIP'),
    ]

    RESULT_CHOICES = [
        ('PENDING', 'En attente'),
        ('WON', 'Gagné'),
        ('LOST', 'Perdu'),
        ('REFUNDED', 'Remboursé'),
    ]

    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name='predictions')
    bet_type = models.CharField(max_length=100, help_text="Ex: Victoire Real Madrid, Les deux équipes marquent")
    odds = models.DecimalField(max_digits=5, decimal_places=2, help_text="La cote du pari")
    access_type = models.CharField(max_length=10, choices=ACCESS_CHOICES, default='FREE')
    status = models.CharField(max_length=10, choices=RESULT_CHOICES, default='PENDING')
    analysis = models.TextField(blank=True, help_text="Ton analyse ou justification du prono")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.access_type}] {self.match} - {self.bet_type}"

from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    is_vip = models.BooleanField(default=False, verbose_name="Est Membre VIP")
    vip_expires_at = models.DateTimeField(blank=True, null=True, verbose_name="Date d'expiration VIP")

    def __str__(self):
        return f"Profil de {self.user.username}"

# Ces signaux permettent de créer automatiquement un Profil chaque fois qu'un User est créé
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()