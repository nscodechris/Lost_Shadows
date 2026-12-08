from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Adventure

class SaveManagement313Tests(TestCase):
    def setUp(self):
        User=get_user_model()
        self.owner=User.objects.create_user(username='owner313')
        self.other=User.objects.create_user(username='other313')
        self.slot=Adventure.objects.create(owner=self.owner,name='Test save',state={},revision=2)
        self.foreign=Adventure.objects.create(owner=self.other,name='Private save',state={},revision=2)
        self.client.force_login(self.owner)
        self.url=reverse('lobby')
    def payload(self,slot=None,revision=2,confirm='yes'):
        return dict(operation='delete_save',slot=(slot or self.slot).pk,revision=revision,confirm=confirm)
    def test_management_page_is_owner_scoped(self):
        response=self.client.get(self.url+'?manage=1')
        self.assertContains(response,'Test save')
        self.assertNotContains(response,'Private save')
    def test_confirmed_deletion_only_own_slot(self):
        response=self.client.post(self.url,self.payload())
        self.assertEqual(response.status_code,302)
        self.assertFalse(Adventure.objects.filter(pk=self.slot.pk).exists())
        self.assertTrue(Adventure.objects.filter(pk=self.foreign.pk).exists())
    def test_confirmation_required(self):
        self.assertEqual(self.client.post(self.url,self.payload(confirm='')).status_code,400)
        self.assertTrue(Adventure.objects.filter(pk=self.slot.pk).exists())
    def test_foreign_slot_rejected(self):
        self.assertEqual(self.client.post(self.url,self.payload(self.foreign)).status_code,404)
        self.assertTrue(Adventure.objects.filter(pk=self.foreign.pk).exists())
    def test_stale_revision_rejected(self):
        self.client.post(self.url,self.payload(revision=1))
        self.assertTrue(Adventure.objects.filter(pk=self.slot.pk).exists())
