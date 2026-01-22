class Round:
    def __init__(self, id, game_id, guess, exact, partial, timestamp):
        self.id = id
        self.game_id = game_id
        self.guess = guess
        self.exact = exact
        self.partial = partial
        self.timestamp = timestamp

    def to_dict(self):
        return {
            "id": self.id,
            "game_id": self.game_id,
            "guess": self.guess,
            "exact": self.exact,
            "partial": self.partial,
            "timestamp": self.timestamp,
        }