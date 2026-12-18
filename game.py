"""Pure Tic-Tac-Toe game logic functions for easy unit testing."""

from typing import List, Optional

WINNING_COMBINATIONS = (
    (0, 1, 2),  # Top row
    (3, 4, 5),  # Middle row
    (6, 7, 8),  # Bottom row
    (0, 3, 6),  # Left column
    (1, 4, 7),  # Middle column
    (2, 5, 8),  # Right column
    (0, 4, 8),  # Main diagonal
    (2, 4, 6),  # Anti-diagonal
)


def create_board() -> List[str]:
    """Return a fresh empty 3x3 Tic-Tac-Toe board represented as 9 cells."""
    return [""] * 9


def check_winner(board: List[str]) -> Optional[str]:
    """Return 'X' or 'O' if a player has won, or None otherwise."""
    for a, b, c in WINNING_COMBINATIONS:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None


def check_draw(board: List[str]) -> bool:
    """Return True if all cells are filled and there is no winner."""
    return all(cell != "" for cell in board) and check_winner(board) is None


def is_valid_move(board: List[str], index: int) -> bool:
    """Return True if index is within 0..8 and the target cell is empty."""
    return isinstance(index, int) and 0 <= index < len(board) and board[index] == ""


def switch_player(current_player: str) -> str:
    """Switch turns between 'X' and 'O'."""
    return "O" if current_player == "X" else "X"
