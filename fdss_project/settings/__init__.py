"""
Settings package initialization.
Loads the appropriate settings module based on DJANGO_SETTINGS_MODULE environment variable.
"""

import os

# Default to development settings if not specified
ENVIRONMENT = os.environ.get('FDSS_ENVIRONMENT', 'development')

if ENVIRONMENT == 'production':
    from .production import *
elif ENVIRONMENT == 'testing':
    from .testing import *
else:
    from .development import *
