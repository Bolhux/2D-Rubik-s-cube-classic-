import pygame as pg
import random as rn
from copy import deepcopy
from collections import deque

pg.init()

FPS = 60
WIDTH = 600
HEIGHT = 1230

GRID = 3
CELL = 100
SMALL_CELL = CELL // 4
NUM_FACES = 6

BG_COL = [205] * 3
CUBE_COLORS = [
    (255, 0, 0),
    (0, 255, 0),
    (0, 0, 255),
    (255, 255, 0),
    (255, 255, 255),
    (255, 0, 255),
]


class RubikCube:
    def __init__(self, screen):
        self.screen = screen
        self.faces = [[CUBE_COLORS[f] for _ in range(GRID**2)] for f in range(NUM_FACES)]

        front_back = self.faces[:2]
        left_right = self.faces[2:4]
        top_bottom = self.faces[4:6]

        self.rubik = deepcopy([left_right, front_back, top_bottom])

        self.front_tiles = []
        for i in range(GRID**2):
            x = i % GRID * CELL + (WIDTH - CELL * GRID) // 2
            y = i // GRID * CELL + (HEIGHT - CELL * GRID) // 2
            self.front_tiles.append((x, y))

        self.history = []
        self.scramble_queue = []
        self.scramble_timer = 0
        self.is_scrambling = True
        self.generate_live_scramble(10)

    def rotate_tile(self, index, dir, axis="y"):
        rotated_cells = deque()
        index = int(index)

        x_array = [a for r in zip(*self.rubik[:2]) for a in r]
        y_array = [a for r in zip(*self.rubik[1:]) for a in r]
        self.history.append((index, dir, axis))

        if axis == "x":
            for r in x_array:
                start, end = index // 3 * 3, index // 3 * 3 + 3
                rotated_cells.append(r[start:end])
            rotated_cells.rotate(dir)
            for i, a in enumerate(x_array):
                a[start:end] = rotated_cells[i]
            for i in range(2):
                if index // GRID == (i * 2):
                    self.rotate_90(y_array[(1 - i) * 2 + 1], dir)

        else:
            start, jump = index % 3, 3
            for c in y_array:
                rotated_cells.append(c[start::jump])
            rotated_cells.rotate(dir)
            for i, a in enumerate(y_array):
                a[start::jump] = rotated_cells[i]
            for i in range(2):
                if start == (i * 2):
                    self.rotate_90(x_array[(1 - i) * 2], dir)

    def touch_event(self, event):
        if not (event.type == pg.FINGERUP or event.type == pg.FINGERMOTION):
            return

        start_x, start_y = self.front_tiles[0]
        finx, finy = event.x * WIDTH, event.y * HEIGHT
        dx, dy = round(event.dx, 2), round(event.dy, 2)

        if start_x < finx <= start_x + CELL * 3 and start_y < finy <= start_y + CELL * 3:
            row, col = (finx - start_x) // CELL, (finy - start_y) // CELL

            if 0.012 < abs(dx) <= 0.02 and not bool(int(1 - dx)):
                self.rotate_tile(row + col * 3, 1, "x")

            elif 0.012 < abs(dx) <= 0.02 and bool(int(1 - dx)):
                self.rotate_tile(row + col * 3, -1, "x")

            elif 0.012 < abs(dy) <= 0.02 and not bool(int(1 - dy)):
                self.rotate_tile(row + col * 3, 1, "y")

            elif 0.012 < abs(dy) <= 0.02 and bool(int(1 - dy)):
                self.rotate_tile(row + col * 3, -1, "y")

    def draw(self):
        for i, color in enumerate(self.rubik[1][0]):
            x, y = self.front_tiles[i]
            pg.draw.rect(self.screen, color, (x, y, CELL, CELL))
            pg.draw.rect(self.screen, BG_COL, (x, y, CELL, CELL), 2)
        samples = [f for r in zip(*self.rubik[::2]) for f in r]
        samples[:2] = samples[:2][::-1]
        for j, f in enumerate(samples):
            j = 2 * j + 1
            for i, color in enumerate(f):
                fx = j % GRID * (SMALL_CELL * GRID)
                fy = j // GRID * (SMALL_CELL * GRID)

                cx, cy = i % GRID * SMALL_CELL, i // GRID * SMALL_CELL

                pg.draw.rect(self.screen, color, (WIDTH * 0.55 - fx + cx, HEIGHT * 0.85 - fy + cy, SMALL_CELL, SMALL_CELL))

                pg.draw.rect(self.screen, BG_COL, (WIDTH * 0.55 - fx + cx, HEIGHT * 0.85 - fy + cy, SMALL_CELL, SMALL_CELL), 1)
        for i, color in enumerate(self.rubik[1][1]):
            x, y = i % GRID * SMALL_CELL, i // GRID * SMALL_CELL
            pg.draw.rect(
                self.screen, color, (WIDTH * 0.55 - fx + x, HEIGHT * 0.85 - (fy - SMALL_CELL * GRID) + y, SMALL_CELL, SMALL_CELL)
            )
            pg.draw.rect(
                self.screen,
                BG_COL,
                (WIDTH * 0.55 - fx + x, HEIGHT * 0.85 - (fy - SMALL_CELL * GRID) + y, SMALL_CELL, SMALL_CELL),
                1,
            )

    def generate_live_scramble(self, n=2):
        # create 20 random moves but don't apply yet
        for _ in range(n):
            index = rn.randint(0, 8)
            direction = rn.choice((1, -1))
            axis = rn.choice(("x", "y", "z"))
            self.scramble_queue.append((index, direction, axis))

    def update(self):
        # call this every frame inside your main loop
        if not self.scramble_queue:
            self.is_scrambling = False
            return

        self.scramble_timer += 1
        # change speed here: 15 = fast scramble, 30 = slow cinematic
        if self.scramble_timer >= 15:
            self.scramble_timer = 0
            index, direction, axis = self.scramble_queue.pop(0)
            self.rotate_tile(index, direction, axis)  # your existing method

    @staticmethod
    def rotate_90(arr, dir):
        rotated_arr = []
        for c in range(GRID):
            rotated_arr += arr[c::GRID][::-1]
        arr[:] = rotated_arr[::dir]


class Game:
    def __init__(self):
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        self.clock = pg.time.Clock()
        self.running = True

        self.rubikcube = RubikCube(self.screen)

    def handle_events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                self.running = False
            self.rubikcube.touch_event(event)

    def draw(self):
        self.screen.fill(BG_COL)
        self.rubikcube.draw()

    def update(self):
        self.rubikcube.update()
        pg.display.flip()
        self.clock.tick(FPS)

    def start_running(self):
        while self.running:
            self.handle_events()
            self.draw()
            self.update()

        pg.quit()


if __name__ == "__main__":
    Game().start_running()
