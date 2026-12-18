"""Unit and endpoint tests for the Tic-Tac-Toe game and Flask app."""

import pytest

import app as flask_app
from game import (
    check_draw,
    check_winner,
    create_board,
    is_valid_move,
    switch_player,
)


@pytest.fixture(autouse=True)
def reset_app_state():
    """Reset shared server game state before every test for isolation."""
    flask_app.game_state = flask_app.create_initial_state()


@pytest.fixture
def client():
    """Provide a Flask test client."""
    flask_app.app.config["TESTING"] = True
    with flask_app.app.test_client() as test_client:
        yield test_client


def test_create_board_is_empty():
    board = create_board()
    assert len(board) == 9
    assert all(cell == "" for cell in board)


def test_row_win():
    board = ["X", "X", "X", "O", "O", "", "", "", ""]
    assert check_winner(board) == "X"


def test_column_win():
    board = ["O", "X", "", "O", "X", "", "O", "", "X"]
    assert check_winner(board) == "O"


def test_diagonal_wins():
    main_diag = ["X", "O", "", "", "X", "O", "", "", "X"]
    anti_diag = ["", "X", "O", "X", "O", "", "O", "", "X"]
    assert check_winner(main_diag) == "X"
    assert check_winner(anti_diag) == "O"


def test_draw_detection():
    board = ["X", "O", "X", "X", "O", "O", "O", "X", "X"]
    assert check_winner(board) is None
    assert check_draw(board) is True


def test_not_draw_when_board_full_with_winner():
    board = ["X", "X", "X", "O", "O", "X", "O", "X", "O"]
    assert check_winner(board) == "X"
    assert check_draw(board) is False


def test_valid_move_and_invalid_move_on_filled_cell():
    board = create_board()
    board[4] = "X"
    assert is_valid_move(board, 0) is True
    assert is_valid_move(board, 4) is False
    assert is_valid_move(board, -1) is False
    assert is_valid_move(board, 9) is False


def test_switch_player():
    assert switch_player("X") == "O"
    assert switch_player("O") == "X"


def test_home_page_loads(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Tic-Tac-Toe" in res.data
    assert b"Restart" in res.data


def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_api_turn_switching_and_win_updates_score(client):
    # X plays 0, O plays 3, X plays 1, O plays 4, X plays 2 -> X wins top row
    moves = [(0, "O"), (3, "X"), (1, "O"), (4, "X")]
    for idx, expected_next in moves:
        res = client.post("/api/move", json={"index": idx})
        assert res.status_code == 200
        assert res.get_json()["current_player"] == expected_next

    win_res = client.post("/api/move", json={"index": 2})
    data = win_res.get_json()
    assert win_res.status_code == 200
    assert data["winner"] == "X"
    assert data["status_message"] == "X wins"
    assert data["scores"]["X"] == 1


def test_api_invalid_move_on_filled_cell(client):
    first = client.post("/api/move", json={"index": 0})
    assert first.status_code == 200

    duplicate = client.post("/api/move", json={"index": 0})
    assert duplicate.status_code == 400
    assert "error" in duplicate.get_json()


def test_restart_clears_board_and_preserves_scores(client):
    for idx in [0, 3, 1, 4, 2]:
        client.post("/api/move", json={"index": idx})

    restart_res = client.post("/api/restart")
    data = restart_res.get_json()
    assert restart_res.status_code == 200
    assert data["board"] == [""] * 9
    assert data["current_player"] == "X"
    assert data["winner"] is None
    assert data["scores"]["X"] == 1
