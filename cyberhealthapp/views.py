from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Count
from .forms import CustomUserCreationForm
from .models import AttackType, Industry
from django.http import HttpResponse
import openpyxl
from django.db.models.functions import TruncMonth
from .models import Incident
from .forms import CommentForm


def index(request):
    last_incidents = Incident.objects.order_by("-date_reported")[:10]
    return render(request, "index.html", {"incidents": last_incidents})


def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'register.html', {'form': form})


def incidents(request):
    incident_list = Incident.objects.all().order_by('-date_incident')

    attack_type = request.GET.get('attack_type')
    industry = request.GET.get('industry')
    country = request.GET.get('country')
    severity = request.GET.get('severity')
    export_type = request.GET.get('export')

    if attack_type and attack_type != 'all':
        incident_list = incident_list.filter(attack_type__id=attack_type)
    if industry and industry != 'all':
        incident_list = incident_list.filter(industry__id=industry)
    if country:
        incident_list = incident_list.filter(country__icontains=country)
    if severity and severity != 'all':
        incident_list = incident_list.filter(severity=severity)

    if export_type == "excel":
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Інциденти"
        ws.append(["Назва", "Тип атаки", "Галузь", "Країна", "Критичність", "Дата", "Джерело"])
        for inc in incident_list:
            ws.append([
                inc.title,
                inc.attack_type.name if inc.attack_type else "",
                inc.industry.name if inc.industry else "",
                inc.country,
                inc.get_severity_display(),
                str(inc.date_incident),
                inc.source or ""
            ])
        response = HttpResponse(content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response["Content-Disposition"] = 'attachment; filename="incidents.xlsx"'
        wb.save(response)
        return response

    context = {
        'incidents': incident_list,
        'attack_types': AttackType.objects.all(),
        'industries': Industry.objects.all(),
        'filter_values': {
            'attack_type': attack_type or 'all',
            'industry': industry or 'all',
            'country': country or '',
            'severity': severity or 'all',
        }
    }
    return render(request, 'incidents.html', context)


def analytics(request):
    incidents_by_country = Incident.objects.values("country").annotate(total=Count("id")).order_by("-total")
    incidents_by_industry = Incident.objects.values("industry__name").annotate(total=Count("id")).order_by("-total")
    incidents_by_attack_type = Incident.objects.values("attack_type__name").annotate(total=Count("id")).order_by("-total")
    incidents_by_severity = Incident.objects.values("severity").annotate(total=Count("id"))
    incidents_by_month = (
        Incident.objects.annotate(month=TruncMonth("date_incident"))
        .values("month")
        .annotate(total=Count("id"))
        .order_by("month")
    )

    context = {
        "incidents_by_country": list(incidents_by_country),
        "incidents_by_industry": list(incidents_by_industry),
        "incidents_by_attack_type": list(incidents_by_attack_type),
        "incidents_by_severity": list(incidents_by_severity),
        "incidents_by_month": list(incidents_by_month),
    }
    return render(request, "analytics.html", context)


def incident_detail(request, pk):
    incident = get_object_or_404(Incident, pk=pk)
    comments = incident.comments.order_by("-created_at")

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.incident = incident
            comment.author = request.user
            comment.save()
            return redirect("incident_detail", pk=incident.pk)
    else:
        form = CommentForm()

    return render(request, "incident_detail.html", {
        "incident": incident,
        "comments": comments,
        "form": form,
    })
