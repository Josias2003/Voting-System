from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse
from django.views import View
from django.utils import timezone
from django.db import transaction

from users.views import VoterRequiredMixin
from elections.models import Election, Candidate
from .models import Vote, OTPToken
from core.utils import send_otp_email, verify_otp

class VotingView(VoterRequiredMixin, View):
    """
    Displays the active election and candidates, and handles the provisional vote casting.
    """
    def get(self, request):
        active_elections = Election.objects.filter(is_active=True).order_by('-start_date')
        
        # Find the first election that is currently open for voting
        current_election = next((e for e in active_elections if e.is_voting_open), None)

        if not current_election:
            messages.info(request, "There is currently no active election open for voting.")
            return render(request, 'voting/voting_status.html', {'status': 'no_active_election'})

        # Check if the voter has already cast a confirmed vote in this election
        if Vote.objects.filter(voter=request.user, election=current_election, is_confirmed=True).exists():
            messages.warning(request, "You have already cast and confirmed your vote for this election.")
            return render(request, 'voting/voting_status.html', {'status': 'already_voted', 'election': current_election})

        candidates = current_election.candidates.all()
        
        context = {
            'election': current_election,
            'candidates': candidates,
        }
        return render(request, 'voting/voting_booth.html', context)

    def post(self, request):
        candidate_id = request.POST.get('candidate_id')
        
        if not candidate_id:
            messages.error(request, "You must select a candidate to vote.")
            return redirect('voting_booth')

        try:
            candidate = Candidate.objects.get(id=candidate_id)
            election = candidate.election
        except Candidate.DoesNotExist:
            messages.error(request, "Invalid candidate selected.")
            return redirect('voting_booth')

        # Basic election and role checks
        if not election.is_voting_open:
            messages.error(request, "Voting is not currently open for this election.")
            return redirect('voting_booth')

        if not request.user.is_voter:
            messages.error(request, "Only registered voters can cast a vote.")
            return redirect('voting_booth')

        # Check for existing confirmed vote
        if Vote.objects.filter(voter=request.user, election=election, is_confirmed=True).exists():
            messages.warning(request, "You have already cast and confirmed your vote for this election.")
            return redirect('voting_booth')

        # Use a transaction to ensure atomicity
        try:
            with transaction.atomic():
                # 1. Delete any unconfirmed/provisional votes for this voter/election
                Vote.objects.filter(voter=request.user, election=election, is_confirmed=False).delete()

                # 2. Create the new provisional vote
                provisional_vote = Vote.objects.create(
                    voter=request.user,
                    election=election,
                    candidate=candidate,
                    is_confirmed=False # Important: starts as unconfirmed
                )
                
                # 3. Send OTP for confirmation
                if send_otp_email(request.user, purpose="VOTE"):
                    # Store the provisional vote ID in the session for verification
                    request.session['provisional_vote_id'] = provisional_vote.id
                    messages.info(request, "A 6-digit confirmation code has been sent to your email. You must verify your vote.")
                    return redirect('vote_confirm')
                else:
                    # If email fails, delete the provisional vote and show error
                    provisional_vote.delete()
                    messages.error(request, "Failed to send confirmation email. Please try again.")
                    return redirect('voting_booth')

        except Exception as e:
            messages.error(request, f"An error occurred during vote casting: {e}")
            return redirect('voting_booth')

class VoteConfirmView(VoterRequiredMixin, View):
    """
    Handles the OTP verification to finalize the vote.
    """
    def get(self, request):
        provisional_vote_id = request.session.get('provisional_vote_id')
        if not provisional_vote_id:
            messages.error(request, "No vote waiting for confirmation.")
            return redirect('voting_booth')
        
        try:
            provisional_vote = Vote.objects.get(id=provisional_vote_id, voter=request.user, is_confirmed=False)
        except Vote.DoesNotExist:
            messages.error(request, "Invalid or expired provisional vote.")
            return redirect('voting_booth')

        context = {
            'email': request.user.email,
            'election_title': provisional_vote.election.title,
        }
        return render(request, 'voting/vote_confirm.html', context)

    def post(self, request):
        otp_code = request.POST.get('otp_code')
        provisional_vote_id = request.session.get('provisional_vote_id')

        if not otp_code:
            messages.error(request, "Please enter the 6-digit code.")
            return redirect('vote_confirm')

        try:
            provisional_vote = Vote.objects.get(id=provisional_vote_id, voter=request.user, is_confirmed=False)
        except Vote.DoesNotExist:
            messages.error(request, "Invalid or expired provisional vote. Please try voting again.")
            return redirect('voting_booth')

        # Verify the OTP
        token = verify_otp(request.user, otp_code, purpose="VOTE")

        if token:
            # OTP is valid, finalize the vote
            provisional_vote.is_confirmed = True
            provisional_vote.timestamp = timezone.now() # Update timestamp to confirmation time
            provisional_vote.save()
            
            # Clear the session variable
            del request.session['provisional_vote_id']
            
            messages.success(request, f"Your vote for {provisional_vote.candidate.name} in {provisional_vote.election.title} has been successfully confirmed and recorded!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid or expired confirmation code.")
            # Re-render the confirmation page
            context = {
                'email': request.user.email,
                'election_title': provisional_vote.election.title,
            }
            return render(request, 'voting/vote_confirm.html', context)
