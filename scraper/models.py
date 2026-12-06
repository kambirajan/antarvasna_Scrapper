from django.db import models


class ScrapedPost(models.Model):
    url = models.URLField(max_length=1000, unique=True)
    slug = models.CharField(max_length=500, blank=True)
    category = models.JSONField(default=list, blank=True)
    title = models.TextField(blank=True)
    content = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title or self.slug

    class Meta:
        ordering = ['-created_at']
