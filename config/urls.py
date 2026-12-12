from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path("", include("core.urls")),
    path("", include("catalog.urls")),
    path("accounts/", include("accounts.urls")),
    path("studio/", include("studio.urls")),
    path("backoffice/", include("backoffice.urls")),
    path("orders/", include("orders.urls")),
    path("analytics/", include("analytics.urls")),
]

# On the laptop Django serves uploaded photos itself; static() does nothing when DEBUG
# is False, because on PythonAnywhere the web server serves /media/ directly.
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)