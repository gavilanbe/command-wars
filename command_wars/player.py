"""Player class."""

from .constants import STARTING_FUNDS


class Player:
    def __init__(self, idx, name, is_human=True):
        self.idx = idx
        self.name = name
        self.is_human = is_human
        self.funds = STARTING_FUNDS

    def __repr__(self):
        return f"Player({self.idx}, {self.name!r}, funds={self.funds})"
