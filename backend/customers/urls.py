from django.urls import path
from . import views

urlpatterns = [
    path("customers/",views.CustomerView,name="customer-view"),
    
]
