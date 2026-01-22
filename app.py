from flask import Flask
from controllers.game_controller import game_bp
import os

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
# Register your blueprint
app.register_blueprint(game_bp)

if __name__ == "__main__":
    app.run(debug=True)