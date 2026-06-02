from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.db.models import Count
from django.http import HttpResponse
from django.utils.timezone import now
import json, csv, re

from .models import LogEntry, Server, Service, UserActivity


log_pattern = re.compile(
    r'(?P<ip>\d+\.\d+\.\d+\.\d+).*?"(?P<method>\w+)\s(?P<url>\S+).*?"\s(?P<status>\d{3})'
)

def is_admin(user):
    return user.is_staff


# ─── AUTH ───────────────────────────────────────────

def login_view(request):
    error = None
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            UserActivity.objects.create(
                user=user,
                action="Connexion",
                ip=request.META.get('REMOTE_ADDR')
            )
            return redirect('/')
        else:
            error = "Identifiants incorrects"
    return render(request, "logs/login.html", {"error": error})


def logout_view(request):
    if request.user.is_authenticated:
        UserActivity.objects.create(
            user=request.user,
            action="Déconnexion",
            ip=request.META.get('REMOTE_ADDR')
        )
    logout(request)
    return redirect('/login/')


# ─── DASHBOARD ──────────────────────────────────────

@login_required(login_url='/login/')
def dashboard(request):
    source = request.GET.get('source')
    service_id = request.GET.get('service')

    all_logs = LogEntry.objects.all()
    if source:
        all_logs = all_logs.filter(source=source)
    if service_id:
        all_logs = all_logs.filter(service_id=service_id)

    logs = all_logs.order_by('-timestamp')[:50]

    top_ips = list(all_logs.values('ip').annotate(total=Count('ip')).order_by('-total')[:10])
    top_pages = list(all_logs.values('url').annotate(total=Count('url')).order_by('-total')[:10])
    status_data = list(all_logs.values('status_code').annotate(total=Count('status_code')).order_by('-total'))

    sources = LogEntry.objects.values_list('source', flat=True).distinct()
    services = Service.objects.select_related('server').all()

    return render(request, "logs/dashboard.html", {
        "logs": logs,
        "sources": sources,
        "services": services,
        "current_source": source,
        "current_service": service_id,
        "top_ips_json": json.dumps(top_ips),
        "top_pages_json": json.dumps(top_pages),
        "status_json": json.dumps(status_data),
    })


# ─── UPLOAD ─────────────────────────────────────────

@login_required(login_url='/login/')
def upload_logs(request):
    if request.method == "POST":
        file = request.FILES.get('file')
        service_id = request.POST.get('service')

        if not file:
            services = Service.objects.all()
            return render(request, "logs/upload.html", {"error": "Aucun fichier envoyé", "services": services})

        content = file.read().decode('utf-8', errors='ignore')
        lines = content.splitlines()
        source_name = file.name
        service = Service.objects.filter(id=service_id).first() if service_id else None

        created = 0
        for line in lines:
            match = log_pattern.search(line)
            if match:
                LogEntry.objects.create(
                    ip=match.group("ip"),
                    method=match.group("method"),
                    url=match.group("url"),
                    status_code=int(match.group("status")),
                    source=source_name,
                    service=service
                )
                created += 1

        UserActivity.objects.create(
            user=request.user,
            action=f"Import de {created} logs depuis {source_name}",
            ip=request.META.get('REMOTE_ADDR')
        )

        services = Service.objects.all()
        return render(request, "logs/upload.html", {"created": created, "source": source_name, "services": services})

    services = Service.objects.all()
    return render(request, "logs/upload.html", {"services": services})


# ─── LOGS ────────────────────────────────────────────

@login_required(login_url='/login/')
def logs_view(request):
    service_id = request.GET.get('service')
    source = request.GET.get('source')
    status = request.GET.get('status')

    logs = LogEntry.objects.select_related('service').order_by('-timestamp')

    if service_id:
        logs = logs.filter(service_id=service_id)
    if source:
        logs = logs.filter(source=source)
    if status:
        logs = logs.filter(status_code__startswith=status)

    services = Service.objects.all()
    sources = LogEntry.objects.values_list('source', flat=True).distinct()

    return render(request, "logs/logs.html", {
        "logs": logs[:200],
        "services": services,
        "sources": sources,
        "current_service": service_id,
        "current_source": source,
        "current_status": status,
    })


# ─── SERVICES ────────────────────────────────────────

@login_required(login_url='/login/')
def services_view(request):
    services = Service.objects.select_related('server').annotate(log_count=Count('logs'))
    return render(request, "logs/services.html", {"services": services})


# ─── SERVERS ─────────────────────────────────────────

@login_required(login_url='/login/')
def servers_view(request):
    servers = Server.objects.prefetch_related('services').annotate(service_count=Count('services'))
    return render(request, "logs/servers.html", {"servers": servers})


# ─── USERS ───────────────────────────────────────────

@login_required(login_url='/login/')
@user_passes_test(is_admin, login_url='/login/')
def users_view(request):
    users = User.objects.prefetch_related('activities').annotate(activity_count=Count('activities'))
    activities = UserActivity.objects.select_related('user').order_by('-timestamp')[:50]
    return render(request, "logs/users.html", {"users": users, "activities": activities})


# ─── EXPORT ──────────────────────────────────────────

@login_required(login_url='/login/')
def export_logs(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="logs.csv"'
    writer = csv.writer(response)
    writer.writerow(['IP', 'URL', 'STATUS', 'SOURCE', 'SERVICE', 'DATE'])
    for log in LogEntry.objects.select_related('service').all():
        writer.writerow([log.ip, log.url, log.status_code, log.source, log.service.name if log.service else '', log.timestamp])
    return response