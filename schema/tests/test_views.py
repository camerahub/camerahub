"""
Tests for schema app views.
Tests view rendering, authentication requirements, context data, and filtering.
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model

from schema.models import Battery, Camera, Lens, Manufacturer, Mount


User = get_user_model()


class PublicViewsTestCase(TestCase):
    """Test views that don't require authentication."""

    def setUp(self):
        """Set up test client and test data."""
        self.client = Client()

        # Create test manufacturers and batteries (used by public views)
        self.manufacturer = Manufacturer.objects.create(name='Test Corp')
        self.battery = Battery.objects.create(
            name='Alkaline AA',
            chemistry='ALKALINE',
            voltage=1.5,
        )

    def test_index_view_loads(self):
        """Test that the index/home page loads successfully."""
        response = self.client.get(reverse('schema:index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'index.html')

    def test_index_view_context(self):
        """Test that the index view provides expected context data."""
        response = self.client.get(reverse('schema:index'))
        # TemplateView should still have request in context
        self.assertIn('request', response.context)

    def test_stats_view_loads(self):
        """Test that the stats page loads without authentication."""
        response = self.client.get(reverse('schema:stats'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'stats.html')

    def test_battery_list_view_loads(self):
        """Test that the battery list view loads without authentication."""
        response = self.client.get(reverse('schema:battery-list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'list.html')

    def test_battery_list_view_contains_data(self):
        """Test that battery list displays created batteries."""
        response = self.client.get(reverse('schema:battery-list'))
        self.assertEqual(response.status_code, 200)
        # Check that the table or list contains our battery
        self.assertIn(self.battery.chemistry, str(response.content))

    def test_battery_detail_view_loads(self):
        """Test that battery detail page loads without authentication."""
        url = reverse('schema:battery-detail', kwargs={'slug': self.battery.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'detail.html')

    def test_battery_detail_view_context(self):
        """Test that battery detail view contains the correct object."""
        url = reverse('schema:battery-detail', kwargs={'slug': self.battery.slug})
        response = self.client.get(url)
        self.assertEqual(response.context['object'], self.battery)

    def test_battery_detail_404_for_nonexistent(self):
        """Test that nonexistent battery returns 404."""
        url = reverse('schema:battery-detail', kwargs={'slug': 'nonexistent'})
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)


class AuthenticatedViewsTestCase(TestCase):
    """Test views that require authentication."""

    def setUp(self):
        """Set up test client, user, and test data."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )

        # Create test data
        self.manufacturer = Manufacturer.objects.create(name='Canon')
        self.mount = Mount.objects.create(mount='Canon EF')

    def test_camera_list_requires_login(self):
        """Test that camera list view requires authentication."""
        response = self.client.get(reverse('schema:camera-list'))
        # Should redirect to login page
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/accounts/login'))

    def test_camera_create_requires_login(self):
        """Test that camera create view requires authentication."""
        response = self.client.get(reverse('schema:camera-create'))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/accounts/login'))

    def test_camera_create_form_loads_when_authenticated(self):
        """Test that camera create form loads for authenticated users."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('schema:camera-create'))
        self.assertEqual(response.status_code, 200)
        # Verify form is in context
        self.assertIn('form', response.context)

    def test_lens_create_requires_login(self):
        """Test that lens create view requires authentication."""
        response = self.client.get(reverse('schema:lens-create'))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/accounts/login'))

    def test_lens_create_form_loads_when_authenticated(self):
        """Test that lens create form loads for authenticated users."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('schema:lens-create'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('form', response.context)


class FilteredListViewsTestCase(TestCase):
    """Test views with filtering and pagination."""

    def setUp(self):
        """Set up test client and user."""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )

        # Create batteries for testing lists
        self.battery1 = Battery.objects.create(
            name='Alkaline AA',
            chemistry='ALKALINE',
            voltage=1.5,
        )
        self.battery2 = Battery.objects.create(
            name='Lithium CR2032',
            chemistry='LITHIUM',
            voltage=3.0,
        )

    def test_battery_list_loads_all_items(self):
        """Test that battery list loads and displays all batteries."""
        response = self.client.get(reverse('schema:battery-list'))
        self.assertEqual(response.status_code, 200)
        # Check both batteries are present in page
        self.assertIn('Alkaline AA', str(response.content))
        self.assertIn('Lithium CR2032', str(response.content))

    def test_search_view_loads(self):
        """Test that search view loads."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('schema:search'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'search.html')

    def test_search_view_with_query(self):
        """Test search view with search query."""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(
            reverse('schema:search'),
            {'q': 'Battery'}
        )
        self.assertEqual(response.status_code, 200)
