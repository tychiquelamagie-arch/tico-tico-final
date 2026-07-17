import os
import sys
from django.core.wsgi import get_wsgi_application

# On ajoute le dossier racine au chemin de recherche
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

# On force Django à tester les deux orthographes pour les paramètres
try:
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    application = get_wsgi_application()
except ModuleNotFoundError:
    os.environ['DJANGO_SETTINGS_MODULE'] = 'Config.settings'
    application = get_wsgi_application()