#!/usr/bin/env python
import os
import sys
import webbrowser

def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tienda_inventario.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise

    # Abrir automáticamente el LOGIN correcto
    if len(sys.argv) > 1 and sys.argv[1] == 'runserver':
        webbrowser.open_new('http://127.0.0.1:8000/inventario/login/')

    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()
