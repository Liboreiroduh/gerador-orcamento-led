from django.urls import path
from . import views

app_name = 'catalogo'

urlpatterns = [
    path('', views.catalogo_lista, name='catalogo_lista'),
    path('painel/<int:pk>/', views.painel_detalhe, name='painel_detalhe'),
    path('controladora/<int:pk>/', views.controladora_detalhe, name='controladora_detalhe'),
]