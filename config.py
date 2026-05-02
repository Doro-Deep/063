import pygame

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 700
FPS = 60
TITLE = "圆滚滚水果大乱斗"

ARENA_MIN_RADIUS = 100
ARENA_START_RADIUS = 320
ARENA_SHRINK_RATE = 0.15
ARENA_CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

PLAYER_RADIUS = 28
PLAYER_SPEED = 5
PLAYER_MAX_SPEED = 10
PLAYER_ACCELERATION = 0.6
PLAYER_FRICTION = 0.92
PLAYER_KNOCKBACK = 12
PLAYER_KNOCKBACK_FRICTION = 0.95

PLAYER1_COLOR = (255, 100, 100)
PLAYER2_COLOR = (100, 150, 255)

PLAYER1_START = (ARENA_CENTER[0] - 150, ARENA_CENTER[1])
PLAYER2_START = (ARENA_CENTER[0] + 150, ARENA_CENTER[1])

KEYS_PLAYER1 = {
    'up': pygame.K_w,
    'down': pygame.K_s,
    'left': pygame.K_a,
    'right': pygame.K_d,
    'dash': pygame.K_LSHIFT
}

KEYS_PLAYER2 = {
    'up': pygame.K_UP,
    'down': pygame.K_DOWN,
    'left': pygame.K_LEFT,
    'right': pygame.K_RIGHT,
    'dash': pygame.K_RSHIFT
}

FRUIT_RADIUS = 16
FRUIT_SPAWN_INTERVAL = 120
FRUIT_MAX_COUNT = 8
FRUIT_SCORE = 10
FRUIT_KNOCKBACK_BONUS = 2

DASH_COOLDOWN = 90
DASH_POWER = 20
DASH_DURATION = 15

ROUNDS_TO_WIN = 3
ROUND_TIME_LIMIT = 60
ROUND_START_DELAY = 180
ROUND_END_DELAY = 180

BG_COLOR = (30, 40, 50)
ARENA_COLOR = (50, 70, 90)
ARENA_BORDER_COLOR = (100, 150, 200)
UI_COLOR = (255, 255, 255)
DANGER_COLOR = (255, 50, 50)

FRUIT_TYPES = [
    {'name': 'apple', 'color': (255, 80, 80), 'score': 10},
    {'name': 'orange', 'color': (255, 180, 50), 'score': 10},
    {'name': 'grape', 'color': (150, 80, 200), 'score': 15},
    {'name': 'melon', 'color': (80, 200, 120), 'score': 20},
    {'name': 'star', 'color': (255, 220, 50), 'score': 30},
]