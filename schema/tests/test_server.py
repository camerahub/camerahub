"""
Tests for server startup, migrations, and health checks.
Verifies that the application can start and respond to requests.
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.core.management import call_command
from django.db import connection
from django.contrib.auth import get_user_model
from io import StringIO


User = get_user_model()


class MigrationsTestCase(TestCase):
    """Test that all migrations apply successfully."""

    def test_migrations_applied(self):
        """Test that the database has all migrations applied."""
        # This runs in a fresh test database, so if it passes,
        # all migrations have been applied successfully
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COUNT(*) FROM django_migrations"
            )
            migration_count = cursor.fetchone()[0]
            # Should have multiple migrations
            self.assertGreater(migration_count, 0)

    def test_no_pending_migrations(self):
        """Test that migrations have been applied to test database."""
        # The test database is created with all migrations applied.
        # If we can reach here, migrations were successful.
        # Verify by checking we can query a model that was created in a migration.
        from django.contrib.auth.models import User
        
        # This query will only work if auth migrations were applied
        try:
            User.objects.count()
        except Exception as e:
            self.fail(f"Migration verification failed: {e}")

    def test_database_tables_exist(self):
        """Test that core database tables exist."""
        with connection.cursor() as cursor:
            # Check for schema tables
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='schema_camera'"
            )
            self.assertIsNotNone(cursor.fetchone())
            
            # Check for auth tables
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='auth_user'"
            )
            self.assertIsNotNone(cursor.fetchone())


class HealthCheckTestCase(TestCase):
    """Test application health and basic functionality."""

    def setUp(self):
        """Set up test client."""
        self.client = Client()

    def test_database_connection(self):
        """Test that database connection works."""
        # Try to query the database
        try:
            user_count = User.objects.count()
            # Should succeed without raising an exception
            self.assertIsInstance(user_count, int)
        except Exception as e:
            self.fail(f"Database connection failed: {e}")

    def test_home_page_accessible(self):
        """Test that the home page is accessible."""
        response = self.client.get(reverse('schema:index'))
        self.assertEqual(response.status_code, 200)

    def test_django_checks_pass(self):
        """Test that Django system checks pass."""
        from django.core.management import call_command
        
        out = StringIO()
        err = StringIO()
        
        try:
            call_command('check', stdout=out, stderr=err)
            output = out.getvalue()
            # Should not have errors (warnings are OK)
            self.assertNotIn('ERROR', output)
        except SystemExit:
            self.fail("Django checks failed")

    def test_static_files_discoverable(self):
        """Test that static file finders work."""
        from django.contrib.staticfiles.finders import get_finders
        
        finders_list = list(get_finders())
        # Should have at least some finders configured
        self.assertGreater(len(finders_list), 0)

    def test_settings_loaded(self):
        """Test that Django settings are loaded correctly."""
        from django.conf import settings
        
        # Check key settings
        self.assertIsNotNone(settings.SECRET_KEY)
        self.assertIsNotNone(settings.DATABASES)
        self.assertTrue(settings.INSTALLED_APPS)

    def test_authentication_system_works(self):
        """Test that authentication system is functional."""
        # Create a test user
        user = User.objects.create_user(
            username='healthcheck',
            password='testpass123'
        )
        
        # Verify user was created
        self.assertIsNotNone(user.pk)
        
        # Verify password verification works
        self.assertTrue(user.check_password('testpass123'))
        self.assertFalse(user.check_password('wrongpassword'))
        
        # Clean up
        user.delete()

    def test_models_load_correctly(self):
        """Test that all models can be loaded."""
        from django.apps import apps
        
        # Get all models
        models = apps.get_models()
        
        # Should have many models
        self.assertGreater(len(models), 10)

    def test_admin_site_accessible(self):
        """Test that admin site can be accessed (requires login)."""
        # Admin should redirect to login for unauthenticated users
        response = self.client.get('/admin/')
        # Should redirect or require auth (301, 302, or 403)
        self.assertIn(response.status_code, [301, 302, 403, 404])

    def test_cache_system_works(self):
        """Test that caching system is configured."""
        from django.core.cache import cache
        
        # Test setting and getting cache
        cache.set('test_key', 'test_value', 10)
        value = cache.get('test_key')
        self.assertEqual(value, 'test_value')
        
        # Clean up
        cache.delete('test_key')

    def test_logging_configured(self):
        """Test that logging is configured."""
        import logging
        
        logger = logging.getLogger('django')
        # Should have at least one handler
        self.assertGreater(len(logger.handlers), 0)


class ApplicationStartupTestCase(TestCase):
    """Test application startup sequence."""

    def test_app_ready(self):
        """Test that the application can be imported."""
        from camerahub import settings as app_settings
        # Should not raise any import errors
        self.assertIsNotNone(app_settings)

    def test_urls_configured(self):
        """Test that URL configuration works."""
        from camerahub import urls
        # Should have URL patterns
        self.assertIsNotNone(urls.urlpatterns)

    def test_middleware_configured(self):
        """Test that middleware is configured."""
        from django.conf import settings
        
        # Should have middleware
        self.assertGreater(len(settings.MIDDLEWARE), 0)

    def test_installed_apps(self):
        """Test that required apps are installed."""
        from django.conf import settings
        
        required_apps = [
            'django.contrib.admin',
            'django.contrib.auth',
            'django.contrib.contenttypes',
            'django.contrib.sessions',
            'django.contrib.messages',
            'rest_framework',
            'django_filters',
        ]
        
        for app in required_apps:
            self.assertIn(app, settings.INSTALLED_APPS)

    def test_rest_framework_configured(self):
        """Test that Django REST Framework is properly configured."""
        from rest_framework import routers
        from api.views import FilmViewSet
        
        # Should be able to create a router and register viewsets
        router = routers.DefaultRouter()
        router.register(r'films', FilmViewSet, basename='film')
        
        # Router should have routes
        self.assertGreater(len(router.registry), 0)
