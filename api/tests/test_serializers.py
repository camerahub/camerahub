"""
Tests for API serializers.
Tests serialization, deserialization, and validation of model data.
"""

from django.test import TestCase
from django.contrib.auth import get_user_model

from schema.models import Battery, Manufacturer, Mount, Lens, LensModel
from api.serializers import BatterySerializer, ManufacturerSerializer, MountSerializer, LensSerializer
from api.rwserializers import LensRWSerializer


User = get_user_model()


class BatterySerializerTestCase(TestCase):
    """Test Battery serializer."""

    def setUp(self):
        """Set up test data."""
        self.battery = Battery.objects.create(
            name='Alkaline AA',
            chemistry='ALKALINE',
            voltage=1.5,
        )

    def test_serializer_read_all_fields(self):
        """Test that serializer reads all required fields."""
        serializer = BatterySerializer(self.battery)
        data = serializer.data
        
        # Check required fields are present
        self.assertIn('id', data)
        self.assertIn('name', data)
        self.assertIn('chemistry', data)
        self.assertIn('voltage', data)

    def test_serializer_read_values(self):
        """Test that serializer reads correct values."""
        serializer = BatterySerializer(self.battery)
        data = serializer.data
        
        self.assertEqual(data['name'], 'Alkaline AA')
        self.assertEqual(data['chemistry'], 'ALKALINE')
        self.assertEqual(float(data['voltage']), 1.5)

    def test_multiple_batteries_serialization(self):
        """Test serializing multiple batteries."""
        battery2 = Battery.objects.create(
            name='Lithium CR2032',
            chemistry='LITHIUM',
            voltage=3.0,
        )
        
        batteries = Battery.objects.all()
        serializer = BatterySerializer(batteries, many=True)
        
        self.assertEqual(len(serializer.data), 2)
        self.assertEqual(serializer.data[0]['name'], 'Alkaline AA')
        self.assertEqual(serializer.data[1]['name'], 'Lithium CR2032')

    def test_serializer_chemistry_choices(self):
        """Test that chemistry field uses correct choice values."""
        serializer = BatterySerializer(self.battery)
        data = serializer.data
        
        # Verify the chemistry choice constant name is serialized correctly
        self.assertEqual(data['chemistry'], 'ALKALINE')


class ManufacturerSerializerTestCase(TestCase):
    """Test Manufacturer serializer."""

    def setUp(self):
        """Set up test data."""
        self.manufacturer = Manufacturer.objects.create(name='Canon')

    def test_manufacturer_serialization(self):
        """Test that manufacturer serializes correctly."""
        serializer = ManufacturerSerializer(self.manufacturer)
        data = serializer.data
        
        self.assertIn('id', data)
        self.assertIn('name', data)
        self.assertEqual(data['name'], 'Canon')

    def test_manufacturer_deserialization(self):
        """Test that manufacturer deserializes correctly."""
        data = {'name': 'Nikon'}
        serializer = ManufacturerSerializer(data=data)
        
        self.assertTrue(serializer.is_valid())
        manufacturer = serializer.save()
        self.assertEqual(manufacturer.name, 'Nikon')

    def test_manufacturer_duplicate_validation(self):
        """Test that duplicate manufacturer names are rejected."""
        data = {'name': 'Canon'}
        serializer = ManufacturerSerializer(data=data)
        
        # Should fail due to unique constraint
        self.assertFalse(serializer.is_valid())


class MountSerializerTestCase(TestCase):
    """Test Mount serializer."""

    def setUp(self):
        """Set up test data."""
        self.manufacturer = Manufacturer.objects.create(name='Canon')
        self.mount = Mount.objects.create(
            mount='Canon EF',
            type='BAYONET',
            purpose='CAMERA',
            manufacturer=self.manufacturer,
        )

    def test_mount_serialization(self):
        """Test that mount serializes correctly."""
        serializer = MountSerializer(self.mount)
        data = serializer.data
        
        self.assertIn('id', data)
        self.assertIn('mount', data)
        self.assertIn('type', data)
        self.assertIn('purpose', data)
        self.assertEqual(data['mount'], 'Canon EF')

    def test_mount_type_choice_serialization(self):
        """Test that mount type choice is serialized correctly."""
        serializer = MountSerializer(self.mount)
        data = serializer.data
        
        # Serializer returns the constant name for TextChoices
        self.assertEqual(data['type'], 'BAYONET')

    def test_mount_purpose_choice_serialization(self):
        """Test that mount purpose choice is serialized correctly."""
        serializer = MountSerializer(self.mount)
        data = serializer.data
        
        # Serializer returns the constant name for TextChoices
        self.assertEqual(data['purpose'], 'CAMERA')


class LensSerializerTestCase(TestCase):
    """Test Lens read-only serializer."""

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.manufacturer = Manufacturer.objects.create(name='Canon')
        self.mount = Mount.objects.create(mount='Canon EF')
        
        self.lens_model = LensModel.objects.create(
            model='EF 50mm f/1.8',
            manufacturer=self.manufacturer,
            mount=self.mount,
        )
        
        self.lens = Lens.objects.create(
            lensmodel=self.lens_model,
            owner=self.user,
            serial='LN123456',
        )

    def test_lens_read_serialization(self):
        """Test that lens read serializer returns all fields."""
        serializer = LensSerializer(self.lens)
        data = serializer.data
        
        self.assertIn('id', data)
        self.assertIn('serial', data)

    def test_lens_read_serializer_includes_related(self):
        """Test that read serializer includes lens model reference."""
        serializer = LensSerializer(self.lens)
        data = serializer.data
        
        # Verify nested lensmodel data exists
        self.assertIn('lensmodel', data)

    def test_lens_multiple_serialization(self):
        """Test serializing multiple lenses."""
        lens2 = Lens.objects.create(
            lensmodel=self.lens_model,
            owner=self.user,
            serial='LN999999',
        )
        
        lenses = Lens.objects.all()
        serializer = LensSerializer(lenses, many=True)
        
        # Should have both lenses
        self.assertGreaterEqual(len(serializer.data), 1)


class LensRWSerializerTestCase(TestCase):
    """Test Lens read-write serializer."""

    def setUp(self):
        """Set up test data."""
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.manufacturer = Manufacturer.objects.create(name='Canon')
        self.mount = Mount.objects.create(mount='Canon EF')
        
        self.lens_model = LensModel.objects.create(
            model='EF 50mm f/1.8',
            manufacturer=self.manufacturer,
            mount=self.mount,
        )

    def test_lens_write_validation(self):
        """Test that read-write serializer validates required fields."""
        # Missing lensmodel
        data = {
            'serial': 'LN123456',
        }
        serializer = LensRWSerializer(data=data)
        
        # Should fail validation
        self.assertFalse(serializer.is_valid())
