# =============================================================================
# constants.py — Fixed symbolic constants (never change at runtime)
# =============================================================================

# Application modes
MODE_IDLE       = "IDLE"
MODE_ACTIVE     = "ACTIVE"
MODE_MENU       = "MENU"
MODE_AD         = "ADVERTISEMENT"

# Gesture names
GESTURE_LEFT    = "LEFT"
GESTURE_RIGHT   = "RIGHT"
GESTURE_UP      = "UP"
GESTURE_DOWN    = "DOWN"
GESTURE_HOLD    = "HOLD"
GESTURE_NONE    = "NONE"

# Context / gender labels (DeepFace returns these)
GENDER_MALE     = "Man"
GENDER_FEMALE   = "Woman"
GENDER_UNKNOWN  = "Unknown"

# Emotion labels
EMOTION_HAPPY   = "happy"
EMOTION_SAD     = "sad"
EMOTION_ANGRY   = "angry"
EMOTION_NEUTRAL = "neutral"
EMOTION_UNKNOWN = "unknown"

# Car view names (legacy Cars.py views)
VIEW_FRONT      = "front"
VIEW_BACK       = "back"
VIEW_LEFT       = "left"
VIEW_RIGHT      = "right"
VIEW_INTERIOR   = "interior"

# Socket message keys
KEY_GESTURE     = "gesture"
KEY_CONTEXT     = "context"
KEY_MENU_STATE  = "menu_state"
KEY_TIMESTAMP   = "timestamp"
KEY_EMOTION     = "emotion"
KEY_MODE        = "mode"

# Log file names
LOG_ERRORS      = "errors.log"
LOG_PERFORMANCE = "performance.log"
LOG_SOCKET      = "socket.log"
LOG_GESTURE     = "gesture.log"
