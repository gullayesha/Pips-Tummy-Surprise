import array
import json
import math
import os
import random

import pygame

W, H = 480, 640
PX, PY = 240, 310
FOOD_Y = 588
FOOD_X = [32 + i * 60 for i in range(8)]
GAME_TIME = 20.0
RATE = 22050
SAVE_PATH = os.path.join(os.path.expanduser("~"), ".pip_tummy_surprise.json")

SKY = (255, 244, 214)
HALO = (255, 232, 170)
GRASS = (150, 210, 130)
SHELF = (236, 196, 146)
SHELF_EDGE = (206, 160, 110)
INK = (60, 50, 70)
DARK = (50, 40, 50)
WHITE = (255, 255, 255)
RED = (235, 80, 80)
ORANGE = (255, 150, 60)
YELLOW = (255, 214, 70)
GREEN = (90, 190, 100)
LIME = (160, 220, 90)
CYAN = (90, 210, 220)
BLUE = (80, 130, 235)
PURPLE = (150, 100, 220)
PINK = (255, 140, 190)
GOLD = (245, 190, 40)
GRAY = (170, 170, 180)
CREAM = (255, 236, 190)
SEED = (60, 40, 40)

SURPRISES = [
    [("Confetti burst", [RED, YELLOW, PINK, BLUE], "square"),
     ("Heart shower", [PINK, RED], "heart"),
     ("Tiny fireworks", [ORANGE, YELLOW, WHITE], "star")],
    [("Rainbow sneeze", [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE], "circle"),
     ("Golden stars", [GOLD, YELLOW], "star"),
     ("Banana peel party", [YELLOW, CREAM], "square")],
    [("Sparkle trees", [GREEN, LIME], "star"),
     ("Green bubbles", [LIME, CYAN], "ring"),
     ("Tiny frogs hop out", [GREEN, LIME], "circle")],
    [("Music notes", [YELLOW, ORANGE, PURPLE], "note"),
     ("Cheesy confetti", [YELLOW, ORANGE], "square"),
     ("Mouse parade", [GRAY, PINK], "circle")],
    [("Blue bubbles", [BLUE, CYAN, WHITE], "ring"),
     ("Purple stars", [PURPLE, PINK], "star"),
     ("Berry hearts", [BLUE, PURPLE], "heart")],
    [("Seed spitting", [SEED, RED], "circle"),
     ("Pink snow", [PINK, WHITE], "circle"),
     ("Splash party", [RED, GREEN, PINK], "ring")],
    [("Strawberry sparkles", [RED, PINK, WHITE], "star"),
     ("Sweet hearts", [RED, PINK], "heart"),
     ("Jam splash", [RED, (200, 40, 80)], "ring")],
    [("Bunny hop puffs", [ORANGE, CREAM], "circle"),
     ("Carrot confetti", [ORANGE, GREEN], "square"),
     ("Orange stars", [ORANGE, GOLD], "star")],
]
NFOODS = len(SURPRISES)
TOTAL = NFOODS * 3

HATS = [("No hat", 0), ("Party hat", 3), ("Flower", 6), ("Top hat", 10),
        ("Crown", 14), ("Wizard hat", 18), ("Star halo", TOTAL)]


def tone(freq, dur, vol=0.35, end=None):
    n = int(RATE * dur)
    out = array.array("h")
    phase = 0.0
    for i in range(n):
        f = freq if end is None else freq + (end - freq) * i / n
        phase += 2 * math.pi * f / RATE
        env = min(1.0, i / 150) * (1 - i / n)
        out.append(int(32767 * vol * env * math.sin(phase)))
    return out


def gap(dur):
    return array.array("h", [0]) * int(RATE * dur)


def melody(notes, dur):
    out = array.array("h")
    for f in notes:
        out.extend(tone(f, dur))
    return out


def init_sound():
    try:
        pygame.mixer.quit()
        pygame.mixer.init(RATE, -16, 1, 512)
    except pygame.error:
        return {}
    munch = array.array("h")
    for f in (220, 190, 210):
        munch.extend(tone(f, 0.06))
        munch.extend(gap(0.04))
    wave = {
        "tap": tone(700, 0.05),
        "munch": munch,
        "pop": tone(300, 0.22, end=1000),
        "new": melody([523, 659, 784, 1047], 0.09),
        "found": melody([659, 784], 0.08),
        "hat": melody([880, 1175], 0.07),
        "catch": tone(900, 0.06, end=1300),
        "done": melody([784, 988, 1175], 0.1),
        "win": melody([523, 659, 784, 1047, 784, 1047, 1319], 0.12),
    }
    try:
        return {k: pygame.mixer.Sound(buffer=v.tobytes()) for k, v in wave.items()}
    except pygame.error:
        return {}


def draw_shape(screen, shape, color, x, y, size):
    x, y, size = int(x), int(y), max(2, int(size))
    if shape == "circle":
        pygame.draw.circle(screen, color, (x, y), size)
    elif shape == "ring":
        pygame.draw.circle(screen, color, (x, y), size, 2)
    elif shape == "square":
        pygame.draw.rect(screen, color, (x - size, y - size, size * 2, size * 2))
    elif shape == "star":
        pts = []
        for i in range(10):
            r = size if i % 2 == 0 else size * 0.45
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((x + math.cos(a) * r, y + math.sin(a) * r))
        pygame.draw.polygon(screen, color, pts)
    elif shape == "heart":
        r = max(2, size // 2)
        pygame.draw.circle(screen, color, (x - r, y - r // 2), r)
        pygame.draw.circle(screen, color, (x + r, y - r // 2), r)
        pygame.draw.polygon(screen, color, [(x - size, y - r // 4), (x + size, y - r // 4), (x, y + size)])
    elif shape == "note":
        r = max(2, size // 2)
        pygame.draw.circle(screen, color, (x, y + size // 2), r)
        pygame.draw.line(screen, color, (x + r - 1, y + size // 2), (x + r - 1, y - size), 3)


def draw_food(screen, i, cx, cy, s=1.0):
    def r(v):
        return int(v * s)

    if i == 0:
        pygame.draw.circle(screen, RED, (cx, cy + r(3)), r(24))
        pygame.draw.rect(screen, (110, 70, 40), (cx - r(2), cy - r(28), r(4), r(10)))
        pygame.draw.ellipse(screen, GREEN, (cx + r(2), cy - r(28), r(14), r(8)))
    elif i == 1:
        pygame.draw.arc(screen, YELLOW, (cx - r(28), cy - r(34), r(56), r(56)), math.pi * 1.05, math.pi * 1.95, r(9))
    elif i == 2:
        pygame.draw.rect(screen, (140, 200, 90), (cx - r(6), cy + r(4), r(12), r(22)))
        pygame.draw.circle(screen, GREEN, (cx - r(12), cy - r(6)), r(14))
        pygame.draw.circle(screen, GREEN, (cx + r(12), cy - r(6)), r(14))
        pygame.draw.circle(screen, GREEN, (cx, cy - r(16)), r(15))
    elif i == 3:
        pygame.draw.polygon(screen, YELLOW, [(cx - r(28), cy + r(18)), (cx + r(28), cy + r(18)),
                                             (cx + r(28), cy - r(4)), (cx - r(28), cy - r(20))])
        pygame.draw.circle(screen, ORANGE, (cx - r(10), cy + r(7)), r(4))
        pygame.draw.circle(screen, ORANGE, (cx + r(12), cy + r(5)), r(5))
        pygame.draw.circle(screen, ORANGE, (cx + r(2), cy - r(6)), r(3))
    elif i == 4:
        pygame.draw.circle(screen, BLUE, (cx, cy), r(22))
        pygame.draw.circle(screen, (140, 170, 250), (cx - r(7), cy - r(7)), r(5))
        pygame.draw.circle(screen, (50, 70, 150), (cx, cy - r(17)), r(5))
    elif i == 5:
        pygame.draw.circle(screen, GREEN, (cx, cy), r(26))
        pygame.draw.circle(screen, (250, 100, 110), (cx, cy), r(21))
        for dx, dy in ((-8, -4), (8, -4), (0, 8)):
            pygame.draw.ellipse(screen, SEED, (cx + r(dx) - r(2), cy + r(dy) - r(3), r(5), r(7)))
    elif i == 6:
        berry = (230, 60, 80)
        pygame.draw.circle(screen, berry, (cx - r(11), cy - r(8)), r(13))
        pygame.draw.circle(screen, berry, (cx + r(11), cy - r(8)), r(13))
        pygame.draw.polygon(screen, berry, [(cx - r(24), cy - r(4)), (cx + r(24), cy - r(4)), (cx, cy + r(26))])
        pygame.draw.polygon(screen, GREEN, [(cx - r(12), cy - r(20)), (cx + r(12), cy - r(20)), (cx, cy - r(10))])
        for dx, dy in ((-9, -2), (9, -2), (0, 6), (0, 16)):
            pygame.draw.circle(screen, YELLOW, (cx + r(dx), cy + r(dy)), max(1, r(2)))
    else:
        pygame.draw.polygon(screen, ORANGE, [(cx - r(13), cy - r(22)), (cx + r(13), cy - r(22)), (cx, cy + r(28))])
        for dx in (-9, 0, 9):
            pygame.draw.ellipse(screen, GREEN, (cx + r(dx) - r(4), cy - r(40), r(8), r(20)))


def draw_hat(screen, hat, cx, cy, t):
    if hat == 1:
        pygame.draw.polygon(screen, PINK, [(cx - 22, cy - 70), (cx + 22, cy - 70), (cx, cy - 128)])
        pygame.draw.circle(screen, YELLOW, (cx - 6, cy - 92), 4)
        pygame.draw.circle(screen, YELLOW, (cx + 7, cy - 82), 4)
        pygame.draw.circle(screen, YELLOW, (cx, cy - 130), 7)
    elif hat == 2:
        for k in range(5):
            a = k * 2 * math.pi / 5
            pygame.draw.circle(screen, PINK, (int(cx + math.cos(a) * 13), int(cy - 84 + math.sin(a) * 13)), 9)
        pygame.draw.circle(screen, YELLOW, (cx, cy - 84), 7)
    elif hat == 3:
        pygame.draw.rect(screen, INK, (cx - 22, cy - 116, 44, 42))
        pygame.draw.rect(screen, RED, (cx - 22, cy - 86, 44, 9))
        pygame.draw.rect(screen, INK, (cx - 34, cy - 76, 68, 8))
    elif hat == 4:
        pygame.draw.polygon(screen, GOLD, [(cx - 26, cy - 70), (cx - 26, cy - 102), (cx - 13, cy - 88),
                                           (cx, cy - 106), (cx + 13, cy - 88), (cx + 26, cy - 102),
                                           (cx + 26, cy - 70)])
        pygame.draw.circle(screen, RED, (cx, cy - 82), 4)
        pygame.draw.circle(screen, BLUE, (cx - 14, cy - 80), 3)
        pygame.draw.circle(screen, BLUE, (cx + 14, cy - 80), 3)
    elif hat == 5:
        pygame.draw.polygon(screen, PURPLE, [(cx - 28, cy - 74), (cx + 28, cy - 74), (cx + 6, cy - 134)])
        pygame.draw.ellipse(screen, (120, 80, 190), (cx - 38, cy - 82, 76, 16))
        draw_shape(screen, "star", YELLOW, cx - 2, cy - 100, 7)
    elif hat == 6:
        draw_shape(screen, "star", GOLD, cx, cy - 106 + math.sin(t * 3) * 4, 20)


def draw_pet(screen, t, state, st, blink, mp, hat=0, px=PX, py=PY, mood="happy"):
    bob = math.sin(t * 2) * 4
    w, h, wig, bp = 170, 150, 0.0, 1.0
    if state == "chew":
        k = math.sin(st * 18) * 6
        w, h, bp = w + k, h - k, 1 + 0.05 * math.sin(st * 18)
    elif state == "pop":
        wig = math.sin(st * 45) * 6 * max(0.0, 1 - st / 0.9)
        bp = 1 + 0.18 * abs(math.sin(st * 14))
    cx, cy = int(px + wig), int(py + bob)
    body, dark = (120, 205, 180), (92, 178, 158)

    pygame.draw.ellipse(screen, (225, 205, 170), (px - 80, py + 92, 160, 24))
    for sx in (-1, 1):
        pygame.draw.circle(screen, dark, (cx + sx * 56, cy - 68), 24)
        pygame.draw.circle(screen, PINK, (cx + sx * 56, cy - 68), 12)
        pygame.draw.ellipse(screen, dark, (cx + sx * 36 - 18, int(cy + h / 2 - 14), 36, 22))
    pygame.draw.ellipse(screen, body, (int(cx - w / 2), int(cy - h / 2), int(w), int(h)))
    bw, bh = int(80 * bp), int(46 * bp)
    pygame.draw.ellipse(screen, (205, 242, 228), (cx - bw // 2, cy + 24, bw, bh))

    for sx in (-1, 1):
        ex, ey = cx + sx * 30, cy - 26
        if blink > 0 or mood == "sleepy":
            pygame.draw.line(screen, DARK, (ex - 12, ey), (ex + 12, ey), 4)
        else:
            pygame.draw.circle(screen, WHITE, (ex, ey), 15)
            dx = max(-5, min(5, (mp[0] - ex) / 25))
            dy = max(-5, min(5, (mp[1] - ey) / 25))
            ix, iy = int(ex + dx), int(ey + dy)
            pupil = 10 if mood == "excited" else 8
            pygame.draw.circle(screen, DARK, (ix, iy), pupil)
            pygame.draw.circle(screen, WHITE, (ix + 3, iy - 3), 3)
        pygame.draw.circle(screen, (255, 170, 190), (cx + sx * 52, cy + 6), 10)

    if state == "fly":
        open_h = 26
    elif mood == "excited" and state == "idle":
        open_h = 12
    elif state == "pop" and st < 0.35:
        open_h = 20
    elif state == "chew":
        open_h = 8 + abs(math.sin(st * 16)) * 18
    else:
        open_h = 0
    if open_h:
        mh = int(open_h)
        pygame.draw.ellipse(screen, (120, 40, 60), (cx - 15, cy + 2, 30, mh))
        pygame.draw.ellipse(screen, PINK, (cx - 9, cy + 2 + mh // 2, 18, max(2, mh // 2)))
    else:
        pygame.draw.arc(screen, DARK, (cx - 16, cy - 8, 32, 22), math.pi * 1.1, math.pi * 1.9, 3)
    draw_hat(screen, hat, cx, cy, t)


def burst(parts, colors, shape):
    for _ in range(46):
        a = -math.pi / 2 + random.uniform(-1.2, 1.2)
        sp = random.uniform(220, 560)
        parts.append({
            "x": PX, "y": PY + 30,
            "vx": math.cos(a) * sp, "vy": math.sin(a) * sp,
            "life": random.uniform(1.4, 2.2),
            "color": random.choice(colors), "shape": shape,
            "size": random.randint(6, 12),
        })


def load_save():
    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}



class Game:
    """Pip's Tummy Surprise 2.0 - menus, collection, settings and mobile-friendly play."""
    def __init__(self, screen):
        self.screen = screen
        self.small = pygame.font.SysFont("comicsansms", 20)
        self.tiny = pygame.font.SysFont("comicsansms", 16)
        self.big = pygame.font.SysFont("comicsansms", 30, bold=True)
        self.title_font = pygame.font.SysFont("comicsansms", 38, bold=True)
        self.sounds = init_sound()
        self.pet_surf = pygame.Surface((300, 340), pygame.SRCALPHA)
        self.save_path = os.path.join(
            os.environ.get("ANDROID_PRIVATE", os.path.expanduser("~")),
            ".pip_tummy_surprise.json"
        )
        data = self.load_save()
        self.found = set()
        raw_found = data.get("found", [])
        if isinstance(raw_found, list):
            for item in raw_found:
                if (isinstance(item, list) and len(item) == 2
                    and all(isinstance(v, int) for v in item)
                    and 0 <= item[0] < NFOODS and 0 <= item[1] < 3):
                    self.found.add((item[0], item[1]))
        self.muted = bool(data.get("muted", False))
        try:
            self.best = max(0, int(data.get("best", 0)))
        except (TypeError, ValueError):
            self.best = 0
        try:
            self.coins = max(0, int(data.get("coins", 0)))
        except (TypeError, ValueError):
            self.coins = 0
        self.hat = self.valid_index(data.get("hat", 0), len(HATS), 0)
        self.accessory = self.valid_index(data.get("accessory", 0), 5, 0)
        self.background = self.valid_index(data.get("background", 0), 4, 0)
        self.daily_date = str(data.get("daily_date", ""))
        self.daily_claimed = bool(data.get("daily_claimed", False))
        self.daily_feed = max(0, min(2, self.safe_int(data.get("daily_feed", 0))))
        self.daily_catch = max(0, min(15, self.safe_int(data.get("daily_catch", 0))))
        self.daily_reward_date = str(data.get("daily_reward_date", ""))

        self.screen_name = "menu"
        self.mode = "main"
        self.state, self.st, self.t = "idle", 0.0, 0.0
        self.food, self.start, self.burst_done = 0, (0, 0), False
        self.parts = []
        self.caption, self.caption_t, self.caption_new = "", 0.0, False
        self.note, self.note_t = "", 0.0
        self.fed = bool(self.found)
        self.complete = len(self.found) == TOTAL
        self.blink, self.blink_t = 0.0, 2.5
        self.mood = "happy"
        self.g_time, self.g_foods, self.g_caught = 0.0, [], 0
        self.g_spawn, self.g_x, self.g_chew = 0.0, W / 2, 9.0
        self.difficulty = 1
        self.paused_from = "game"
        self.last_daily_day = ""
        self.ensure_daily()
        self.save()

    @staticmethod
    def safe_int(value, default=0):
        try:
            return int(value)
        except (TypeError, ValueError):
            return default

    @staticmethod
    def valid_index(value, length, default=0):
        value = Game.safe_int(value, default)
        return value if 0 <= value < length else default

    def load_save(self):
        try:
            with open(self.save_path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError, TypeError):
            return {}

    def save(self):
        data = {
            "found": sorted([list(x) for x in self.found]),
            "hat": self.hat, "accessory": self.accessory,
            "background": self.background, "muted": self.muted,
            "best": self.best, "coins": self.coins,
            "daily_date": self.daily_date, "daily_claimed": self.daily_claimed,
            "daily_feed": self.daily_feed, "daily_catch": self.daily_catch,
            "daily_reward_date": self.daily_reward_date
        }
        try:
            os.makedirs(os.path.dirname(self.save_path), exist_ok=True)
            temp_path = self.save_path + ".tmp"
            with open(temp_path, "w", encoding="utf-8") as fh:
                json.dump(data, fh)
            os.replace(temp_path, self.save_path)
        except (OSError, TypeError):
            pass

    def play(self, name):
        if not self.muted and name in self.sounds:
            try:
                self.sounds[name].play()
            except pygame.error:
                pass

    def ensure_daily(self):
        today = __import__("datetime").date.today().isoformat()
        if self.daily_date != today:
            self.daily_date = today
            self.daily_claimed = False
            self.daily_feed = 0
            self.daily_catch = 0
            self.save()

    def daily_complete(self):
        return self.daily_feed >= 2 or self.daily_catch >= 15

    def claim_daily(self):
        self.ensure_daily()
        if self.daily_complete() and not self.daily_claimed:
            self.daily_claimed = True
            self.coins += 25
            self.daily_reward_date = self.daily_date
            self.caption, self.caption_t, self.caption_new = "Daily reward: +25 coins!", 3.0, True
            self.play("new")
            self.save()

    def reveal(self, f, s, bonus=False):
        name, colors, shape = SURPRISES[f][s]
        burst(self.parts, colors, shape)
        is_new = (f, s) not in self.found
        before = len(self.found)
        self.found.add((f, s))
        if is_new:
            self.coins += 3
        self.caption = ("Bonus: " if bonus else "") + name + "!"
        self.caption_t, self.caption_new = 2.6, is_new
        unlocked = [n for n, need in HATS if need and before < need <= len(self.found)]
        if unlocked:
            self.note, self.note_t = f"New hat: {unlocked[-1]}! Open Wardrobe.", 4.5
        self.play("pop")
        if len(self.found) == TOTAL and not self.complete:
            self.complete = True
            self.caption, self.caption_t, self.caption_new = f"You found all {TOTAL} surprises!", 5.0, False
            self.play("win")
        elif is_new:
            self.play("new")
        else:
            self.play("found")
        self.save()

    def pick_for(self, f):
        options = [s for s in range(3) if (f, s) not in self.found]
        return random.choice(options or [0, 1, 2])

    def pick_bonus(self):
        options = [(f, s) for f in range(NFOODS) for s in range(3) if (f, s) not in self.found]
        return random.choice(options) if options else (random.randrange(NFOODS), random.randrange(3))

    def set_screen(self, name):
        self.screen_name = name
        self.play("tap")

    def start_feeding(self, index):
        self.food, self.start = index, (FOOD_X[index], FOOD_Y)
        self.state, self.st, self.fed = "fly", 0.0, True
        self.mood = "excited"
        self.daily_feed = min(2, self.daily_feed + 1)
        self.play("tap")
        self.claim_daily()
        self.save()

    def click(self, pos):
        x, y = pos
        if self.screen_name == "menu":
            if pygame.Rect(105, 205, 270, 58).collidepoint(pos):
                self.set_screen("play")
            elif pygame.Rect(105, 278, 270, 48).collidepoint(pos):
                self.set_screen("collection")
            elif pygame.Rect(105, 338, 270, 48).collidepoint(pos):
                self.set_screen("daily")
            elif pygame.Rect(105, 398, 270, 48).collidepoint(pos):
                self.set_screen("settings")
            elif pygame.Rect(105, 458, 270, 48).collidepoint(pos):
                self.set_screen("wardrobe")
            return

        if self.screen_name in ("collection", "settings", "wardrobe", "daily", "results"):
            if pygame.Rect(15, 18, 105, 42).collidepoint(pos):
                self.set_screen("menu")
                return
            if self.screen_name == "results":
                if pygame.Rect(75, 420, 330, 58).collidepoint(pos):
                    self.start_game()
                elif pygame.Rect(75, 495, 330, 58).collidepoint(pos):
                    self.set_screen("menu")
                return
            if self.screen_name == "settings":
                if pygame.Rect(70, 180, 340, 54).collidepoint(pos):
                    self.muted = not self.muted
                    self.save()
                    self.play("tap")
                elif pygame.Rect(70, 260, 340, 54).collidepoint(pos):
                    self.found.clear()
                    self.hat = self.accessory = self.background = 0
                    self.best = self.coins = 0
                    self.daily_claimed = False
                    self.daily_feed = self.daily_catch = 0
                    self.complete = False
                    self.save()
                    self.caption, self.caption_t = "Progress reset", 2
                return
            if self.screen_name == "wardrobe":
                if pygame.Rect(35, 145, 195, 110).collidepoint(pos):
                    usable = [i for i, (_, need) in enumerate(HATS) if need <= len(self.found)]
                    if usable:
                        self.hat = usable[(usable.index(self.hat) + 1) % len(usable)] if self.hat in usable else usable[0]
                elif pygame.Rect(250, 145, 195, 110).collidepoint(pos):
                    self.accessory = (self.accessory + 1) % 5
                elif pygame.Rect(35, 290, 195, 110).collidepoint(pos):
                    self.background = (self.background + 1) % 4
                self.save()
                return
            return

        if self.screen_name == "play":
            if pygame.Rect(12, 12, 105, 40).collidepoint(pos):
                self.set_screen("menu")
                return
            if math.hypot(x - 28, y - 90) < 24:
                self.muted = not self.muted
                self.save()
                return
            if pygame.Rect(W - 116, 74, 106, 38).collidepoint(pos):
                self.difficulty = 1
                self.start_game()
                return
            if y >= 540 and self.state == "idle":
                idx = min(range(NFOODS), key=lambda i: abs(FOOD_X[i] - x))
                if abs(FOOD_X[idx] - x) < 34:
                    self.start_feeding(idx)
                    return
            if y < 500 and math.hypot(x - PX, y - PY) < 95:
                usable = [i for i, (_, need) in enumerate(HATS) if need <= len(self.found)]
                if len(usable) > 1:
                    self.hat = usable[(usable.index(self.hat) + 1) % len(usable)] if self.hat in usable else 0
                    self.play("hat")
                    self.save()
            return

        if self.screen_name == "game":
            if pygame.Rect(W - 112, 12, 100, 42).collidepoint(pos):
                self.paused_from = "game"
                self.screen_name = "paused"
                self.play("tap")
            return
        if self.screen_name == "paused":
            if pygame.Rect(75, 245, 330, 58).collidepoint(pos):
                self.screen_name = "game"
                self.play("tap")
            elif pygame.Rect(75, 320, 330, 58).collidepoint(pos):
                self.end_game(reward=False)
            return

    def start_game(self):
        self.screen_name = "game"
        self.g_time, self.g_foods, self.g_caught = 20.0, [], 0
        self.g_spawn, self.g_chew = 0.3, 9.0
        self.g_x = W / 2
        self.play("tap")

    def end_game(self, reward=True):
        self.screen_name = "results"
        self.state, self.st = "idle", 0.0
        if reward:
            self.best = max(self.best, self.g_caught)
            earned = max(1, self.g_caught // 3)
            self.coins += earned
            self.daily_catch = min(15, self.daily_catch + self.g_caught)
            self.claim_daily()
            self.play("done")
            f, s = self.pick_bonus()
            self.reveal(f, s, bonus=True)
        self.save()

    def update_game(self, dt, mp):
        self.g_time -= dt
        self.g_chew += dt
        target = max(75, min(W - 75, mp[0]))
        self.g_x += (target - self.g_x) * min(1.0, dt * 12)
        self.g_spawn -= dt
        if self.g_spawn <= 0:
            speed = random.uniform(150, 230)
            self.g_foods.append({"x": random.randint(30, W - 30), "y": -30.0,
                                 "v": speed, "i": random.randrange(NFOODS)})
            self.g_spawn = 0.55
        keep = []
        for f in self.g_foods:
            f["y"] += f["v"] * dt
            if f["y"] >= 520 and abs(f["x"] - self.g_x) < 58 and f["y"] < 580:
                self.g_caught += 1
                self.g_chew = 0.0
                self.play("catch")
            elif f["y"] < H + 30:
                keep.append(f)
        self.g_foods = keep
        if self.g_time <= 0:
            self.end_game()

    def update(self, dt, mp):
        self.t += dt
        self.st += dt
        self.blink_t -= dt
        if self.blink_t <= 0:
            self.blink, self.blink_t = 0.12, random.uniform(2, 4)
        if self.blink > 0:
            self.blink -= dt
        for p in self.parts:
            p["vy"] += 700 * dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["life"] -= dt
        self.parts = [p for p in self.parts if p["life"] > 0 and p["y"] < H + 20]
        self.caption_t -= dt
        self.note_t -= dt

        if self.screen_name == "game":
            self.update_game(dt, mp)
            return
        if self.screen_name != "play":
            return
        if self.state == "fly" and self.st >= 0.4:
            self.state, self.st = "chew", 0.0
            self.play("munch")
        elif self.state == "chew" and self.st >= 0.9:
            self.state, self.st, self.burst_done = "pop", 0.0, False
        elif self.state == "pop":
            if not self.burst_done and self.st >= 0.35:
                self.burst_done = True
                self.reveal(self.food, self.pick_for(self.food))
                self.mood = "happy"
            if self.st >= 0.9:
                self.state, self.st = "idle", 0.0

    def draw_button(self, rect, label, color=ORANGE, small=False):
        pygame.draw.rect(self.screen, color, rect, border_radius=14)
        pygame.draw.rect(self.screen, SHELF_EDGE, rect, 2, border_radius=14)
        font = self.tiny if small else self.small
        img = font.render(label, True, INK)
        self.screen.blit(img, img.get_rect(center=rect.center))

    def draw_back(self):
        self.draw_button(pygame.Rect(15, 18, 105, 42), "Back", (255, 220, 155), True)

    def draw_menu(self):
        s = self.screen
        s.fill(SKY)
        pygame.draw.circle(s, HALO, (240, 150), 105)
        draw_pet(s, self.t, "idle", 0, self.blink, (240, 150), self.hat, 240, 160)
        title = self.title_font.render("Pip's Tummy", True, INK)
        subtitle = self.title_font.render("Surprise!", True, (190, 95, 135))
        s.blit(title, title.get_rect(center=(240, 48)))
        s.blit(subtitle, subtitle.get_rect(center=(240, 88)))
        self.draw_button(pygame.Rect(105, 205, 270, 58), "PLAY", (255, 190, 95))
        self.draw_button(pygame.Rect(105, 278, 270, 48), "Surprise Collection", (255, 220, 155), True)
        self.draw_button(pygame.Rect(105, 338, 270, 48), "Daily Challenge", (190, 225, 170), True)
        self.draw_button(pygame.Rect(105, 398, 270, 48), "Settings", (190, 220, 245), True)
        self.draw_button(pygame.Rect(105, 458, 270, 48), "Wardrobe", (235, 195, 230), True)
        info = self.tiny.render(f"{len(self.found)}/{TOTAL} surprises  |  {self.coins} coins", True, INK)
        s.blit(info, info.get_rect(center=(240, 535)))

    def draw_play(self, mp):
        s = self.screen
        bg = [SKY, (225, 242, 255), (255, 230, 238), (225, 245, 215)][self.background]
        s.fill(bg)
        pygame.draw.circle(s, HALO, (PX, PY), 175)
        self.draw_button(pygame.Rect(12, 12, 105, 40), "Menu", (255, 220, 155), True)
        self.draw_button(pygame.Rect(W - 116, 74, 106, 38), "Snack Rain", (255, 200, 90), True)
        pygame.draw.rect(s, (255, 252, 240), (6, 8, W - 12, 64), 0, 12)
        for fi, group in enumerate(SURPRISES):
            for si, (_, colors, shape) in enumerate(group):
                idx = fi * 3 + si
                xx, yy = 30 + (idx % 12) * 36, 26 + (idx // 12) * 28
                if (fi, si) in self.found:
                    draw_shape(s, shape, colors[0], xx, yy, 8)
                else:
                    pygame.draw.circle(s, (214, 204, 194), (xx, yy), 8, 2)
        img = self.small.render(f"Found {len(self.found)}/{TOTAL}", True, INK)
        s.blit(img, img.get_rect(center=(W // 2, 90)))
        pygame.draw.rect(s, INK, (22, 84, 6, 12))
        pygame.draw.polygon(s, INK, [(28, 84), (37, 78), (37, 102), (28, 96)])
        if self.muted:
            pygame.draw.line(s, RED, (24, 78), (46, 102), 3)
        else:
            pygame.draw.arc(s, INK, (32, 82, 12, 16), -0.9, 0.9, 2)
        if self.state == "idle":
            self.mood = "sleepy" if int(self.t // 14) % 3 == 2 else "happy"
        draw_pet(s, self.t, self.state, self.st, self.blink, mp, self.hat, mood=self.mood)
        # Little accessory bow / glasses / scarf / flower / sparkle.
        if self.accessory == 1:
            pygame.draw.circle(s, PINK, (PX - 68, PY - 54), 10)
            pygame.draw.circle(s, PINK, (PX - 48, PY - 54), 10)
            pygame.draw.circle(s, GOLD, (PX - 58, PY - 54), 5)
        elif self.accessory == 2:
            pygame.draw.circle(s, INK, (PX - 30, PY - 26), 18, 3)
            pygame.draw.circle(s, INK, (PX + 30, PY - 26), 18, 3)
            pygame.draw.line(s, INK, (PX - 12, PY - 26), (PX + 12, PY - 26), 3)
        elif self.accessory == 3:
            pygame.draw.arc(s, RED, (PX - 55, PY + 8, 110, 60), 0, math.pi, 7)
        elif self.accessory == 4:
            draw_shape(s, "star", GOLD, PX + 75, PY - 55, 13)
        for p in self.parts:
            draw_shape(s, p["shape"], p["color"], p["x"], p["y"], p["size"])
        pygame.draw.rect(s, SHELF, (0, 548, W, H - 548))
        pygame.draw.rect(s, SHELF_EDGE, (0, 548, W, 6))
        for i, fx in enumerate(FOOD_X):
            hover = self.state == "idle" and math.hypot(mp[0] - fx, mp[1] - FOOD_Y) < 30
            draw_food(s, i, fx, FOOD_Y, 1.05 if hover else 0.9)
        if self.state == "fly":
            p = min(1.0, self.st / 0.4)
            e = 1 - (1 - p) ** 2
            fx = self.start[0] + (PX - self.start[0]) * e
            fy = self.start[1] + (PY + 14 - self.start[1]) * e
            draw_food(s, self.food, int(fx), int(fy), 0.9 - 0.4 * e)
        if not self.fed:
            img = self.small.render("Tap a food to feed Pip!", True, INK)
            s.blit(img, img.get_rect(center=(W // 2, 515)))
        self.draw_overlays()

    def draw_overlays(self):
        s = self.screen
        if self.caption_t > 0:
            img = self.big.render(self.caption, True, INK)
            s.blit(img, img.get_rect(center=(W // 2, 128)))
            if self.caption_new:
                tag = self.small.render("New!", True, (230, 90, 150))
                s.blit(tag, tag.get_rect(center=(W // 2, 160)))
        if self.note_t > 0:
            img = self.tiny.render(self.note, True, (120, 70, 170))
            s.blit(img, img.get_rect(center=(W // 2, 186)))

    def draw_collection(self):
        s = self.screen
        s.fill((255, 244, 225))
        self.draw_back()
        title = self.big.render("Surprise Book", True, INK)
        s.blit(title, title.get_rect(center=(240, 75)))
        for fi, group in enumerate(SURPRISES):
            for si, (name, colors, shape) in enumerate(group):
                idx = fi * 3 + si
                col, row = idx % 3, idx // 3
                rect = pygame.Rect(18 + col * 150, 112 + row * 62, 144, 56)
                pygame.draw.rect(s, (255, 252, 240), rect, border_radius=10)
                pygame.draw.rect(s, (220, 205, 180), rect, 1, border_radius=10)
                if (fi, si) in self.found:
                    draw_shape(s, shape, colors[0], rect.x + 20, rect.y + 27, 9)
                    label = name[:16]
                else:
                    pygame.draw.circle(s, (210, 200, 190), (rect.x + 20, rect.y + 27), 9, 2)
                    label = "???"
                img = self.tiny.render(label, True, INK)
                s.blit(img, (rect.x + 38, rect.y + 19))
        footer = self.small.render(f"Discovered {len(self.found)} of {TOTAL}", True, INK)
        s.blit(footer, footer.get_rect(center=(240, 600)))

    def draw_settings(self):
        s = self.screen
        s.fill((230, 242, 250))
        self.draw_back()
        title = self.big.render("Settings", True, INK)
        s.blit(title, title.get_rect(center=(240, 95)))
        self.draw_button(pygame.Rect(70, 180, 340, 54), "Sound: " + ("Off" if self.muted else "On"), (255, 220, 155))
        self.draw_button(pygame.Rect(70, 260, 340, 54), "Reset All Progress", (255, 185, 175))
        hint = self.tiny.render("Reset cannot be undone.", True, INK)
        s.blit(hint, hint.get_rect(center=(240, 335)))
        hint2 = self.tiny.render("Progress is saved automatically on this device.", True, INK)
        s.blit(hint2, hint2.get_rect(center=(240, 390)))

    def draw_wardrobe(self):
        s = self.screen
        s.fill((250, 232, 245))
        self.draw_back()
        title = self.big.render("Pip's Wardrobe", True, INK)
        s.blit(title, title.get_rect(center=(240, 88)))
        self.draw_button(pygame.Rect(35, 145, 195, 110), "Hat: " + HATS[self.hat][0], (255, 220, 155), True)
        self.draw_button(pygame.Rect(250, 145, 195, 110), "Accessory: " + ["None", "Bow", "Glasses", "Scarf", "Star"][self.accessory], (220, 205, 245), True)
        self.draw_button(pygame.Rect(35, 290, 195, 110), "Background: " + ["Cream", "Sky", "Pink", "Garden"][self.background], (195, 230, 190), True)
        note = self.tiny.render("Tap a card to cycle its style. Hats unlock as you discover surprises.", True, INK)
        s.blit(note, note.get_rect(center=(240, 450)))
        coins = self.small.render(f"Coins: {self.coins}", True, INK)
        s.blit(coins, coins.get_rect(center=(240, 505)))

    def draw_daily(self):
        s = self.screen
        s.fill((240, 248, 225))
        self.draw_back()
        title = self.big.render("Daily Challenge", True, INK)
        s.blit(title, title.get_rect(center=(240, 95)))
        lines = [
            f"Feed Pip twice: {self.daily_feed}/2",
            f"Catch 15 snacks: {self.daily_catch}/15",
            "Complete either challenge for 25 coins!"
        ]
        for i, line in enumerate(lines):
            img = self.small.render(line, True, INK)
            s.blit(img, img.get_rect(center=(240, 205 + i * 58)))
        if self.daily_claimed:
            msg = "Today's reward collected!"
        elif self.daily_complete():
            msg = "Challenge complete! Reward ready."
        else:
            msg = "Come back tomorrow for a new challenge."
        img = self.small.render(msg, True, (70, 135, 80))
        s.blit(img, img.get_rect(center=(240, 420)))

    def draw_game(self, mp):
        s = self.screen
        s.fill(SKY)
        pygame.draw.rect(s, GRASS, (0, 600, W, H - 600))
        self.draw_button(pygame.Rect(W - 112, 12, 100, 42), "Pause", (255, 220, 155), True)
        img = self.small.render(f"Snack Rain!  Caught {self.g_caught}   Best {self.best}", True, INK)
        s.blit(img, img.get_rect(center=(W // 2, 90)))
        frac = max(0.0, self.g_time / 20.0)
        pygame.draw.rect(s, (230, 220, 200), (40, 125, W - 80, 12), 0, 5)
        pygame.draw.rect(s, ORANGE, (40, 125, int((W - 80) * frac), 12), 0, 5)
        for f in self.g_foods:
            draw_food(s, f["i"], int(f["x"]), int(f["y"]), 0.8)
        self.pet_surf.fill((0, 0, 0, 0))
        state = "chew" if self.g_chew < 0.3 else "idle"
        draw_pet(self.pet_surf, self.t, state, self.g_chew, self.blink, (self.g_x, 0), self.hat, 150, 170)
        s.blit(pygame.transform.smoothscale(self.pet_surf, (150, 170)), (int(self.g_x) - 75, 470))

    def draw_paused(self):
        self.draw_game((self.g_x, 0))
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((40, 35, 55, 155))
        self.screen.blit(overlay, (0, 0))
        label = self.title_font.render("PAUSED", True, WHITE)
        self.screen.blit(label, label.get_rect(center=(240, 185)))
        self.draw_button(pygame.Rect(75, 245, 330, 58), "Resume", (190, 225, 170))
        self.draw_button(pygame.Rect(75, 320, 330, 58), "Quit Game", (255, 190, 175))

    def draw_results(self):
        s = self.screen
        s.fill((255, 242, 220))
        title = self.big.render("Snack Rain Results", True, INK)
        s.blit(title, title.get_rect(center=(240, 135)))
        for i, line in enumerate((f"Snacks caught: {self.g_caught}",
                                  f"Best score: {self.best}",
                                  f"Coins earned: {max(1, self.g_caught // 3)}")):
            img = self.small.render(line, True, INK)
            s.blit(img, img.get_rect(center=(240, 225 + i * 48)))
        self.draw_button(pygame.Rect(75, 420, 330, 58), "Play Again", (190, 225, 170))
        self.draw_button(pygame.Rect(75, 495, 330, 58), "Main Menu", (255, 220, 155))

    def draw(self, mp):
        if self.screen_name == "menu":
            self.draw_menu()
        elif self.screen_name == "play":
            self.draw_play(mp)
        elif self.screen_name == "collection":
            self.draw_collection()
        elif self.screen_name == "settings":
            self.draw_settings()
        elif self.screen_name == "wardrobe":
            self.draw_wardrobe()
        elif self.screen_name == "daily":
            self.draw_daily()
        elif self.screen_name == "game":
            self.draw_game(mp)
        elif self.screen_name == "paused":
            self.draw_paused()
        elif self.screen_name == "results":
            self.draw_results()
        pygame.display.flip()


def main():
    pygame.mixer.pre_init(RATE, -16, 1, 512)
    pygame.init()
    try:
        screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.RESIZABLE)
    except pygame.error:
        screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Pip's Tummy Surprise 2.0")
    clock = pygame.time.Clock()
    game = Game(screen)
    running = True
    finger_pos = (W // 2, H // 2)
    touch_active = False
    while running:
        dt = min(clock.tick(60) / 1000, 0.05)
        mp = pygame.mouse.get_pos()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                game.save()
                running = False
            elif ev.type == pygame.MOUSEBUTTONDOWN:
                game.click(ev.pos)
            elif ev.type == pygame.FINGERDOWN:
                touch_active = True
                finger_pos = (int(ev.x * W), int(ev.y * H))
                game.click(finger_pos)
            elif ev.type == pygame.FINGERMOTION and game.screen_name == "game":
                touch_active = True
                finger_pos = (int(ev.x * W), int(ev.y * H))
                mp = finger_pos
            elif ev.type == pygame.FINGERUP:
                touch_active = False
            elif ev.type == pygame.MOUSEMOTION and game.screen_name == "game":
                mp = ev.pos
            elif ev.type == pygame.KEYDOWN:
                if ev.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    if game.screen_name == "game":
                        game.screen_name = "paused"
                    elif game.screen_name == "paused":
                        game.screen_name = "game"
                    elif game.screen_name != "menu":
                        game.set_screen("menu")
                elif ev.key == pygame.K_SPACE and game.screen_name == "paused":
                    game.screen_name = "game"
            elif ev.type == pygame.WINDOWFOCUSLOST and game.screen_name == "game":
                game.screen_name = "paused"
        if game.screen_name == "game":
            # Finger drag coordinates are normalized by SDL; mouse is used on desktop.
            if touch_active:
                mp = finger_pos
            elif pygame.mouse.get_focused():
                mp = pygame.mouse.get_pos()
        game.update(dt, mp)
        game.draw(mp)
    pygame.quit()


if __name__ == "__main__":
    main()
