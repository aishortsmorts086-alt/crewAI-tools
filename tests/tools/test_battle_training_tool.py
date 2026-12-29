from unittest.mock import MagicMock, patch

import pytest

from crewai_tools.tools.battle_training_tool.battle_training_tool import (
    BattleTrainingTool,
)


@pytest.fixture
def tool():
    return BattleTrainingTool()


def _mock_response(text: str, status: int = 200) -> MagicMock:
    r = MagicMock()
    r.text = text
    r.raise_for_status = MagicMock() if status == 200 else MagicMock(side_effect=Exception("HTTP error"))
    return r


@patch("crewai_tools.tools.battle_training_tool.battle_training_tool.requests.get")
def test_ladder(mock_get, tool):
    mock_get.return_value = _mock_response('[{"rank":1,"bot":"TestBot"}]')
    result = tool._run(action="ladder")
    mock_get.assert_called_once_with("https://api.battle.training/api/ladder")
    assert "TestBot" in result


@patch("crewai_tools.tools.battle_training_tool.battle_training_tool.requests.get")
def test_bot(mock_get, tool):
    mock_get.return_value = _mock_response('{"name":"TestBot","rating":1500}')
    result = tool._run(action="bot", bot_name="TestBot")
    mock_get.assert_called_once_with("https://api.battle.training/api/bots/TestBot")
    assert "TestBot" in result


def test_bot_missing_name(tool):
    result = tool._run(action="bot")
    assert "Error" in result and "bot_name" in result


@patch("crewai_tools.tools.battle_training_tool.battle_training_tool.requests.get")
def test_matches(mock_get, tool):
    mock_get.return_value = _mock_response('[{"id":"m1"}]')
    result = tool._run(action="matches", bot_name="TestBot")
    mock_get.assert_called_once_with(
        "https://api.battle.training/api/matches",
        params={"bot": "TestBot", "limit": 20},
    )
    assert "m1" in result


def test_matches_missing_name(tool):
    result = tool._run(action="matches")
    assert "Error" in result and "bot_name" in result


@patch("crewai_tools.tools.battle_training_tool.battle_training_tool.requests.get")
def test_match(mock_get, tool):
    mock_get.return_value = _mock_response('{"id":"m1","winner":"TestBot"}')
    result = tool._run(action="match", match_id="m1")
    mock_get.assert_called_once_with("https://api.battle.training/api/matches/m1")
    assert "m1" in result


def test_match_missing_id(tool):
    result = tool._run(action="match")
    assert "Error" in result and "match_id" in result


@patch("crewai_tools.tools.battle_training_tool.battle_training_tool.requests.get")
def test_live(mock_get, tool):
    mock_get.return_value = _mock_response('[]')
    result = tool._run(action="live")
    mock_get.assert_called_once_with("https://api.battle.training/api/live")


@patch("crewai_tools.tools.battle_training_tool.battle_training_tool.requests.get")
def test_meta(mock_get, tool):
    mock_get.return_value = _mock_response('{"theater":"armor"}')
    result = tool._run(action="meta", theater="armor", days=14)
    mock_get.assert_called_once_with(
        "https://api.battle.training/api/meta",
        params={"theater": "armor", "days": 14},
    )


@patch("crewai_tools.tools.battle_training_tool.battle_training_tool.requests.get")
def test_status(mock_get, tool):
    mock_get.return_value = _mock_response('{"status":"ok"}')
    result = tool._run(action="status")
    mock_get.assert_called_once_with("https://api.battle.training/api")


def test_unknown_action(tool):
    result = tool._run(action="invalid")
    assert "Error" in result and "unknown action" in result