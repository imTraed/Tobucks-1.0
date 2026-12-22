"""Ejecuta las pruebas Django sin modificar los datos de la aplicación."""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tobucks.settings')
from django.core.management import execute_from_command_line
execute_from_command_line([sys.argv[0], 'test', 'app'])
