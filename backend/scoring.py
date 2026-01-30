"""
Scoring System for Waste Management Gamification
Assigns reward points based on sustainable waste management actions
"""

from typing import Dict, List, Tuple
from enum import Enum


class ActionCategory(Enum):
    """Categories of waste management actions"""
    RECYCLING = "recycling"
    COMPOSTING = "composting" 
    HAZARDOUS_HANDLING = "hazardous_handling"
    EDUCATION = "education"
    PROPER_SORTING = "proper_sorting"


class ScoringSystem:
    def __init__(self):
        """Initialize scoring system with point values and multipliers"""
        # Base point values for different actions
        self.base_points = {
            ActionCategory.RECYCLING: 10,
            ActionCategory.COMPOSTING: 8,
            ActionCategory.HAZARDOUS_HANDLING: 15,
            ActionCategory.EDUCATION: 2,
            ActionCategory.PROPER_SORTING: 5
        }
        
        # Multipliers for special circumstances
        self.multipliers = {
            'correct_first_time': 1.2,
            'learning_from_mistake': 1.5,
            'difficult_item': 1.3,
            'community_impact': 1.1,
            'consistent_behavior': 1.2
        }
        
        # User progress tracking
        self.user_scores = {}
        self.user_streaks = {}
    
    def calculate_points(self, 
                        waste_item: str, 
                        category: str, 
                        is_recyclable: bool,
                        action_taken: str,
                        user_id: str = "default") -> Dict:
        """
        Calculate points for a waste management action
        
        Args:
            waste_item: Description of the waste item
            category: Waste category classification
            is_recyclable: Whether item is recyclable
            action_taken: What action user took
            user_id: Identifier for user tracking
            
        Returns:
            Dictionary containing points breakdown and metadata
        """
        # Initialize user if not exists
        if user_id not in self.user_scores:
            self.user_scores[user_id] = 0
            self.user_streaks[user_id] = 0
        
        # Determine action category
        action_category = self._classify_action(waste_item, category, is_recyclable, action_taken)
        
        # Calculate base points
        base_points = self.base_points[action_category]
        
        # Apply multipliers based on circumstances
        multiplier = self._calculate_multiplier(waste_item, category, action_taken)
        final_points = int(base_points * multiplier)
        
        # Update user score and streak
        self.user_scores[user_id] += final_points
        self._update_streak(user_id, action_category)
        
        # Generate feedback message
        feedback = self._generate_feedback(action_category, final_points, multiplier)
        
        return {
            'points_earned': final_points,
            'base_points': base_points,
            'multiplier': multiplier,
            'action_category': action_category.value,
            'total_score': self.user_scores[user_id],
            'current_streak': self.user_streaks[user_id],
            'feedback': feedback,
            'breakdown': {
                'base_points': base_points,
                'multiplier_applied': multiplier,
                'calculation': f"{base_points} × {multiplier} = {final_points}"
            }
        }
    
    def _classify_action(self, 
                        waste_item: str, 
                        category: str, 
                        is_recyclable: bool,
                        action_taken: str) -> ActionCategory:
        """Classify the type of action taken"""
        item_lower = waste_item.lower()
        category_lower = category.lower()
        action_lower = action_taken.lower()
        
        # Hazardous waste handling
        if category_lower in ['hazardous', 'electronic'] or \
           any(hazard in item_lower for hazard in ['battery', 'chemical', 'paint', 'pesticide']):
            return ActionCategory.HAZARDOUS_HANDLING
        
        # Composting organic waste
        elif category_lower in ['organic', 'biodegradable'] or \
             any(organic in item_lower for organic in ['food', 'peel', 'compost', 'organic']):
            return ActionCategory.COMPOSTING
        
        # Proper recycling
        elif is_recyclable and category_lower in ['recyclable', 'paper', 'plastic', 'metal', 'glass']:
            return ActionCategory.RECYCLING
        
        # Education/improvement actions
        elif 'learn' in action_lower or 'research' in action_lower or 'ask' in action_lower:
            return ActionCategory.EDUCATION
            
        # Proper sorting (catch-all for correct disposal)
        else:
            return ActionCategory.PROPER_SORTING
    
    def _calculate_multiplier(self, 
                             waste_item: str, 
                             category: str, 
                             action_taken: str) -> float:
        """Calculate applicable multipliers"""
        multiplier = 1.0
        item_lower = waste_item.lower()
        
        # Difficult item recognition bonus
        difficult_items = ['electronics', 'battery', 'chemical', 'paint', 'motor oil', 'fluorescent']
        if any(difficult in item_lower for difficult in difficult_items):
            multiplier *= self.multipliers['difficult_item']
        
        # Learning from mistakes bonus
        if 'incorrect' in action_taken.lower() or 'mistake' in action_taken.lower():
            multiplier *= self.multipliers['learning_from_mistake']
        
        # Consistent behavior bonus (tracked via streaks)
        # This would be applied in the update_streak method
        
        return round(multiplier, 2)
    
    def _update_streak(self, user_id: str, action_category: ActionCategory):
        """Update user streak for consistent good behavior"""
        positive_actions = [ActionCategory.RECYCLING, ActionCategory.COMPOSTING, 
                           ActionCategory.HAZARDOUS_HANDLING, ActionCategory.PROPER_SORTING]
        
        if action_category in positive_actions:
            self.user_streaks[user_id] = min(self.user_streaks[user_id] + 1, 30)  # Cap at 30 days
        else:
            self.user_streaks[user_id] = 0  # Reset streak for negative actions
    
    def _generate_feedback(self, 
                          action_category: ActionCategory, 
                          points: int, 
                          multiplier: float) -> str:
        """Generate motivational feedback message"""
        feedback_templates = {
            ActionCategory.RECYCLING: [
                f"Great recycling choice! You earned {points} points for helping conserve resources.",
                f"Excellent! {points} points for your recycling effort - you're making a real environmental impact!",
                f"Well done! {points} points for proper recycling. Every item counts toward a cleaner planet."
            ],
            ActionCategory.COMPOSTING: [
                f"Wonderful composting! {points} points for turning waste into garden gold.",
                f"Fantastic! {points} points for composting - you're creating nutrient-rich soil naturally.",
                f"Excellent choice! {points} points for diverting organic waste from landfills."
            ],
            ActionCategory.HAZARDOUS_HANDLING: [
                f"Safety first! {points} points for properly handling hazardous materials.",
                f"Responsible disposal! {points} points for protecting our environment from toxic substances.",
                f"Well done! {points} points for safe hazardous waste management."
            ],
            ActionCategory.EDUCATION: [
                f"Learning is earning! {points} points for taking the time to understand proper waste management.",
                f"Knowledge is power! {points} points for your educational effort.",
                f"Great research! {points} points for learning about sustainable practices."
            ],
            ActionCategory.PROPER_SORTING: [
                f"Perfect sorting! {points} points for correct waste classification.",
                f"Excellent categorization! {points} points for proper waste management.",
                f"Well organized! {points} points for accurate waste sorting."
            ]
        }
        
        import random
        templates = feedback_templates.get(action_category, [f"Good job! You earned {points} points."])
        return random.choice(templates)
    
    def get_leaderboard(self, top_n: int = 10) -> List[Tuple[str, int]]:
        """Get leaderboard of top users"""
        sorted_users = sorted(self.user_scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_users[:top_n]
    
    def get_user_stats(self, user_id: str) -> Dict:
        """Get comprehensive stats for a user"""
        if user_id not in self.user_scores:
            return {
                'total_points': 0,
                'current_streak': 0,
                'rank': None,
                'achievements': []
            }
        
        # Calculate rank
        sorted_scores = sorted(self.user_scores.values(), reverse=True)
        rank = sorted_scores.index(self.user_scores[user_id]) + 1
        
        # Generate achievements based on milestones
        achievements = self._generate_achievements(user_id)
        
        return {
            'total_points': self.user_scores[user_id],
            'current_streak': self.user_streaks[user_id],
            'rank': rank,
            'achievements': achievements
        }
    
    def _generate_achievements(self, user_id: str) -> List[str]:
        """Generate achievements based on user activity"""
        points = self.user_scores.get(user_id, 0)
        streak = self.user_streaks.get(user_id, 0)
        
        achievements = []
        
        # Point-based achievements
        if points >= 1000:
            achievements.append("Eco Champion - 1000+ points!")
        elif points >= 500:
            achievements.append("Green Warrior - 500+ points")
        elif points >= 100:
            achievements.append("Recycling Rookie - 100+ points")
        
        # Streak-based achievements
        if streak >= 30:
            achievements.append("Perfect Month - 30 day streak!")
        elif streak >= 7:
            achievements.append("Weekly Winner - 7 day streak")
        elif streak >= 3:
            achievements.append("Three Day Champion")
        
        # Action-based achievements (would require tracking specific actions)
        # This is a simplified version
        
        return achievements if achievements else ["Getting Started - First points earned!"]


# Example usage
if __name__ == "__main__":
    scorer = ScoringSystem()
    
    # Test various scenarios
    test_cases = [
        ("plastic bottle", "plastic", True, "placed in recycling bin"),
        ("banana peel", "organic", False, "put in compost bin"),
        ("lithium battery", "hazardous", False, "took to battery recycling center"),
        ("pizza box", "paper", True, "learned it was contaminated and put in trash"),
        ("newspaper", "paper", True, "placed in recycling bin")
    ]
    
    for i, (item, category, recyclable, action) in enumerate(test_cases):
        print(f"\nTest Case {i+1}: {item}")
        result = scorer.calculate_points(item, category, recyclable, action, "test_user")
        print(f"Points: {result['points_earned']}")
        print(f"Feedback: {result['feedback']}")
        print(f"Total Score: {result['total_score']}")
        print(f"Streak: {result['current_streak']}")
    
    # Show final stats
    print(f"\nFinal User Stats:")
    stats = scorer.get_user_stats("test_user")
    print(f"Total Points: {stats['total_points']}")
    print(f"Current Streak: {stats['current_streak']}")
    print(f"Rank: {stats['rank']}")
    print(f"Achievements: {stats['achievements']}")