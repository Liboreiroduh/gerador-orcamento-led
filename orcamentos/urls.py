from django.urls import path
from . import views

app_name = 'orcamentos'

urlpatterns = [
    path('', views.orcamento_lista, name='orcamento_lista'),
    path('novo/', views.orcamento_novo, name='orcamento_novo'),
    path('<int:pk>/', views.orcamento_detalhe, name='orcamento_detalhe'),
    path('<int:pk>/pdf/', views.orcamento_pdf, name='orcamento_pdf'),
    path('calcular-item-personalizado/', views.calcular_item_personalizado, name='calcular_item_personalizado'),
    path('calcular-frete/', views.calcular_frete_ajax, name='calcular_frete_ajax'),
]