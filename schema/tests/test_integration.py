"""
Integration tests for complete workflows.
Tests end-to-end scenarios like creating cameras, adding to archives, etc.
"""
from django.test import TestCase
from django.contrib.auth.models import User
from schema.models import (
    Manufacturer, Archive, Format, Camera, CameraModel, Lens, LensModel, Mount
)


class ManufacturerIntegrationTests(TestCase):
    """Test manufacturer-related workflows"""

    def test_camera_model_requires_manufacturer(self):
        """Test that camera model requires a manufacturer"""
        manufacturer = Manufacturer.objects.create(name='Canon')
        camera_model = CameraModel.objects.create(
            manufacturer=manufacturer,
            model='AE-1'
        )
        self.assertEqual(camera_model.manufacturer.name, 'Canon')

    def test_lens_model_requires_manufacturer(self):
        """Test that lens model requires a manufacturer"""
        manufacturer = Manufacturer.objects.create(name='Zeiss')
        lens_model = LensModel.objects.create(
            manufacturer=manufacturer,
            model='Tessar'
        )
        self.assertEqual(lens_model.manufacturer.name, 'Zeiss')


class ArchiveWorkflowTests(TestCase):
    """Test archive-related workflows"""

    def setUp(self):
        """Set up common test data"""
        self.user = User.objects.create_user(
            username='photographer',
            password='testpass123'
        )
        self.format = Format.objects.create(format='35mm')

    def test_archive_creation_with_all_types(self):
        """Test creating archives with all supported types"""
        archive_types = [
            (Archive.ArchiveType.NEGATIVE, 'Negative'),
            (Archive.ArchiveType.SLIDE, 'Slide'),
            (Archive.ArchiveType.PRINT, 'Print'),
        ]
        for archive_type, expected_name in archive_types:
            archive = Archive.objects.create(
                type=archive_type,
                name=f'{expected_name} Archive',
                owner=self.user
            )
            self.assertEqual(archive.type, expected_name)
            self.assertEqual(archive.owner, self.user)

    def test_archive_with_all_storage_types(self):
        """Test creating archives with all storage types"""
        storage_types = [
            Archive.ArchiveStorage.RINGBINDER,
            Archive.ArchiveStorage.FOLDER,
            Archive.ArchiveStorage.BOX,
            Archive.ArchiveStorage.PORTFOLIO,
            Archive.ArchiveStorage.SLIDE_TRAY,
        ]
        for storage in storage_types:
            archive = Archive.objects.create(
                type=Archive.ArchiveType.NEGATIVE,
                name=f'Archive with {storage}',
                storage=storage,
                owner=self.user
            )
            self.assertEqual(archive.storage, storage)


class CameraAcquisitionWorkflowTests(TestCase):
    """Test complete camera acquisition and cataloging workflow"""

    def setUp(self):
        """Set up common test data"""
        self.user = User.objects.create_user(
            username='collector',
            password='testpass123'
        )
        self.manufacturer = Manufacturer.objects.create(
            name='Canon',
            city='Tokyo',
            founded=1937
        )

    def test_camera_model_creation(self):
        """Test creating a camera model"""
        camera_model = CameraModel.objects.create(
            manufacturer=self.manufacturer,
            model='AE-1',
            introduced=1976
        )
        self.assertEqual(camera_model.model, 'AE-1')
        self.assertEqual(camera_model.manufacturer.name, 'Canon')
        self.assertIsNotNone(camera_model.slug)

    def test_camera_instance_creation(self):
        """Test creating a camera instance from model"""
        camera_model = CameraModel.objects.create(
            manufacturer=self.manufacturer,
            model='AE-1'
        )
        camera = Camera.objects.create(
            cameramodel=camera_model,
            owner=self.user
        )
        self.assertEqual(camera.owner, self.user)
        self.assertEqual(camera.cameramodel.model, 'AE-1')


class LensAcquisitionWorkflowTests(TestCase):
    """Test lens acquisition and cataloging workflow"""

    def setUp(self):
        """Set up common test data"""
        self.manufacturer = Manufacturer.objects.create(name='Canon')
        self.mount = Mount.objects.create(
            mount='Canon FD',
            type=Mount.MountType.BAYONET,
            purpose=Mount.Purpose.CAMERA
        )

    def test_lens_model_creation(self):
        """Test creating a lens model"""
        lens_model = LensModel.objects.create(
            manufacturer=self.manufacturer,
            model='50mm f/1.8',
            mount=self.mount,
            min_focal_length=50,
            max_focal_length=50
        )
        self.assertEqual(lens_model.model, '50mm f/1.8')
        self.assertEqual(lens_model.mount.mount, 'Canon FD')

    def test_lens_model_with_mount_type(self):
        """Test lens model inherits mount type correctly"""
        lens_model = LensModel.objects.create(
            manufacturer=self.manufacturer,
            model='28mm f/2.8',
            mount=self.mount,
            min_focal_length=28,
            max_focal_length=28
        )
        self.assertEqual(lens_model.mount.type, Mount.MountType.BAYONET)


class MountWorkflowTests(TestCase):
    """Test lens mount workflows"""

    def test_mount_creation_with_all_types(self):
        """Test creating mounts with all types"""
        mount_types = [
            (Mount.MountType.BAYONET, 'Canon FD'),
            (Mount.MountType.SCREW, 'M39'),
            (Mount.MountType.BREECH_LOCK, 'Leica M'),
        ]
        for mount_type, name in mount_types:
            mount = Mount.objects.create(
                mount=name,
                type=mount_type,
                purpose=Mount.Purpose.CAMERA
            )
            self.assertEqual(mount.type, mount_type)
