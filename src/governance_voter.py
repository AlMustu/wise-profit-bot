"""
Governance Voting
Auto-vote for yield optimization.
"""
import requests
from datetime import datetime
from typing import List, Dict


class GovernanceVoter:
    """
    Automated DAO governance voting.
    Features:
    - Proposal monitoring
    - Auto-voting strategies
    - Delegation management
    """
    
    def __init__(self, wallet: str = None):
        self.wallet = wallet
        
        # Snapshot API
        self.snapshot_url = "https://hub.snapshot.org/graphql"
        
        # Tracked DAOs
        self.daos = [
            {'id': 'uniswap.eth', 'name': 'Uniswap'},
            {'id': 'aave.eth', 'name': 'Aave'},
            {'id': 'compound-governance.eth', 'name': 'Compound'},
            {'id': 'ens.eth', 'name': 'ENS'}
        ]
        
        # Voting history
        self.votes: List[dict] = []
        
        # Auto-vote settings
        self.auto_vote_enabled = False
        self.voting_strategy = 'follow_majority'  # or 'contrarian', 'abstain'
    
    def get_active_proposals(self, dao_id: str = None) -> List[dict]:
        """
        Get active governance proposals.
        """
        try:
            daos_to_check = [dao_id] if dao_id else [d['id'] for d in self.daos]
            
            all_proposals = []
            
            for dao in daos_to_check:
                query = '''
                query {
                    proposals(
                        first: 10,
                        where: {
                            space: "%s",
                            state: "active"
                        }
                    ) {
                        id
                        title
                        body
                        choices
                        start
                        end
                        state
                        scores
                        scores_total
                    }
                }
                ''' % dao
                
                response = requests.post(
                    self.snapshot_url,
                    json={'query': query},
                    timeout=10
                )
                
                data = response.json()
                
                for prop in data.get('data', {}).get('proposals', []):
                    all_proposals.append({
                        'id': prop['id'],
                        'dao': dao,
                        'title': prop['title'][:100],
                        'choices': prop['choices'],
                        'scores': prop['scores'],
                        'total_votes': prop['scores_total'],
                        'end_date': datetime.fromtimestamp(prop['end']).isoformat()
                    })
            
            return all_proposals
            
        except Exception as e:
            return [{'error': str(e)}]
    
    def get_proposal_details(self, proposal_id: str) -> dict:
        """
        Get detailed info about a proposal.
        """
        try:
            query = '''
            query {
                proposal(id: "%s") {
                    id
                    title
                    body
                    choices
                    start
                    end
                    state
                    scores
                    scores_total
                    author
                }
            }
            ''' % proposal_id
            
            response = requests.post(
                self.snapshot_url,
                json={'query': query},
                timeout=10
            )
            
            data = response.json()
            prop = data.get('data', {}).get('proposal', {})
            
            return {
                'id': prop.get('id'),
                'title': prop.get('title'),
                'body': prop.get('body', '')[:500],
                'choices': prop.get('choices'),
                'scores': prop.get('scores'),
                'leading_choice': self._get_leading(prop.get('choices', []), prop.get('scores', []))
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def _get_leading(self, choices: list, scores: list) -> str:
        """
        Get current leading choice.
        """
        if not choices or not scores:
            return 'Unknown'
        
        max_idx = scores.index(max(scores))
        return choices[max_idx]
    
    def vote(self, proposal_id: str, choice_idx: int) -> dict:
        """
        Cast a vote on a proposal.
        """
        if not self.wallet:
            return {'error': 'Wallet not configured'}
        
        vote = {
            'id': f"vote_{len(self.votes)}",
            'proposal_id': proposal_id,
            'choice': choice_idx,
            'timestamp': datetime.now().isoformat(),
            'status': 'PENDING'
        }
        
        self.votes.append(vote)
        
        return {
            'vote': vote,
            'note': 'Requires wallet signature for execution'
        }
    
    def auto_vote(self, proposal_id: str) -> dict:
        """
        Automatically vote based on strategy.
        """
        if not self.auto_vote_enabled:
            return {'error': 'Auto-voting disabled'}
        
        details = self.get_proposal_details(proposal_id)
        
        if 'error' in details:
            return details
        
        choices = details.get('choices', [])
        scores = details.get('scores', [])
        
        if not choices:
            return {'error': 'No choices available'}
        
        # Determine vote based on strategy
        if self.voting_strategy == 'follow_majority':
            choice_idx = scores.index(max(scores)) if scores else 0
        elif self.voting_strategy == 'contrarian':
            choice_idx = scores.index(min(scores)) if scores else 0
        else:  # abstain
            return {'action': 'ABSTAIN'}
        
        return self.vote(proposal_id, choice_idx)
    
    def delegate(self, dao_id: str, delegate_address: str) -> dict:
        """
        Delegate voting power.
        """
        return {
            'dao': dao_id,
            'delegate_to': delegate_address,
            'status': 'PENDING',
            'note': 'Requires on-chain transaction'
        }
    
    def get_voting_power(self, dao_id: str) -> dict:
        """
        Get voting power in a DAO.
        """
        if not self.wallet:
            return {'error': 'Wallet not configured'}
        
        # Would require on-chain query
        return {
            'dao': dao_id,
            'wallet': self.wallet[:10] + '...',
            'note': 'Requires token balance check'
        }
    
    def enable_auto_vote(self, strategy: str = 'follow_majority'):
        """
        Enable auto-voting.
        """
        self.auto_vote_enabled = True
        self.voting_strategy = strategy
    
    def get_vote_history(self) -> List[dict]:
        """
        Get voting history.
        """
        return self.votes[-50:]
