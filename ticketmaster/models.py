from django.db import models


class SavedEvent(models.Model):

    STATUS_CHOICES = [
        ("interested", "Interested"),
        ("going", "Going"),
        ("bought", "Tickets bought"),
    ]

    event_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    date = models.DateField(null=True, blank=True)
    time = models.TimeField(null=True, blank=True)
    venue = models.CharField(max_length=255, blank=True)
    city_state = models.CharField(max_length=255, blank=True)
    image_url = models.URLField(max_length=500, blank=True)
    ticket_url = models.URLField(max_length=500, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="interested")
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "time", "name"]

    def __str__(self):
        return self.name

    @property
    def status_badge(self):
        return {"interested": "text-bg-secondary", "going": "text-bg-primary", "bought": "text-bg-success"}[self.status]
