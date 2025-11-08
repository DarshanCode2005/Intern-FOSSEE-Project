from django.urls import path
from . import views
from . import auth_views

urlpatterns = [
    # Authentication endpoints
    path('auth/register/', auth_views.register, name='register'),
    path('auth/login/', auth_views.login_view, name='login'),
    path('auth/logout/', auth_views.logout_view, name='logout'),
    path('auth/refresh/', auth_views.refresh_token_view, name='refresh_token'),
    path('auth/profile/', auth_views.user_profile, name='user_profile'),
    
    # Equipment endpoints (require authentication)
    path('upload/', views.FileUploadView.as_view(), name='upload'),
    path('summary/<int:dataset_id>/', views.get_summary, name='summary'),
    path('history/', views.get_history, name='history'),
    path('dataset/<int:dataset_id>/', views.get_dataset_data, name='dataset_data'),
    path('report/<int:dataset_id>/', views.generate_pdf_report, name='generate_report'),
]

