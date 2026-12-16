from django.contrib.auth import authenticate, get_user_model
from django.test import TestCase
from django.urls import reverse

from .backends import EmailBackend
from .forms import CustomUserCreationForm, LoginForm
from .models import SiteSettings, Sponsor

User = get_user_model()

PASSWORD = "Str0ng!Passw0rd"


class EmailBackendTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="juan",
            email="juan@example.com",
            password=PASSWORD,
            first_name="Juan",
            last_name="Dela Cruz",
        )

    def test_authenticate_with_email(self):
        user = authenticate(username="juan@example.com", password=PASSWORD)
        self.assertEqual(user, self.user)

    def test_authenticate_with_email_is_case_insensitive(self):
        user = authenticate(username="JUAN@Example.COM", password=PASSWORD)
        self.assertEqual(user, self.user)

    def test_authenticate_rejects_wrong_password(self):
        user = authenticate(username="juan@example.com", password="wrong")
        self.assertIsNone(user)

    def test_authenticate_rejects_username(self):
        user = authenticate(username="juan", password=PASSWORD)
        self.assertIsNone(user)

    def test_authenticate_rejects_missing_credentials(self):
        self.assertIsNone(authenticate(username=None, password=None))
        self.assertIsNone(authenticate(username="juan@example.com", password=None))

    def test_backend_get_user(self):
        backend = EmailBackend()
        self.assertEqual(backend.get_user(self.user.pk), self.user)
        self.assertIsNone(backend.get_user(999999))


class UserCreationFormTests(TestCase):
    def test_register_form_generates_username(self):
        form = CustomUserCreationForm(
            data={
                "first_name": "Maria",
                "last_name": "Santos",
                "email": "Maria@Example.com",
                "password1": PASSWORD,
                "password2": PASSWORD,
            }
        )
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertEqual(user.email, "maria@example.com")
        # A non-empty username is auto-generated from the email.
        self.assertTrue(user.username)
        self.assertNotIn("@", user.username)

    def test_register_form_rejects_duplicate_email_case_insensitive(self):
        User.objects.create_user(username="existing", email="existing@example.com", password=PASSWORD)
        form = CustomUserCreationForm(
            data={
                "first_name": "Other",
                "last_name": "Person",
                "email": "EXISTING@Example.com",
                "password1": PASSWORD,
                "password2": PASSWORD,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_login_form_uses_email_field(self):
        form = LoginForm()
        self.assertEqual(form.fields["username"].label, "Email address")


class RegistrationViewTests(TestCase):
    def setUp(self):
        settings = SiteSettings.load()
        settings.auth_enabled = True
        settings.save()
        self.user = User.objects.create_user(
            username="juan",
            email="juan@example.com",
            password=PASSWORD,
            first_name="Juan",
            last_name="Dela Cruz",
        )

    def test_login_page_uses_email_label(self):
        response = self.client.get(reverse("landing:login"))
        self.assertContains(response, "Email address")
        self.assertNotContains(response, ">Username<")

    def test_register_page_has_no_username_field(self):
        response = self.client.get(reverse("landing:register"))
        self.assertNotContains(response, 'name="username"')
        self.assertContains(response, "Email address")
        self.assertContains(response, "First name")
        self.assertContains(response, "Last name")

    def test_login_with_email_authenticates(self):
        response = self.client.post(
            reverse("landing:login"),
            {"username": "JUAN@example.com", "password": PASSWORD},
            follow=True,
        )
        self.assertTrue(response.context["user"].is_authenticated)

    def test_login_with_username_is_rejected(self):
        response = self.client.post(
            reverse("landing:login"),
            {"username": "juan", "password": PASSWORD},
            follow=True,
        )
        self.assertFalse(response.context["user"].is_authenticated)

    def test_register_creates_user(self):
        response = self.client.post(
            reverse("landing:register"),
            {
                "first_name": "Ana",
                "last_name": "Reyes",
                "email": "ana@example.com",
                "password1": PASSWORD,
                "password2": PASSWORD,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(email__iexact="ana@example.com").exists())

    def test_register_rejects_duplicate_email(self):
        response = self.client.post(
            reverse("landing:register"),
            {
                "first_name": "Other",
                "last_name": "Person",
                "email": "juan@example.com",
                "password1": PASSWORD,
                "password2": PASSWORD,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already exists")

    def test_logout_requires_post(self):
        self.client.login(username="juan@example.com", password=PASSWORD)
        response = self.client.get(reverse("landing:logout"))
        self.assertEqual(response.status_code, 405)

    def test_logout_post_logs_out(self):
        self.client.login(username="juan@example.com", password=PASSWORD)
        response = self.client.post(reverse("landing:logout"), follow=True)
        self.assertFalse(response.context["user"].is_authenticated)


class AdminLoginFormTests(TestCase):
    def test_admin_login_uses_email_label(self):
        response = self.client.get("/admin/login/")
        self.assertContains(response, "Email address")
        self.assertNotContains(response, ">Username<")


class SiteSettingsAuthTests(TestCase):
    def setUp(self):
        self.settings = SiteSettings.load()
        self.settings.auth_enabled = False
        self.settings.save()

    def test_login_page_redirects_when_auth_disabled(self):
        response = self.client.get(reverse("landing:login"))
        self.assertRedirects(response, reverse("landing:landing"))

    def test_login_post_redirects_when_auth_disabled(self):
        response = self.client.post(
            reverse("landing:login"),
            {"username": "juan@example.com", "password": PASSWORD},
            follow=True,
        )
        self.assertRedirects(response, reverse("landing:landing"))

    def test_register_page_redirects_when_auth_disabled(self):
        response = self.client.get(reverse("landing:register"))
        self.assertRedirects(response, reverse("landing:landing"))

    def test_register_post_redirects_when_auth_disabled(self):
        response = self.client.post(
            reverse("landing:register"),
            {
                "first_name": "Ana",
                "last_name": "Reyes",
                "email": "ana@example.com",
                "password1": PASSWORD,
                "password2": PASSWORD,
            },
            follow=True,
        )
        self.assertRedirects(response, reverse("landing:landing"))
        self.assertFalse(User.objects.filter(email__iexact="ana@example.com").exists())

    def test_navbar_hides_auth_links_when_disabled(self):
        response = self.client.get(reverse("landing:landing"))
        self.assertNotContains(response, 'href="/login/"')
        self.assertNotContains(response, 'href="/register"')

    def test_navbar_shows_auth_links_when_enabled(self):
        self.settings.auth_enabled = True
        self.settings.save()
        response = self.client.get(reverse("landing:landing"))
        self.assertContains(response, 'href="/login/"')
        self.assertContains(response, 'href="/register"')


class SponsorSectionTests(TestCase):
    def make_sponsor(self, name, tier="major", order=0, is_active=True):
        return Sponsor.objects.create(
            name=name,
            logo=f"sponsors/logos/{name.lower().replace(' ', '-')}.png",
            description=f"About {name}.",
            website_url=f"https://{name.lower().replace(' ', '')}.example.com/",
            tier=tier,
            order=order,
            is_active=is_active,
        )

    def get_homepage(self):
        response = self.client.get(reverse("landing:landing"))
        self.assertEqual(response.status_code, 200)
        return response.content.decode()

    def test_active_sponsors_render_grouped_between_events_and_people(self):
        self.make_sponsor("Minor One", tier="minor")
        self.make_sponsor("Major One", tier="major")
        html = self.get_homepage()
        self.assertIn("Our Sponsors", html)
        self.assertIn("Yearlong Sponsors", html)
        self.assertEqual(html.count("Visit website"), 2)
        self.assertIn(
            "Thank you to our sponsors for supporting our community initiatives throughout the year.",
            html,
        )
        for text in (
            "Major One",
            "About Major One.",
            "https://majorone.example.com/",
            "/media/sponsors/logos/major-one.png",
            "Minor One",
        ):
            self.assertIn(text, html)
        self.assertLess(html.index("Featured Events"), html.index("Yearlong Sponsors"))
        self.assertLess(html.index("Yearlong Sponsors"), html.index("The People Behind PythonPH"))
        self.assertLess(html.index("Major Sponsors"), html.index("Minor Sponsors"))

    def test_within_tier_order_then_name(self):
        self.make_sponsor("Zulu Major", order=1)
        self.make_sponsor("Alpha Major", order=1)
        self.make_sponsor("First Major", order=0)
        html = self.get_homepage()
        self.assertLess(html.index("First Major"), html.index("Alpha Major"))
        self.assertLess(html.index("Alpha Major"), html.index("Zulu Major"))

    def test_no_sponsors_hides_section(self):
        html = self.get_homepage()
        self.assertNotIn("Yearlong Sponsors", html)
        self.assertNotIn("Thank you to our sponsors", html)

    def test_inactive_and_removed_sponsors_are_hidden(self):
        self.make_sponsor("Hidden Inactive", is_active=False)
        removed = self.make_sponsor("Hidden Removed")
        removed.delete()
        html = self.get_homepage()
        self.assertNotIn("Yearlong Sponsors", html)
        self.assertNotIn("Hidden Inactive", html)
        self.assertNotIn("Hidden Removed", html)

    def test_empty_tier_is_hidden(self):
        self.make_sponsor("Only Minor", tier="minor")
        html = self.get_homepage()
        self.assertIn("Minor Sponsors", html)
        self.assertNotIn("Major Sponsors", html)

    def test_major_only_hides_minor_tier(self):
        self.make_sponsor("Only Major", tier="major")
        html = self.get_homepage()
        self.assertIn("Major Sponsors", html)
        self.assertNotIn("Minor Sponsors", html)

    def test_sponsor_defaults_and_invalid_tier(self):
        sponsor = Sponsor(
            name="Defaults", logo="sponsors/logos/d.png", description="d", website_url="https://example.com/"
        )
        self.assertEqual(sponsor.tier, "minor")
        self.assertTrue(sponsor.is_active)
        self.assertEqual(sponsor.order, 0)
        sponsor.tier = "platinum"
        with self.assertRaises(Exception):
            sponsor.full_clean()

    def test_admin_changelist_and_add_page(self):
        admin_user = User.objects.create_superuser(
            username="admin", email="admin@example.com", password="test-pass-12345"
        )
        self.client.force_login(admin_user)
        for url_name in ("admin:landing_sponsor_changelist", "admin:landing_sponsor_add"):
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 200, url_name)
