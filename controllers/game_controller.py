from flask import Blueprint, render_template, request, redirect, url_for
from models.repository import Repository
from services.game_services import GameService

game_bp = Blueprint("game", __name__)

repo = Repository()
service = GameService(repo)

# -----------------------------
# HOME PAGE
# -----------------------------
@game_bp.route("/", methods=["GET"])
def home():
    games = repo.list_games()
    return render_template("index.html", games=games)

# -----------------------------
# START NEW GAME
# -----------------------------
@game_bp.route("/start", methods=["POST"])
def start_game():
    round_limit = int(request.form["round_limit"])
    game = service.start_new_game(round_limit)
    return redirect(url_for("game.play_game", game_id=game.id))

# -----------------------------
# PLAY / RESUME GAME
# -----------------------------
@game_bp.route("/game/<int:game_id>", methods=["GET"])
def play_game(game_id):
    game = repo.get_by_id(game_id)
    if not game:
        return "Game not found", 404

    game.rounds = repo.list_rounds_for_game(game_id)
    rounds_left = game.round_limit - len(game.rounds)

    if game.status == "won":
        return render_template("win.html", game=game)

    if game.status == "lost":
        return render_template("lost.html", game=game)

    return render_template("game.html", game=game, rounds_left=rounds_left)

# -----------------------------
# VIEW COMPLETED GAME DETAILS
# -----------------------------
@game_bp.route("/game/<int:game_id>/view", methods=["GET"])
def view_game_details(game_id):
    game = repo.get_by_id(game_id)
    game.rounds = repo.list_rounds_for_game(game_id)
    return render_template("view_game_result.html", game=game)

# -----------------------------
# PROCESS GUESS
# -----------------------------
@game_bp.route("/game/<int:game_id>/guess", methods=["POST"])
def make_guess(game_id):
    guess = request.form.get("guess")
    from flask import flash

    if not guess:
        flash("Please enter a guess.")
        return redirect(url_for("game.play_game", game_id=game_id))

    if len(guess) < 4:
        flash("Your guess must be 4 digits long.")
        return redirect(url_for("game.play_game", game_id=game_id))

    if not guess.isdigit():
        flash("Your guess must contain only numbers.")
        return redirect(url_for("game.play_game", game_id=game_id))

    game = service.process_guess(game_id, guess)

    if game.status == "won":
        return render_template("win.html", game=game)

    if game.status == "lost":
        return render_template("lost.html", game=game)

    return redirect(url_for("game.play_game", game_id=game_id))