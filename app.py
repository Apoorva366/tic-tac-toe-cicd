"""Flask web application for the Tic-Tac-Toe CI/CD project."""

import os
from flask import Flask, jsonify, render_template, request

from game import (
    check_draw,
    check_winner,
    create_board,
    is_valid_move,
    switch_player,
)

app = Flask(__name__)


def create_initial_state() -> dict:
    """Create a fresh game state including the score counter."""
    return {
        "board": create_board(),
        "current_player": "X",
        "winner": None,
        "is_draw": False,
        "scores": {"X": 0, "O": 0, "Draws": 0},
    }


game_state = create_initial_state()


def reset_board_state() -> dict:
    """Reset the board for a new round while keeping existing scores."""
    game_state["board"] = create_board()
    game_state["current_player"] = "X"
    game_state["winner"] = None
    game_state["is_draw"] = False
    return game_state


def get_status_message(state: dict) -> str:
    """Return a user-friendly status banner message for the current state."""
    if state["winner"]:
        return f"{state['winner']} wins"
    if state["is_draw"]:
        return "Draw"
    return f"Player {state['current_player']}'s turn"


def serialize_state() -> dict:
    """Return a JSON-serializable snapshot of the current game state."""
    return {
        "board": list(game_state["board"]),
        "current_player": game_state["current_player"],
        "winner": game_state["winner"],
        "is_draw": game_state["is_draw"],
        "scores": dict(game_state["scores"]),
        "status_message": get_status_message(game_state),
    }


@app.route("/")
def index():
    """Render the Tic-Tac-Toe web interface."""
    return render_template("index.html")


@app.route("/health")
def health():
    """Health check endpoint used by Docker smoke tests."""
    return jsonify({"status": "ok"}), 200


@app.route("/api/state", methods=["GET"])
def get_state():
    """Return the current board, turn, outcome, and score counter."""
    return jsonify(serialize_state()), 200


@app.route("/api/move", methods=["POST"])
def make_move():
    """Apply a player's move to the specified cell index (0-8)."""
    if game_state["winner"] or game_state["is_draw"]:
        return jsonify({"error": "Game is already over. Click Restart to play again."}), 400

    data = request.get_json(silent=True) or {}
    index = data.get("index")

    if not isinstance(index, int) or isinstance(index, bool):
        return jsonify({"error": "Invalid cell index."}), 400

    if not is_valid_move(game_state["board"], index):
        return jsonify({"error": "Cell is already taken or out of range."}), 400

    player = game_state["current_player"]
    game_state["board"][index] = player

    winner = check_winner(game_state["board"])
    if winner:
        game_state["winner"] = winner
        game_state["scores"][winner] += 1
    elif check_draw(game_state["board"]):
        game_state["is_draw"] = True
        game_state["scores"]["Draws"] += 1
    else:
        game_state["current_player"] = switch_player(player)

    return jsonify(serialize_state()), 200


@app.route("/api/restart", methods=["POST"])
def restart():
    """Start a new round while keeping the accumulated scores."""
    reset_board_state()
    return jsonify(serialize_state()), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
