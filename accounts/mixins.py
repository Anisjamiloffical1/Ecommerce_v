from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import Http404


class AdminRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if getattr(request.user, "role", None) != "admin":
            raise Http404()
        return super().dispatch(request, *args, **kwargs)

