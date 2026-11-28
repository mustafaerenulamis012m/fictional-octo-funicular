
import pygame
import random
import json
import os
import math

pygame.init()

try:
    pygame.mixer.init()
except:
    pass

# DISPLAY
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
W, H = screen.get_size()
pygame.display.set_caption("COLOR BLOCK PRO ULTRA")
clock = pygame.time.Clock()

# COLORS
BG = (13, 17, 31)
WHITE = (245, 248, 255)
GRID_COLOR = (36, 44, 65)
COLORS = [
    (50, 170, 255),
    (255, 75, 105),
    (60, 225, 145),
    (255, 190, 55),
    (180, 100, 255),
    (255, 100, 205)
]

font = pygame.font.SysFont("arial", 23, bold=True)
small = pygame.font.SysFont("arial", 17, bold=True)
big = pygame.font.SysFont("arial", 35, bold=True)

# ENGLISH VOICE FILES
DOWNLOAD = os.path.dirname(os.path.abspath(__file__)) + "/"

voice_names = [
    "great_move",
    "amazing",
    "awesome_combo",
    "perfect",
    "new_high_score",
    "game_over",
    "level_up"
]

voices = {}

for name in voice_names:
    try:
        voices[name] = pygame.mixer.Sound(
            DOWNLOAD + name + ".wav"
        )
    except:
        pass

def say(name):
    if name in voices:
        try:
            voices[name].play()
        except:
            pass

# SAVE DATA
SAVE_FILE = os.path.join(os.path.expanduser("~"), "color_block_ultra.json")

best = 0
coins = 0

try:
    with open(SAVE_FILE, "r") as f:
        data = json.load(f)
        best = data.get("best", 0)
        coins = data.get("coins", 0)
except:
    pass

def save_data():
    try:
        with open(SAVE_FILE, "w") as f:
            json.dump({
                "best": best,
                "coins": coins
            }, f)
    except:
        pass

# BOARD
N = 10
CELL = min((W - 18) // N, int(H * 0.055))
BOARD_SIZE = CELL * N
BX = (W - BOARD_SIZE) // 2
BY = int(H * 0.205)

board = [[None for _ in range(N)] for _ in range(N)]

# BLOCK SHAPES
SHAPES = [
    [(0,0)],
    [(0,0),(1,0)],
    [(0,0),(0,1)],
    [(0,0),(1,0),(2,0)],
    [(0,0),(0,1),(0,2)],
    [(0,0),(1,0),(0,1),(1,1)],
    [(0,0),(1,0),(2,0),(0,1)],
    [(0,0),(0,1),(1,1),(2,1)],
    [(0,0),(1,0),(2,0),(1,1)],
    [(0,0),(0,1),(0,2),(1,2)],
    [(0,0),(1,0),(1,1),(1,2)],
    [(0,0),(1,0),(2,0),(0,1),(1,1),(2,1)],
    [(0,0),(0,1),(0,2),(1,0),(1,1),(1,2)],
    [(0,0),(1,0),(2,0),(3,0)],
    [(0,0),(0,1),(0,2),(0,3)]
]

def make_piece():
    return {
        "shape": random.choice(SHAPES),
        "color": random.choice(COLORS)
    }

pieces = [make_piece() for _ in range(3)]

# GAME DATA
score = 0
level = 1
combo = 0
game_over = False
dragging = None
drag_pos = (0, 0)
particles = []
high_announced = False
level_announced = False

# TEXT
def draw_text(value, x, y, f=font, color=WHITE):
    image = f.render(str(value), True, color)
    screen.blit(image, (x, y))

# BLOCK DRAWING
def draw_block(x, y, color, size=CELL):
    rect = pygame.Rect(
        int(x + 2), int(y + 2),
        size - 4, size - 4
    )

    pygame.draw.rect(
        screen, color, rect, border_radius=7
    )

    light = tuple(min(255, c + 45) for c in color)

    pygame.draw.line(
        screen, light,
        (rect.x + 6, rect.y + 5),
        (rect.right - 6, rect.y + 5), 2
    )

# PARTICLES
def explosion(x, y, color, amount=6):
    for _ in range(amount):
        angle = random.random() * math.tau
        speed = random.uniform(1, 3)

        particles.append([
            x, y,
            math.cos(angle) * speed,
            math.sin(angle) * speed,
            18, color
        ])

def update_particles():
    for p in particles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 1

        if p[4] <= 0:
            particles.remove(p)

def draw_particles():
    for p in particles:
        pygame.draw.circle(
            screen, p[5],
            (int(p[0]), int(p[1])),
            max(1, p[4] // 5)
        )

# PIECES
def draw_piece(piece, center, top, size):
    shape = piece["shape"]
    width = (max(x for x, y in shape) + 1) * size
    start = center - width // 2

    for x, y in shape:
        draw_block(
            start + x * size,
            top + y * size,
            piece["color"],
            size
        )

# PLACEMENT
def can_place(piece, row, col):
    for x, y in piece["shape"]:
        r = row + y
        c = col + x

        if not (0 <= r < N and 0 <= c < N):
            return False

        if board[r][c] is not None:
            return False

    return True

def clear_lines():
    global score, coins, combo, level

    rows = [
        r for r in range(N)
        if all(board[r][c] is not None for c in range(N))
    ]

    cols = [
        c for c in range(N)
        if all(board[r][c] is not None for r in range(N))
    ]

    if not rows and not cols:
        combo = 0
        return

    combo += 1
    cleared = set()

    for r in rows:
        for c in range(N):
            cleared.add((r, c))

    for c in cols:
        for r in range(N):
            cleared.add((r, c))

    for r, c in cleared:
        color = board[r][c]

        if color:
            explosion(
                BX + c * CELL + CELL // 2,
                BY + r * CELL + CELL // 2,
                color
            )

        board[r][c] = None

    score += len(cleared) * 2
    score += (len(rows) + len(cols)) * 10
    score += max(0, combo - 1) * 20

    coins += len(cleared)

    new_level = score // 300 + 1

    if new_level > level:
        level = new_level
        say("level_up")

    if combo >= 3:
        say("awesome_combo")
    elif combo == 2:
        say("amazing")
    else:
        say("great_move")

def place_piece(piece, row, col):
    global score, best, high_announced

    if not can_place(piece, row, col):
        return False

    for x, y in piece["shape"]:
        r = row + y
        c = col + x

        board[r][c] = piece["color"]

    score += len(piece["shape"]) * 2

    clear_lines()

    if score > best:
        best = score

        if not high_announced:
            say("new_high_score")
            high_announced = True

    save_data()
    return True

def has_moves():
    for piece in pieces:
        if piece is None:
            continue

        for r in range(N):
            for c in range(N):
                if can_place(piece, r, c):
                    return True

    return False

def restart():
    global board, score, level, combo
    global game_over, pieces, particles
    global high_announced

    board = [[None for _ in range(N)] for _ in range(N)]
    score = 0
    level = 1
    combo = 0
    game_over = False
    high_announced = False
    particles = []
    pieces = [make_piece() for _ in range(3)]

# DRAW SCREEN
def draw():
    screen.fill(BG)

    draw_text("COLOR BLOCK PRO", 18, 18, big)
    draw_text("SCORE: " + str(score), 20, 72)
    draw_text("BEST: " + str(best), 20, 108)
    draw_text("COINS: " + str(coins), 20, 144)

    draw_text(
        "LEVEL " + str(level),
        W - 140, 75, small
    )

    # BOARD
    pygame.draw.rect(
        screen, (28, 37, 58),
        (BX - 5, BY - 5,
         BOARD_SIZE + 10, BOARD_SIZE + 10),
        border_radius=12
    )

    for r in range(N):
        for c in range(N):
            x = BX + c * CELL
            y = BY + r * CELL

            pygame.draw.rect(
                screen, GRID_COLOR,
                (x + 2, y + 2, CELL - 4, CELL - 4),
                border_radius=5
            )

            if board[r][c] is not None:
                draw_block(x, y, board[r][c])

    # COMBO
    if combo >= 2:
        draw_text(
            str(combo) + "x COMBO!",
            W // 2 - 75, BY - 35,
            small, (255, 205, 65)
        )

    # PIECES
    slot_y = BY + BOARD_SIZE + 45
    slot_width = W // 3
    preview = max(18, CELL // 2)

    for i, piece in enumerate(pieces):
        if piece is not None and dragging != i:
            draw_piece(
                piece,
                slot_width * i + slot_width // 2,
                slot_y,
                preview
            )

    # DRAGGING
    if dragging is not None:
        piece = pieces[dragging]

        if piece:
            mx, my = drag_pos
            min_x = min(x for x, y in piece["shape"])
            min_y = min(y for x, y in piece["shape"])

            for x, y in piece["shape"]:
                draw_block(
                    mx + (x - min_x) * CELL,
                    my + (y - min_y) * CELL,
                    piece["color"]
                )

    draw_particles()

    # GAME OVER
    if game_over:
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 190))
        screen.blit(shade, (0, 0))

        draw_text(
            "GAME OVER",
            W // 2 - 110, H // 2 - 65, big
        )

        draw_text(
            "FINAL SCORE: " + str(score),
            W // 2 - 100, H // 2 - 15
        )

        draw_text(
            "TAP TO PLAY AGAIN",
            W // 2 - 110, H // 2 + 35, small
        )

    pygame.display.flip()

# MAIN LOOP
running = True

while running:
    clock.tick(30)
    update_particles()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos

            if game_over:
                restart()
                continue

            slot_y = BY + BOARD_SIZE + 45
            slot_width = W // 3

            if my >= slot_y - CELL:
                for i, piece in enumerate(pieces):
                    if piece is None:
                        continue

                    if slot_width * i <= mx < slot_width * (i + 1):
                        dragging = i
                        drag_pos = (
                            mx - CELL // 2,
                            my - CELL // 2
                        )
                        break

        elif event.type == pygame.MOUSEMOTION:
            if dragging is not None:
                mx, my = event.pos
                drag_pos = (
                    mx - CELL // 2,
                    my - CELL // 2
                )

        elif event.type == pygame.MOUSEBUTTONUP:
            if dragging is not None:
                mx, my = event.pos

                col = (mx - BX) // CELL
                row = (my - BY) // CELL

                piece = pieces[dragging]

                if place_piece(piece, row, col):
                    pieces[dragging] = None

                    if all(p is None for p in pieces):
                        pieces = [make_piece() for _ in range(3)]

                    if not has_moves():
                        game_over = True
                        say("game_over")

                dragging = None

    draw()

pygame.quit()
