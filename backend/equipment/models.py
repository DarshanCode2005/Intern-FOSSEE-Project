from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
import json


class EquipmentDataset(models.Model):
    """Model to store uploaded CSV datasets (keeping only last 5 per user)"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='datasets')
    uploaded_at = models.DateTimeField(default=timezone.now)
    filename = models.CharField(max_length=255)
    total_count = models.IntegerField()
    avg_flowrate = models.FloatField()
    avg_pressure = models.FloatField()
    avg_temperature = models.FloatField()
    type_distribution = models.JSONField()  # Store equipment type distribution
    raw_data = models.JSONField()  # Store the actual equipment data
    
    class Meta:
        ordering = ['-uploaded_at']
        indexes = [
            models.Index(fields=['user', '-uploaded_at']),
        ]
        
    def __str__(self):
        return f"{self.filename} - {self.user.username} - {self.uploaded_at.strftime('%Y-%m-%d %H:%M')}"

