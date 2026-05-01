from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Association URLs
    path('associations/', views.associations_list, name='associations'),
    path('associations/create/', views.association_create, name='association_create'),
    path('associations/<int:id>/', views.association_detail, name='association_detail'),
    path('associations/<int:id>/delete/', views.association_delete, name='association_delete'),
    
    # Beneficiaire URLs
    path('beneficiaires/', views.beneficiaires_list, name='beneficiaires'),
    path('beneficiaires/create/', views.beneficiaire_create, name='beneficiaire_create'),
    path('beneficiaires/<int:id>/', views.beneficiaire_detail, name='beneficiaire_detail'),
    path('beneficiaires/<int:id>/delete/', views.beneficiaire_delete, name='beneficiaire_delete'),
    
    # Aide URLs
    path('aides/', views.aides_list, name='aides'),
    path('aides/create/', views.aide_create, name='aide_create'),
    
    # Don URLs
    path('api/dons/<int:id>/affecter_a_beneficiaire/', views.api_affecter_don, name='api_affecter_don'),
    path('dons/', views.dons_list, name='dons'),
    path('dons/create/', views.don_create, name='don_create'),

# Add after existing urls
path('api/aides/<int:id>/approuver/', views.api_approuver_aide, name='api_approuver_aide'),
path('api/aides/<int:id>/distribuer/', views.api_distribuer_aide, name='api_distribuer_aide'),
path('api/aides/<int:id>/annuler/', views.api_annuler_aide, name='api_annuler_aide'),
path('api/dons/<int:id>/confirmer_reception/', views.api_confirmer_don, name='api_confirmer_don'),

   # API endpoints for actions
path('api/aides/<int:id>/approuver/', views.api_approuver_aide, name='api_approuver_aide'),
path('api/aides/<int:id>/distribuer/', views.api_distribuer_aide, name='api_distribuer_aide'),
path('api/aides/<int:id>/annuler/', views.api_annuler_aide, name='api_annuler_aide'),
path('api/dons/<int:id>/confirmer/', views.api_confirmer_don, name='api_confirmer_don'),

path('beneficiaires/api/list/', views.beneficiaires_api_list, name='beneficiaires_api_list'),
path('api/dons/<int:id>/affecter/', views.api_affecter_don, name='api_affecter_don'),
]