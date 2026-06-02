from django.contrib.auth.models import User
from django.db import models


class Server(models.Model):
    name = models.CharField(max_length=100)
    ip = models.GenericIPAddressField()
    os = models.CharField(max_length=100, default="Linux")
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.ip})"


class Service(models.Model):
    STATUS_CHOICES = [
        ('running', 'Running'),
        ('stopped', 'Stopped'),
        ('error', 'Error'),
    ]

    name = models.CharField(max_length=100)
    server = models.ForeignKey(Server, on_delete=models.CASCADE, related_name='services')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='running')
    port = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} — {self.server.name}"


class LogEntry(models.Model):
    ip = models.GenericIPAddressField()
    method = models.CharField(max_length=10)
    url = models.TextField()
    status_code = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)
    source = models.CharField(max_length=255, default="inconnu")
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True, blank=True, related_name='logs')

    def __str__(self):
        return f"{self.ip} - {self.url} - {self.status_code}"


class UserActivity(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    action = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)
    ip = models.GenericIPAddressField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} — {self.action}"