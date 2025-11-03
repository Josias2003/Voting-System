from django.shortcuts import render, get_object_or_404
from django.views import View
from django.contrib import messages
from django.db.models import Count

from users.views import ManagerRequiredMixin
from .models import Election
from voting.models import Vote
from core.viz_utils import generate_results_chart, get_voting_statistics

class ElectionResultsView(ManagerRequiredMixin, View):
    """
    Displays the detailed results and statistics for a specific election.
    Only accessible by the Voting Manager.
    """
    def get(self, request, election_id):
        election = get_object_or_404(Election, id=election_id)
        
        # Check if the election is finished and results are published
        if not election.is_finished and not election.results_published:
            messages.info(request, "Results are not yet available for this election.")
            return render(request, 'elections/results_not_available.html', {'election': election})

        # Get all confirmed votes for the election
        confirmed_votes = Vote.objects.filter(
            election=election,
            is_confirmed=True
        ).select_related('candidate', 'voter')

        # 1. Generate the bar chart visualization
        chart_data_url = generate_results_chart(election, confirmed_votes)

        # 2. Calculate statistics
        stats = get_voting_statistics(election, confirmed_votes)
        
        # 3. Get detailed candidate results
        candidate_results = confirmed_votes.values('candidate__name').annotate(
            vote_count=Count('candidate')
        ).order_by('-vote_count')
        
        total_votes = stats['total_confirmed_votes']
        
        detailed_results = []
        for result in candidate_results:
            count = result['vote_count']
            percentage = (count / total_votes * 100) if total_votes > 0 else 0
            detailed_results.append({
                'name': result['candidate__name'],
                'count': count,
                'percentage': f"{percentage:.2f}%"
            })

        context = {
            'election': election,
            'chart_data_url': chart_data_url,
            'stats': stats,
            'detailed_results': detailed_results,
        }
        return render(request, 'elections/election_results.html', context)

class ElectionListView(ManagerRequiredMixin, View):
    """
    Lists all elections for the Manager to view status and results.
    """
    def get(self, request):
        elections = Election.objects.all().order_by('-start_date')
        context = {
            'elections': elections,
        }
        return render(request, 'elections/election_list.html', context)
