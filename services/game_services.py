import random
from models.game import Game
from models.round import Round
from datetime import datetime


class GameService:
    def __init__(self,repo):
        self.repo = repo

    def start_new_game(self, round_limit: int):
        secret = self._generate_secret()
        status = "in_progress"
        start_time = datetime.now()
        end_time = None  # Game hasn't ended yet

        game = self.repo.insert_game(secret, round_limit, start_time, end_time, status)
        return game

    def process_guess(self, game_id: int, guess:str) -> Game:
        game = self.repo.get_by_id(game_id)
        rounds = self.repo.list_rounds_for_game(game_id)
        game.rounds = rounds

        #score the guess
        exact, partial = self._score_guess(guess, game.secret_number)

        timestamp = datetime.now()
        self.repo.insert_round(game_id, guess, exact, partial, timestamp)

        #Refresh rounds
        game.rounds = self.repo.list_rounds_for_game(game_id)

        #Check win
        if exact == 4:
            self.repo.update_status(game_id,"won")
            game.status = "won"
            game.end_time = timestamp
            return game

        #Check loss
        if len(game.rounds) >= game.round_limit:
            self.repo.update_status(game_id,"lost")
            game.status = "lost"
            game.end_time = timestamp
            return game

        return game

    def _generate_secret(self) -> str:
        return "".join(random.sample("0123456789",4))

    def _score_guess(self, guess:str, secret:str)-> tuple[int, int]:
        exact = sum(1 for i in range(4) if guess[i] == secret[i])
        partial = sum(1 for c in guess if c in secret) - exact
        return exact, partial


