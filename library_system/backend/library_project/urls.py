"""library_project/urls.py"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenRefreshView

from django.http import HttpResponse


def home(request):
    return HttpResponse("Library System API Running")

urlpatterns = [
    path('', home),
    path('admin/', admin.site.urls),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/', include('accounts.urls')),
    path('api/', include('books.urls')),
    path('api/', include('loans.urls')),
    path('api/', include('reservations.urls')),
    path('api/', include('fines.urls')),
    path('api/', include('dashboard.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
