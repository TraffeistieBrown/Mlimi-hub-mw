import io
import tempfile
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from subscriptions.models import PackageDefinition, Subscription
from .models import ScanResult

RESULT = {'status': 'healthy', 'label': 'Healthy', 'confidence': 0.8, 'model_version': 'test', 'advice': 'Looks fine', 'guidance': 'Looks fine', 'recommendation': 'Looks fine'}


@override_settings(MEDIA_ROOT=tempfile.mkdtemp(prefix='mlimi-test-media-'))
class ScannerUploadLocationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(phone_number='+265994444444', password='FarmStrong123!', full_name='Scanner Farmer')
        package, _ = PackageDefinition.objects.get_or_create(code='SCAN', defaults={'name': 'Mlimi Scan', 'monthly_scan_allowance': 30})
        Subscription.objects.create(user=self.user, package=package, status='trial', duration='weekly',
                                    start_date=timezone.now() - timedelta(days=1), end_date=timezone.now() + timedelta(days=6))
        self.client.force_login(self.user)
        self.url = reverse('scanner:scan')

    def post_scan(self, upload, **extra):
        data = {'category': 'crop', 'subject_name': 'Maize', 'image': upload}
        data.update(extra)
        with patch('scanner.views.analyse_upload', return_value=RESULT):
            return self.client.post(self.url, data)

    def test_scan_page_offers_camera_upload_and_optional_device_location(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'Take a photo')
        self.assertContains(response, 'Upload photo or document')
        self.assertContains(response, 'capture="environment"')
        self.assertContains(response, 'Use my location')
        # Location arrives only via hidden device-filled inputs: no text inputs to type one.
        self.assertContains(response, 'type="hidden" name="latitude"')
        self.assertNotContains(response, 'name="location_text"')

    def test_photo_scan_saves_device_coordinates(self):
        upload = SimpleUploadedFile('leaf.jpg', b'\xff\xd8\xff fake jpeg', content_type='image/jpeg')
        response = self.post_scan(upload, latitude='-13.9626', longitude='33.7742', location_accuracy_m='25')
        self.assertEqual(response.status_code, 302)
        scan = ScanResult.objects.get(user=self.user)
        self.assertAlmostEqual(scan.latitude, -13.9626)
        self.assertAlmostEqual(scan.longitude, 33.7742)
        self.assertEqual(scan.location_accuracy_m, 25.0)

    def test_pdf_document_scan_is_accepted(self):
        upload = SimpleUploadedFile('report.pdf', b'%PDF-1.4 fake', content_type='application/pdf')
        response = self.post_scan(upload)
        self.assertEqual(response.status_code, 302)
        scan = ScanResult.objects.get(user=self.user)
        self.assertTrue(scan.image.name.endswith('.pdf'))
        self.assertTrue(scan.is_document)
        self.assertIsNone(scan.latitude)

    def test_docx_and_txt_documents_are_accepted(self):
        from docx import Document
        buffer = io.BytesIO()
        document = Document()
        document.add_paragraph('Tomato leaves have yellow spots')
        document.save(buffer)
        docx_upload = SimpleUploadedFile('notes.docx', buffer.getvalue(), content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        self.assertEqual(self.post_scan(docx_upload).status_code, 302)
        txt_upload = SimpleUploadedFile('notes.txt', b'Goat not eating', content_type='text/plain')
        self.assertEqual(self.post_scan(txt_upload).status_code, 302)
        self.assertEqual(ScanResult.objects.filter(user=self.user).count(), 2)

    def test_invalid_coordinates_are_ignored_not_saved(self):
        upload = SimpleUploadedFile('leaf.jpg', b'\xff\xd8\xff fake jpeg', content_type='image/jpeg')
        response = self.post_scan(upload, latitude='999', longitude='not-a-number')
        self.assertEqual(response.status_code, 302)
        scan = ScanResult.objects.get(user=self.user)
        self.assertIsNone(scan.latitude)
        self.assertIsNone(scan.longitude)

    def test_unsupported_file_type_is_rejected(self):
        upload = SimpleUploadedFile('evil.exe', b'MZ', content_type='application/octet-stream')
        response = self.post_scan(upload)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please add a photo')
        self.assertEqual(ScanResult.objects.filter(user=self.user).count(), 0)
