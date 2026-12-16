from app import config
from app.models import Setting


def get(db, key):
    default = config.SETTINGS[key][0]
    row = db.get(Setting, key)
    return type(default)(float(row.value)) if row else default


def put(db, key, value):
    """Validates the range and returns the stored value."""
    if key not in config.SETTINGS:
        raise ValueError(f"Unknown setting {key}")
    default, low, high = config.SETTINGS[key]
    number = float(value)
    if not low <= number <= high:
        raise ValueError(f"{key} must be between {low} and {high}")
    if isinstance(default, int) and number != int(number):
        raise ValueError(f"{key} must be a whole number")
    text = str(int(number) if isinstance(default, int) else number)
    row = db.get(Setting, key)
    if row:
        row.value = text
    else:
        db.add(Setting(key=key, value=text))
    db.flush()
    return type(default)(number)
