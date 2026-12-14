class DataMixin:
    title = ""
    extra_context = None

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["title"] = self.title
        if self.extra_context:
            ctx.update(self.extra_context)
        return ctx
