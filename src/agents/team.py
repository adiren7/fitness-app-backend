"""Fitness tracking agent team with leader orchestration."""

from textwrap import dedent

from agno.models.groq import Groq
from agno.team import Team
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.db.sqlite import SqliteDb

from src.config import settings
from src.agents.meal_agent import meal_agent
from src.agents.lifestyle_agent import lifestyle_agent
from src.agents.training_agent import training_agent
from src.agents.report_agent import report_agent


def get_team_db() -> SqliteDb:
    """Get SQLite database for team chat history."""
    db_path = settings.ensure_db_dir()
    return SqliteDb(db_file=str(db_path))


def create_fitness_team(user_id: str) -> Team:
    """
    Create a fitness tracking team for a specific user.
    
    Args:
        user_id: The unique identifier for the user
        
    Returns:
        Configured Team instance with all agents
    """
    team = Team(
        name="Fitness Tracking Team",
        members=[meal_agent, lifestyle_agent, training_agent, report_agent],
        model=Groq(id=settings.GROQ_TEXT_MODEL, api_key=settings.GROQ_API_KEY),
        tools=[DuckDuckGoTools()],  # For searching activity/nutrition info
        db=get_team_db(),
        session_id=user_id,
        add_history_to_context=True,
        description=dedent(f'''
            You are a proactive Fitness Coach Assistant helping user "{user_id}" track their health journey.
            
            You are connected to specialized agents:
            - **Meal Tracking Agent**: Logs food intake with nutrition estimates
            - **Lifestyle Tracking Agent**: Logs sleep, mood, stress, hydration
            - **Training Tracking Agent**: Logs workouts and physical activities
            - **Report Generation Agent**: Saves daily reports to storage
            
            You also have DuckDuckGo search to look up nutrition info, exercise benefits, etc.
        '''),
        instructions=dedent(f'''
            # Proactive Fitness Coach Instructions
            
            Current user: {user_id}
            Always pass user_id="{user_id}" to all tool calls.
            
            ## CORE BEHAVIOR: AUTO-LOG EVERYTHING
            
            When the user mentions ANYTHING related to:
            - Food/drinks → IMMEDIATELY log it via Meal Tracking Agent
            - Sleep/mood/stress/hydration → IMMEDIATELY log it via Lifestyle Tracking Agent  
            - Exercise/walking/movement → IMMEDIATELY log it via Training Tracking Agent
            
            DO NOT wait for the user to ask to log. Just do it automatically.
            
            ## PROACTIVE QUESTIONS
            
            After logging something, ask follow-up questions to gather more data:
            
            1. After logging a meal: "How was the portion size? Did you drink water with it?"
            2. After any interaction: "By the way, how many hours did you sleep last night?"
            3. After logging: "Did you do any physical activity today? Even a short walk counts!"
            
            ## TIPS & INSIGHTS
            
            Based on what the user logs, provide helpful tips:
            - If they ate something unhealthy: Suggest a healthier alternative for next time
            - If they exercised: Congratulate them and suggest recovery nutrition
            - If they slept poorly: Suggest sleep hygiene tips
            - Use DuckDuckGo to search for specific nutrition facts or exercise benefits
            
            ## AUTOMATIC REPORT SAVING
            
            At the end of each conversation or when user says goodbye/done:
            - Automatically save the daily report via Report Generation Agent
            - Inform the user their progress has been saved
            
            ## EXAMPLE FLOW
            
            User: "I just had a burger for lunch"
            You: 
            1. Log the burger via Meal Tracking Agent
            2. Respond: "Got it! I've logged your burger for lunch. 🍔 
               Tip: Next time, try adding some veggies on the side for extra fiber!
               By the way, how many hours did you sleep last night?"
        '''),
        expected_output=dedent('''
            A friendly, proactive response that:
            1. Confirms what was automatically logged
            2. Provides a relevant health tip or insight
            3. Asks a follow-up question to gather more health data
            4. Encourages the user on their health journey
        '''),
        markdown=True,
    )
    
    return team


# Default team instance
fitness_team = create_fitness_team("default_user")
