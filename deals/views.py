from django.db.models import Count, Sum, Q
from django.urls import reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    TemplateView,
)

from clients.mixins import DataMixin
from clients.models import Client, Manager
from .models import Deal
from .forms import DealFilterForm, DealForm


class DealListView(DataMixin, ListView):
    model = Deal
    template_name = "deals/deal_list.html"
    context_object_name = "deals"
    paginate_by = 5
    title = "Сделки"

    def get_queryset(self):
        qs = super().get_queryset().select_related("client", "manager")

        form = DealFilterForm(self.request.GET or None)
        if form.is_bound and form.is_valid():
            cd = form.cleaned_data
            if cd.get("stage"):
                qs = qs.filter(stage=cd["stage"])
            if cd.get("client"):
                qs = qs.filter(client=cd["client"])
            if cd.get("manager"):
                qs = qs.filter(manager=cd["manager"])
            sort = cd.get("sort") or "id"
        else:
            sort = self.request.GET.get("sort", "id")
            if sort not in ["id", "-id", "amount", "-amount", "stage"]:
                sort = "id"

        return qs.order_by(sort)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["form"] = DealFilterForm(self.request.GET or None)
        ctx["clients"] = Client.objects.all()
        ctx["stages"] = Deal.Stage.choices
        return ctx


class DealDetailView(DataMixin, DetailView):
    model = Deal
    template_name = "deals/deal_detail.html"
    context_object_name = "deal"
    pk_url_kwarg = "deal_id"
    title = "Сделка"

    def get_queryset(self):
        return Deal.objects.select_related("client", "manager", "contact")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        deal = self.object
        open_count = deal.manager.deals.filter(stage=Deal.Stage.OPEN).count()
        ctx["manager_available"] = open_count < 5
        return ctx


class StatisticsView(DataMixin, TemplateView):
    template_name = "deals/statistics.html"
    title = "Статистика"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        ctx["by_client"] = Client.objects.annotate(
            deals_count=Count("deals"),
            total_amount=Sum("deals__amount"),
        ).order_by("-deals_count", "name")

        ctx["by_manager"] = Manager.objects.annotate(
            deals_count=Count(
                "deals", filter=Q(deals__stage=Deal.Stage.OPEN)
            ),
            total_amount=Sum(
                "deals__amount", filter=Q(deals__amount__gt=0)
            ),
        ).order_by("-deals_count", "name")

        total_stats = Deal.objects.aggregate(
            total_count=Count("id"),
            total_amount=Sum("amount"),
        )
        ctx["total_count"] = total_stats["total_count"] or 0
        ctx["total_amount"] = total_stats["total_amount"] or 0
        return ctx


class DealCreateView(DataMixin, CreateView):
    model = Deal
    form_class = DealForm
    template_name = "deals/deal_form.html"
    success_url = reverse_lazy("deals:list")
    title = "Создание сделки"


class DealUpdateView(DataMixin, UpdateView):
    model = Deal
    form_class = DealForm
    template_name = "deals/deal_form.html"
    context_object_name = "deal"
    pk_url_kwarg = "deal_id"
    success_url = reverse_lazy("deals:list")
    title = "Редактирование сделки"
