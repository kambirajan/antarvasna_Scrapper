from django.contrib import admin
from .models import ScrapedPost


@admin.register(ScrapedPost)
class ScrapedPostAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "slug",
        "url",
        "created_at",
    )

    search_fields = (
        "title",
        "slug",
        "url",
    )

    list_filter = ("created_at",)