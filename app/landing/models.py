from django.db import models
from model_utils.models import SoftDeletableModel
from tinymce.models import HTMLField


class SiteSettings(models.Model):
    """Singleton model for site-wide settings editable via the Django admin."""

    auth_enabled = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return "Site Settings"

    @classmethod
    def load(cls):
        """Return the singleton settings instance, creating it if needed."""
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class Section(SoftDeletableModel):
    slug = models.SlugField(max_length=255, unique=True)
    title = models.CharField(max_length=255, blank=True, default="")
    name = models.CharField(max_length=255)
    content = HTMLField()
    order = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name

    class Meta(object):
        ordering = ["order"]


class Sponsor(SoftDeletableModel):
    TIER_CHOICES = [("major", "Major"), ("minor", "Minor")]

    name = models.CharField(max_length=255, verbose_name="company name")
    logo = models.ImageField(upload_to="sponsors/logos/", verbose_name="company logo")
    description = models.TextField(verbose_name="company description")
    website_url = models.URLField()
    tier = models.CharField(max_length=20, choices=TIER_CHOICES, default="minor", verbose_name="sponsorship tier")
    order = models.PositiveIntegerField(default=0, verbose_name="display order")
    is_active = models.BooleanField(default=True, verbose_name="active")

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["order", "name"]
