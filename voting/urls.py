from django.urls import path
from . import views

urlpatterns = [
    path('booth/', views.VotingView.as_view(), name='voting_booth'),
    path('confirm/', views.VoteConfirmView.as_view(), name='vote_confirm'),
]
