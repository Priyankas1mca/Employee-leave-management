from django.urls import path
from . import views

app_name = 'leave_app'

urlpatterns = [
    path('', views.home, name='home'), 
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('apply/', views.apply_leave, name='apply_leave'),
    path('my-leaves/', views.my_leaves, name='my_leaves'),
    path('all-leaves/', views.all_leave_requests, name='all_leaves'),
]
