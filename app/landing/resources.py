from import_export import resources

from .models import Section, Sponsor


class SectionResource(resources.ModelResource):
    class Meta:
        model = Section
        import_id_fields = ("id",)
        fields = (
            "id",
            "name",
            "content",
            "order",
            "is_removed",
        )
        skip_unchanged = True
        report_skipped = True


class SponsorResource(resources.ModelResource):
    class Meta:
        model = Sponsor
        import_id_fields = ("id",)
        fields = (
            "id",
            "name",
            "logo",
            "description",
            "website_url",
            "tier",
            "order",
            "is_active",
            "is_removed",
        )
        skip_unchanged = True
        report_skipped = True
