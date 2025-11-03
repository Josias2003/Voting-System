from django.urls import path
from . import views

urlpatterns = [
    path('list/', views.ElectionListView.as_view(), name='election_list'),
    path('<int:election_id>/results/', views.ElectionResultsView.as_view(), name='election_results'),
]
