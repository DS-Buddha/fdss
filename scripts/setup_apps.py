"""
Script to create Django app structure for all FDSS apps
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent
APPS_DIR = BASE_DIR / 'apps'

# List of all apps
APPS = [
    'core',
    'accounts',
    'surveillance',
    'cases',
    'alerts',
    'analytics',
    'visualization',
    'data_ingestion',
    'integrations',
    'reporting',
]

# App templates
INIT_PY = ''
MODELS_PY = '''from django.db import models

# Create your models here.
'''

VIEWS_PY = '''from django.shortcuts import render
from rest_framework import viewsets

# Create your views here.
'''

ADMIN_PY = '''from django.contrib import admin

# Register your models here.
'''

TESTS_PY = '''from django.test import TestCase

# Create your tests here.
'''

URLS_PY = '''from django.urls import path, include
from rest_framework.routers import DefaultRouter

router = DefaultRouter()

urlpatterns = [
    path('', include(router.urls)),
]
'''

SERIALIZERS_PY = '''from rest_framework import serializers

# Create your serializers here.
'''

def create_app_structure(app_name):
    """Create Django app structure for a given app"""
    app_dir = APPS_DIR / app_name
    app_dir.mkdir(parents=True, exist_ok=True)

    # Create app name in title case for apps.py
    app_title = ''.join([word.capitalize() for word in app_name.split('_')])

    APPS_PY = f'''from django.apps import AppConfig


class {app_title}Config(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.{app_name}'
'''

    # Create files
    files = {
        '__init__.py': INIT_PY,
        'models.py': MODELS_PY,
        'views.py': VIEWS_PY,
        'admin.py': ADMIN_PY,
        'apps.py': APPS_PY,
        'tests.py': TESTS_PY,
        'urls.py': URLS_PY,
        'serializers.py': SERIALIZERS_PY,
    }

    for filename, content in files.items():
        filepath = app_dir / filename
        if not filepath.exists():
            filepath.write_text(content)
            print(f'Created {app_name}/{filename}')
        else:
            print(f'Skipped {app_name}/{filename} (already exists)')

    # Create migrations directory
    migrations_dir = app_dir / 'migrations'
    migrations_dir.mkdir(exist_ok=True)
    migrations_init = migrations_dir / '__init__.py'
    if not migrations_init.exists():
        migrations_init.write_text('')
        print(f'Created {app_name}/migrations/__init__.py')

if __name__ == '__main__':
    print('Setting up Django apps...')
    for app in APPS:
        print(f'\nSetting up {app}...')
        create_app_structure(app)
    print('\nAll apps setup complete!')
