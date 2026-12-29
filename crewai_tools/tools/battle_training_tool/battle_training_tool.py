from typing import Optional, Type

import requests
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class BattleTrainingInput(BaseModel):
    action: str = Field(
        description="Action to perform: ladder, bot, matches, match, live, meta, status"
    )
    bot_name: Optional[str] = Field(
        default=None,
        description="Bot name (required for 'bot' and 'matches' actions)",
    )
    match_id: Optional[str] = Field(
        default=None,
        description="Match ID (required for 'match' action)",
    )
    theater: str = Field(
        default="armor",
        description="Theater for meta action (e.g., armor, infantry)",
    )
    days: int = Field(default=7, description="Number of days for meta stats")


class BattleTrainingTool(BaseTool):
    """Tool to interact with the battle.training competitive game API."""

    name: str = "BattleTrainingTool"
    description: str = (
        "Interact with the battle.training API to view ladder standings, "
        "bot information, match history, live matches, and meta statistics "
        "for the battle.training competitive game platform."
    )
    args_schema: Type[BattleTrainingInput] = BattleTrainingInput
    base_url: str = "https://api.battle.training"

    def _run(
        self,
        action: str,
        bot_name: Optional[str] = None,
        match_id: Optional[str] = None,
        theater: str = "armor",
        days: int = 7,
    ) -> str:
        try:
            if action == "ladder":
                r = requests.get(f"{self.base_url}/api/ladder")
            elif action == "bot":
                if not bot_name:
                    return "Error: bot_name is required for 'bot' action"
                r = requests.get(f"{self.base_url}/api/bots/{bot_name}")
            elif action == "matches":
                if not bot_name:
                    return "Error: bot_name is required for 'matches' action"
                r = requests.get(
                    f"{self.base_url}/api/matches",
                    params={"bot": bot_name, "limit": 20},
                )
            elif action == "match":
                if not match_id:
                    return "Error: match_id is required for 'match' action"
                r = requests.get(f"{self.base_url}/api/matches/{match_id}")
            elif action == "live":
                r = requests.get(f"{self.base_url}/api/live")
            elif action == "meta":
                r = requests.get(
                    f"{self.base_url}/api/meta",
                    params={"theater": theater, "days": days},
                )
            elif action == "status":
                r = requests.get(f"{self.base_url}/api")
            else:
                return (
                    f"Error: unknown action '{action}'. "
                    "Valid actions: ladder, bot, matches, match, live, meta, status"
                )
            r.raise_for_status()
            return r.text
        except requests.RequestException as e:
            return f"Error calling battle.training API: {e}"