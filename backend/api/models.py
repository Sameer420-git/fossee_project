from django.db import models

class Dataset(models.Model):
    uploaded_at = models.DateTimeField(auto_now_add=True)

    columns = models.JSONField(default=list, blank=True)
    rows = models.JSONField(default=list, blank=True)
    numeric_summary = models.JSONField(default=dict, blank=True)
    categorical_summary = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"Dataset {self.id} - {self.uploaded_at}"
