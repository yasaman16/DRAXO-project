"""
URL configuration for DRAX project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

# from django.contrib import admin
# from django.urls import path, include
# from Dpages import views as pages_views

# urlpatterns = [
#     path('admin/', admin.site.urls),
    
#     path('Daccount/', include('Daccount.urls')),
    
#     path('', pages_views.home_view, name='home'), 

#     path('Dstore', include('Dstore.urls')),
# ]

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include

from . import seo

urlpatterns = [
    path('robots.txt', seo.robots, name='robots'),
    path('sitemap.xml', seo.sitemap, name='sitemap'),
    path('admin/', admin.site.urls),
    path('Daccount/', include('Daccount.urls')),
    path('Dstore/', include('Dstore.urls')),
    path('', include('Dpages.urls')), 
    path('Dorder/', include('Dorder.urls')),
    path('blog/', include('Dblog.urls')),
    path('contact/', include('Dsupport.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
