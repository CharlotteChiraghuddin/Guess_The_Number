class Game:
    def __init__(self, id, secret_number, round_limit, start_time, end_time, status):
        self.id = id
        self.secret_number = secret_number
        self.round_limit = round_limit
        self.start_time = start_time
        self.end_time = end_time
        self.status = status
        self.rounds = []

    def __str__(self) -> str:
        icon = {
            "in_progress": "⏳",
            "won": "🏆",
            "lost": "❌"
        }

        header = f"[{icon[self.status]}] Game {self.id}"

        parts = [
            header,
            f"Secret: {self.secret_number}" if self.status != "won" else "",
            f"Rounds: {len(self.rounds)}" if self.rounds else "",
            f"Round Limit: {self.round_limit}",
            f"Status: {self.status}",
        ]

        return " | ".join(p for p in parts if p)

    def to_dict(self):
        return {
            "id": self.id,
            "secret_number": self.secret_number,
            "status": self.status,
            "rounds": [r.to_dict() for r in self.rounds],
            "round_limit": self.round_limit,
        }