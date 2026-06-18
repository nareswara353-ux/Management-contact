from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

app_name = 'contacts'

urlpatterns = [
    path('', views.contact_list, name='contact_list'),
    path('detail/<int:pk>/', views.contact_detail, name='contact_detail'),
    path('create/', views.contact_create, name='contact_create'),
    path('update/<int:pk>/', views.contact_update, name='contact_update'),
    path('delete/<int:pk>/', views.contact_delete, name='contact_delete'),
    path('trash/', views.trash_list, name='trash_list'),
    path('restore/<int:pk>/', views.restore_contact, name='restore_contact'),
    path('hard-delete/<int:pk>/', views.hard_delete_contact, name='hard_delete_contact'),
    path('export/', views.export_contacts, name='export_contacts'),
    path('import/', views.import_contacts, name='import_contacts'),
    path('vcard/<int:pk>/', views.download_vcard, name='download_vcard'),
    path('send-email/<int:pk>/', views.send_email, name='send_email'),
    path('bulk-action/', views.bulk_action, name='bulk_action'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('api/upcoming-birthdays/', views.upcoming_birthdays_api, name='upcoming_birthdays_api'),
    path('merge/', views.merge_contacts, name='merge_contacts'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/'), name='logout'),
]