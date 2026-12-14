from django.db.models import Count, Q
from django.views.generic import ListView, DetailView

from .models import Client, Manager
from .mixins import DataMixin


class ClientListView(DataMixin, ListView):
    model = Client
    template_name = "clients/client_list.html"
    context_object_name = "clients"
    paginate_by = 5
    title = "Клиенты"

    def get_queryset(self):
        qs = super().get_queryset()
        query = self.request.GET.get("q", "").strip()
        if query:
            qs = qs.filter(name__icontains=query)
        status = self.request.GET.get("status", "").strip()
        if status:
            qs = qs.filter(status=status)
        sort = self.request.GET.get("sort", "name")
        if sort in ["name", "-name", "created", "-created"]:
            qs = qs.order_by(sort)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["query"] = self.request.GET.get("q", "").strip()
        ctx["status"] = self.request.GET.get("status", "").strip()
        ctx["sort"] = self.request.GET.get("sort", "name")
        return ctx


class ClientDetailView(DataMixin, DetailView):
    model = Client
    template_name = "clients/client_detail.html"
    context_object_name = "client"
    slug_url_kwarg = "slug"
    title = "Клиент"

    def get_queryset(self):
        return Client.objects.prefetch_related("contacts", "deals__manager")


class ManagerLoadView(DataMixin, ListView):
    model = Manager
    template_name = "clients/managers_load.html"
    context_object_name = "managers"
    title = "Менеджеры с доступной нагрузкой"

    def get_queryset(self):
        return Manager.objects.annotate(
            open_count=Count("deals", filter=Q(deals__stage="Открыта"))
        ).filter(open_count__lt=5).order_by("open_count", "name")
