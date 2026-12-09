from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.test import TestCase, Client
from django.urls import reverse
from engine.rules import create_adventure
from .models import Adventure

class AccountPrivacy410(TestCase):
    @classmethod
    def setUpTestData(cls):
        U = get_user_model()
        cls.user = U.objects.create_user(username="delete-me", password="Local-Password-410")
        cls.other = U.objects.create_user(username="keep-me", password="Other-Password-410")
        cls.save = Adventure.objects.create(owner=cls.user, name="Private save", state=create_adventure())
        cls.other_save = Adventure.objects.create(owner=cls.other, name="Other save", state=create_adventure())

    def setUp(self):
        self.client.force_login(self.user)
        self.url = reverse("account_delete")

    def test_get_is_read_only(self):
        self.assertContains(self.client.get(self.url), "Delete my account and saves")
        self.assertTrue(get_user_model().objects.filter(pk=self.user.pk).exists())
        self.assertTrue(Adventure.objects.filter(pk=self.save.pk).exists())

    def test_requires_authentication_and_csrf(self):
        self.assertEqual(Client().get(self.url).status_code, 302)
        c = Client(enforce_csrf_checks=True)
        c.force_login(self.user)
        self.assertEqual(c.post(self.url, {"password":"Local-Password-410", "confirm":"on"}).status_code, 403)

    def test_wrong_password_or_no_confirmation(self):
        for data in ({"password":"wrong", "confirm":"on"}, {"password":"Local-Password-410"}):
            self.assertEqual(self.client.post(self.url, data).status_code, 200)
            self.assertTrue(get_user_model().objects.filter(pk=self.user.pk).exists())
            self.assertTrue(Adventure.objects.filter(pk=self.save.pk).exists())

    def test_only_own_account_and_sessions_deleted(self):
        another_device = Client()
        another_device.force_login(self.user)
        other_client = Client()
        other_client.force_login(self.other)
        old_session = another_device.session.session_key
        other_session = other_client.session.session_key
        result = self.client.post(self.url, {"password":"Local-Password-410", "confirm":"on",
                                             "user_id": self.other.pk})
        self.assertRedirects(result, reverse("home"))
        self.assertFalse(get_user_model().objects.filter(pk=self.user.pk).exists())
        self.assertFalse(Adventure.objects.filter(pk=self.save.pk).exists())
        self.assertTrue(Adventure.objects.filter(pk=self.other_save.pk).exists())
        self.assertTrue(get_user_model().objects.filter(pk=self.other.pk).exists())
        self.assertFalse(Session.objects.filter(session_key=old_session).exists())
        self.assertTrue(Session.objects.filter(session_key=other_session).exists())
        self.assertEqual(another_device.get(reverse("lobby")).status_code, 302)

    def test_export_is_private_and_contains_only_own_saves(self):
        url = reverse("account_export")
        result = self.client.get(url)
        self.assertEqual(result.status_code, 200)
        self.assertIn("no-store", result["Cache-Control"])
        self.assertEqual([x["name"] for x in result.json()["adventures"]], ["Private save"])
        self.assertNotIn("password", result.json())
        self.assertEqual(Client().get(url).status_code, 302)

    def test_public_privacy_links_to_authenticated_deletion(self):
        r = Client().get(reverse("privacy"))
        self.assertContains(r, reverse("account_delete"))
        self.assertContains(r, "server backups")
        self.assertEqual(Client().get(reverse("account_delete")).status_code, 302)

    def test_staff_account_protected(self):
        self.user.is_staff = True
        self.user.save(update_fields=["is_staff"])
        self.assertEqual(self.client.post(self.url, {"password":"Local-Password-410", "confirm":"on"}).status_code, 200)
        self.assertTrue(get_user_model().objects.filter(pk=self.user.pk).exists())
