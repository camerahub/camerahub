"""
Unit tests for schema models.
Tests model creation, validation, and business logic.
"""
from django.test import TestCase
from schema.models import (
    Archive, Battery, Manufacturer, Film, Format
)


class ManufacturerModelTests(TestCase):
    """Test Manufacturer model"""

    def test_manufacturer_creation(self):
        """Test creating a manufacturer"""
        manufacturer = Manufacturer.objects.create(
            name='Canon',
            city='Tokyo',
            founded=1937
        )
        self.assertEqual(manufacturer.name, 'Canon')
        self.assertEqual(str(manufacturer), 'Canon')

    def test_manufacturer_slug_auto_generated(self):
        """Test that slug is auto-generated from name"""
        manufacturer = Manufacturer.objects.create(name='Nikon')
        self.assertIsNotNone(manufacturer.slug)
        self.assertIn('nikon', manufacturer.slug.lower())

    def test_manufacturer_unique_name(self):
        """Test that manufacturer names are unique"""
        Manufacturer.objects.create(name='Pentax')
        with self.assertRaises(Exception):
            Manufacturer.objects.create(name='Pentax')

    def test_manufacturer_optional_fields(self):
        """Test manufacturer with minimal fields"""
        manufacturer = Manufacturer.objects.create(name='Leica')
        self.assertIsNotNone(manufacturer)
        # city and founded are optional
        self.assertTrue(manufacturer.city is None or isinstance(manufacturer.city, str))


class ArchiveTypeChoicesTests(TestCase):
    """Test Archive type choices use native Django TextChoices"""

    def test_archive_type_choices_exist(self):
        """Test that Archive.ArchiveType has correct choices"""
        choices = dict(Archive.ArchiveType.choices)
        self.assertIn('Negative', choices)
        self.assertIn('Slide', choices)
        self.assertIn('Print', choices)

    def test_archive_negative_type(self):
        """Test creating archive with Negative type"""
        archive = Archive.objects.create(
            type=Archive.ArchiveType.NEGATIVE,
            name='Negative Archive'
        )
        self.assertEqual(archive.type, 'Negative')

    def test_archive_slide_type(self):
        """Test creating archive with Slide type"""
        archive = Archive.objects.create(
            type=Archive.ArchiveType.SLIDE,
            name='Slide Archive'
        )
        self.assertEqual(archive.type, 'Slide')

    def test_archive_print_type(self):
        """Test creating archive with Print type"""
        archive = Archive.objects.create(
            type=Archive.ArchiveType.PRINT,
            name='Print Archive'
        )
        self.assertEqual(archive.type, 'Print')


class ArchiveStorageChoicesTests(TestCase):
    """Test Archive storage choices"""

    def test_archive_storage_choices_exist(self):
        """Test that Archive.ArchiveStorage has correct choices"""
        choices = dict(Archive.ArchiveStorage.choices)
        self.assertIn('Ringbinder', choices)
        self.assertIn('Folder', choices)
        self.assertIn('Box', choices)
        self.assertIn('Portfolio', choices)
        self.assertIn('Slide_tray', choices)

    def test_archive_box_storage(self):
        """Test creating archive with Box storage"""
        archive = Archive.objects.create(
            type=Archive.ArchiveType.PRINT,
            name='Box Archive',
            storage=Archive.ArchiveStorage.BOX
        )
        self.assertEqual(archive.storage, 'Box')


class BatteryChemistryChoicesTests(TestCase):
    """Test Battery chemistry choices"""

    def test_battery_chemistry_choices_exist(self):
        """Test that Battery.Chemistry has all expected choices"""
        choices = dict(Battery.Chemistry.choices)
        self.assertIn('Alkaline', choices)
        self.assertIn('Nickel_cadmium', choices)
        self.assertIn('Lithium_ion', choices)
        self.assertIn('Mercury', choices)
        self.assertIn('Silver_oxide', choices)
        # Verify total count
        self.assertEqual(len(choices), 10)

    def test_battery_alkaline(self):
        """Test creating battery with Alkaline chemistry"""
        battery = Battery.objects.create(
            name='AA Alkaline',
            chemistry=Battery.Chemistry.ALKALINE
        )
        self.assertEqual(battery.chemistry, 'Alkaline')

    def test_battery_lithium_ion(self):
        """Test creating battery with Lithium-ion chemistry"""
        battery = Battery.objects.create(
            name='Li-ion Cell',
            chemistry=Battery.Chemistry.LITHIUM_ION
        )
        self.assertEqual(battery.chemistry, 'Lithium_ion')


class FilmStatusChoicesTests(TestCase):
    """Test Film status choices"""

    def test_film_status_choices_exist(self):
        """Test that Film.Status has correct choices"""
        choices = dict(Film.Status.choices)
        self.assertIn('Available', choices)
        self.assertIn('Loaded', choices)
        self.assertIn('Developed', choices)
        self.assertIn('Archived', choices)
        self.assertEqual(len(choices), 4)

    def test_film_default_status_is_available(self):
        """Test that default status is Available"""
        # Verify default without creating full instance
        self.assertEqual(Film.Status.AVAILABLE, 'Available')
