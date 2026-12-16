
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    path('api/competitions/', include('competitions.urls')),

    path('api/accounts/', include('accounts.urls')),
]
