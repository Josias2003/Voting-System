import matplotlib.pyplot as plt
import io
import urllib, base64
from collections import Counter
import numpy as np

def generate_results_chart(election, confirmed_votes):
    """
    Generates a bar chart of the confirmed election results.
    Returns the chart as a base64 encoded image string.
    """
    # 1. Tally the votes
    candidate_counts = Counter(v.candidate.name for v in confirmed_votes)
    
    # 2. Get candidate names and vote totals
    candidates = [c.name for c in election.candidates.all()]
    votes = [candidate_counts.get(c, 0) for c in candidates]
    
    # 3. Create the figure and axes
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # 4. Plot the data
    y_pos = np.arange(len(candidates))
    bars = ax.barh(y_pos, votes, color='skyblue')
    
    # 5. Add labels and title
    ax.set_yticks(y_pos)
    ax.set_yticklabels(candidates)
    ax.invert_yaxis()  # Labels read top-to-bottom
    ax.set_xlabel('Number of Confirmed Votes')
    ax.set_title(f'Final Confirmed Results for: {election.title}')
    
    # 6. Add the vote count on the bars
    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.1, bar.get_y() + bar.get_height()/2,
                f'{int(width)}',
                va='center')

    # 7. Convert plot to base64 image
    buf = io.BytesIO()
    plt.tight_layout()
    plt.savefig(buf, format='png')
    plt.close(fig)
    
    image_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    return f"data:image/png;base64,{image_base64}"

def get_voting_statistics(election, confirmed_votes):
    """
    Calculates key statistics for the election.
    """
    total_confirmed_votes = len(confirmed_votes)
    total_registered_voters = election.voters.count() # Assuming we add a voters field to Election model later, for now we will use a placeholder
    
    # Placeholder for total registered voters until we implement the voter list in Election model
    # For now, let's just count all users with role='VOTER'
    from users.models import CustomUser
    total_registered_voters = CustomUser.objects.filter(role='VOTER').count()
    
    turnout_percentage = (total_confirmed_votes / total_registered_voters * 100) if total_registered_voters > 0 else 0
    
    # Determine the winner
    candidate_counts = Counter(v.candidate.name for v in confirmed_votes)
    if candidate_counts:
        winner_name = max(candidate_counts, key=candidate_counts.get)
        winner_votes = candidate_counts[winner_name]
        winner_percentage = (winner_votes / total_confirmed_votes * 100) if total_confirmed_votes > 0 else 0
    else:
        winner_name = "N/A"
        winner_votes = 0
        winner_percentage = 0
        
    return {
        'total_confirmed_votes': total_confirmed_votes,
        'total_registered_voters': total_registered_voters,
        'turnout_percentage': f"{turnout_percentage:.2f}%",
        'winner_name': winner_name,
        'winner_votes': winner_votes,
        'winner_percentage': f"{winner_percentage:.2f}%",
    }
