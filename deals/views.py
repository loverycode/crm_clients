from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Sum, Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, TemplateView,
)

from clients.mixins import DataMixin
from clients.models import Client, Manager
from .models import Deal
from .forms import DealFilterForm, DealForm


class DealQuerysetMixin:
    """Ограничение выборки сделок по текущему пользователю."""

    def get_queryset(self):
        qs = super().get_queryset().select_related("client", "manager")
        user = self.request.user
        if user.is_staff or user.is_superuser:
            return qs
        return qs.filter(manager__user=user)


class DealListView(LoginRequiredMixin, DealQuerysetMixin, DataMixin, ListView):
    model = Deal
    template_name = "deals/deal_list.html"
    context_object_name = "deals"
    paginate_by = 5
    title = "Сделки"

    def get_queryset(self):
        qs = super().get_queryset()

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


class DealDetailView(LoginRequiredMixin, DealQuerysetMixin, DataMixin, DetailView):
    model = Deal
    template_name = "deals/deal_detail.html"
    context_object_name = "deal"
    pk_url_kwarg = "deal_id"
    title = "Сделка"

    def get_queryset(self):
        return super().get_queryset().select_related("contact")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        deal = self.object
        open_count = deal.manager.deals.filter(stage=Deal.Stage.OPEN).count()
        ctx["manager_available"] = open_count < 5
        ctx["can_edit"] = (
            self.request.user.is_staff
            or deal.manager.user_id == self.request.user.id
        )
        return ctx


class StatisticsView(LoginRequiredMixin, DataMixin, TemplateView):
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


class DealCreateView(LoginRequiredMixin, DataMixin, CreateView):
    model = Deal
    form_class = DealForm
    template_name = "deals/deal_form.html"
    success_url = reverse_lazy("deals:list")
    title = "Создание сделки"

    def form_valid(self, form):
        manager = getattr(self.request.user, "manager_profile", None)
        if manager is None:
            raise PermissionDenied(
                "Ваша учётная запись не привязана к менеджеру. "
                "Обратитесь к администратору."
            )
        form.instance.manager = manager
        return super().form_valid(form)


class DealUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    model = Deal
    form_class = DealForm
    template_name = "deals/deal_form.html"
    context_object_name = "deal"
    pk_url_kwarg = "deal_id"
    success_url = reverse_lazy("deals:list")
    title = "Редактирование сделки"

    def get_object(self, queryset=None):
        deal = super().get_object(queryset=queryset)
        user = self.request.user
        if not (user.is_staff or deal.manager.user_id == user.id):
            raise PermissionDenied("Вы не можете редактировать чужую сделку.")
        return deal


class DealCancelView(LoginRequiredMixin, View):
    """Отмена сделки: смена stage на CANCELLED, без удаления."""

    def post(self, request, deal_id):
        deal = get_object_or_404(Deal, pk=deal_id)
        user = request.user
        if not (user.is_staff or deal.manager.user_id == user.id):
            raise PermissionDenied("Вы не можете отменить чужую сделку.")
        if deal.stage == Deal.Stage.CANCELLED:
            return redirect("deals:detail", deal_id=deal.pk)
        deal.stage = Deal.Stage.CANCELLED
        deal.save(update_fields=["stage"])
        return redirect("deals:detail", deal_id=deal.pk)
