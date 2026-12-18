"""Mission brief generation logic.

This module has no web code in it, so it can be tested and reused on its own.
"""

import random
import uuid

# --- Data: what a brief can be made of -------------------------------------
# Keeping content in dictionaries (not buried inside the function) means a
# new theme can be added by editing data, without touching the logic below.

THEMES = {
    "exploration": {
        "objective": "chart the uncharted sector",
        "destinations": ["the Orion Veil", "the Kepler Drift", "the Argo Expanse", "the Lyra Gap"],
    },
    "rescue": {
        "objective": "locate and recover the stranded crew",
        "destinations": ["Relay Station Vega", "the Hadrian Belt", "Outpost Calypso", "the Tarsus Wreckfield"],
    },
    "research": {
        "objective": "collect and analyse scientific samples",
        "destinations": ["the Helix Nebula", "Titan Ridge", "the Pulsar Fields", "Europa Basin"],
    },
    "supply": {
        "objective": "deliver critical supplies to the remote outpost",
        "destinations": ["Mars Waypoint Nine", "the Ceres Depot", "Outpost Nova", "the Callisto Hub"],
    },
}

# The list of allowed themes is built from THEMES, so there is only one
# place to update when a theme is added.
VALID_THEMES = tuple(THEMES)

MIN_DIFFICULTY = 1
MAX_DIFFICULTY = 5

DIFFICULTY_PROFILES = {
    1: {"label": "routine", "crew_size": 4, "hazards": ["minor equipment faults", "light communication delays"]},
    2: {"label": "moderate", "crew_size": 5, "hazards": ["unstable fuel readings", "intermittent radar blackouts"]},
    3: {"label": "demanding", "crew_size": 6, "hazards": ["micrometeoroid showers", "life-support fluctuations"]},
    4: {"label": "hazardous", "crew_size": 8, "hazards": ["radiation storms", "hull breach risk"]},
    5: {"label": "critical", "crew_size": 10, "hazards": ["total navigation failure", "gravity well instability"]},
}

CODENAMES = ["Aurora", "Meridian", "Solstice", "Zenith", "Horizon", "Vanguard", "Eclipse", "Pathfinder"]


def generate_brief(theme: str, difficulty: int) -> str:
    """Return a mission brief for the given theme and difficulty (1-5).

    Raises ValueError if the inputs are not valid, so this function is safe
    to call from anywhere, not only from the API.
    """
    theme = str(theme).strip().lower()

    if theme not in THEMES:
        raise ValueError(f"Invalid theme '{theme}'. Choose one of: {', '.join(VALID_THEMES)}.")
    if not isinstance(difficulty, int) or isinstance(difficulty, bool):
        raise ValueError("Difficulty must be a whole number.")  # noqa: TRY004 - API handles one error type (ValueError)
    if not MIN_DIFFICULTY <= difficulty <= MAX_DIFFICULTY:
        raise ValueError(f"Difficulty must be between {MIN_DIFFICULTY} and {MAX_DIFFICULTY}.")

    theme_data = THEMES[theme]
    profile = DIFFICULTY_PROFILES[difficulty]

    # A short random code makes every brief unique, even for identical inputs.
    mission_code = uuid.uuid4().hex[:6].upper()

    return (
        f"Mission {mission_code} ({random.choice(CODENAMES)}): "
        f"Your crew of {profile['crew_size']} must {theme_data['objective']} "
        f"near {random.choice(theme_data['destinations'])}. "
        f"Expect level {difficulty} challenges ({profile['label']} risk), "
        f"including {random.choice(profile['hazards'])}."
    )