import os, sys
from django.core.management import execute_from_command_line
if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tobucks.settings')
    execute_from_command_line([sys.argv[0], 'runserver', '127.0.0.1:5000', *sys.argv[1:]])
