from django.contrib import admin
from django.shortcuts import redirect
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from users.views import add_skill, remove_skill, skill_autocomplete

urlpatterns = [
    path('', lambda request: redirect('/users/list/'), name='home'),
    path('admin/', admin.site.urls),
    path('users/', include('users.urls')),
    path('users/skill/add/', add_skill, name='add_skill'),
    path('users/skill/remove/', remove_skill, name='remove_skill'),
    path('api/skills/autocomplete/', skill_autocomplete, name='skill_autocomplete'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)