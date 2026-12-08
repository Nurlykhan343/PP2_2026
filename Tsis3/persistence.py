
import json
import os

# Get the folder where this file is located
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
LEADERBOARD_FILE = os.path.join(BASE_DIR, "leaderboard.json")


# Default game settings
DEFAULT_SETTINGS = {
    "sound": True,
    "car_color": "red",
    "difficulty": "medium"
}


# Load settings from JSON file
def load_settings():
    if not os.path.exists(SETTINGS_FILE):
        save_settings(DEFAULT_SETTINGS)
        return DEFAULT_SETTINGS.copy()

    try:
        with open(SETTINGS_FILE, "r") as file:
            settings = json.load(file)

        # Add missing settings if necessary
        for key, value in DEFAULT_SETTINGS.items():
            settings.setdefault(key, value)

        return settings

    except (json.JSONDecodeError, OSError):
        return DEFAULT_SETTINGS.copy()


# Save settings to JSON file
def save_settings(settings):
    with open(SETTINGS_FILE, "w") as file:
        json.dump(settings, file, indent=4)


# Load leaderboard
def load_leaderboard():
    if not os.path.exists(LEADERBOARD_FILE):
        save_leaderboard([])
        return []

    try:
        with open(LEADERBOARD_FILE, "r") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return []


# Save leaderboard
def save_leaderboard(scores):
    with open(LEADERBOARD_FILE, "w") as file:
        json.dump(scores, file, indent=4)


# Add a new score and keep only top 10
def save_score(name, score, distance):
    leaderboard = load_leaderboard()

    new_result = {
        "name": name,
        "score": score,
        "distance": distance
    }

    leaderboard.append(new_result)

    # Sort scores from highest to lowest
    leaderboard.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    # Keep only top 10 results
    leaderboard = leaderboard[:10]

    save_leaderboard(leaderboard)

    return leaderboard