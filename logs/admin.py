
from django.contrib import admin
from .models import Server, Service, LogEntry, UserActivity


@admin.register(Server)
class ServerAdmin(admin.ModelAdmin):
    list_display = ['name', 'ip', 'os', 'created_at']
    search_fields = ['name', 'ip']


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'server', 'status', 'port', 'created_at']
    list_filter = ['status', 'server']
    search_fields = ['name']


@admin.register(LogEntry)
class LogEntryAdmin(admin.ModelAdmin):
    list_display = ['ip', 'method', 'url', 'status_code', 'service', 'source', 'timestamp']
    list_filter = ['status_code', 'method', 'service']
    search_fields = ['ip', 'url']


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'ip', 'timestamp']
    list_filter = ['user']