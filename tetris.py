"""Minimal falling-block game with rotation, locking, and line clearing."""

import random

import pygame


COLS = 10
ROWS = 20
CELL_SIZE = 30
FALL_INTERVAL = 500
BACKGROUND = (20, 20, 25)
GRID_COLOR = (45, 45, 50)

TETROMINOES = {
    "I": ([[1, 1, 1, 1]], (0, 240, 240)),
    "O": ([[1, 1], [1, 1]], (240, 240, 0)),
    "T": ([[0, 1, 0], [1, 1, 1]], (160, 0, 240)),
    "S": ([[0, 1, 1], [1, 1, 0]], (0, 240, 0)),
    "Z": ([[1, 1, 0], [0, 1, 1]], (240, 0, 0)),
    "J": ([[1, 0, 0], [1, 1, 1]], (0, 80, 240)),
    "L": ([[0, 0, 1], [1, 1, 1]], (240, 160, 0)),
}


class Game:
    def __init__(self):
        self.grid = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.game_over = False
        self.spawn()

    def spawn(self):
        self.shape, self.color = random.choice(list(TETROMINOES.values()))
        self.x = (COLS - len(self.shape[0])) // 2
        self.y = 0
        self.game_over = not self.can_move(0, 0)

    def can_move(self, dx, dy, shape=None):
        if shape is None:
            shape = self.shape
        for row, cells in enumerate(shape):
            for col, occupied in enumerate(cells):
                if occupied:
                    x = self.x + col + dx
                    y = self.y + row + dy
                    if not (0 <= x < COLS and 0 <= y < ROWS):
                        return False
                    if self.grid[y][x] is not None:
                        return False
        return True

    def move(self, dx, dy):
        if not self.game_over and self.can_move(dx, dy):
            self.x += dx
            self.y += dy
            return True
        return False

    def rotate(self):
        if self.game_over:
            return
        rotated = [list(row) for row in zip(*self.shape[::-1])]
        for dx in (0, -1, 1, -2, 2, -3, 3):
            if self.can_move(dx, 0, rotated):
                self.shape = rotated
                self.x += dx
                return

    def drop(self):
        if self.game_over or self.move(0, 1):
            return
        for row, cells in enumerate(self.shape):
            for col, occupied in enumerate(cells):
                if occupied:
                    self.grid[self.y + row][self.x + col] = self.color
        remaining = [row for row in self.grid if any(cell is None for cell in row)]
        self.grid = [[None for _ in range(COLS)] for _ in range(ROWS - len(remaining))] + remaining
        self.spawn()

    def draw(self, screen):
        screen.fill(BACKGROUND)
        for y, row in enumerate(self.grid):
            for x, color in enumerate(row):
                if color is not None:
                    pygame.draw.rect(
                        screen, color,
                        (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE),
                    )
        if not self.game_over:
            for row, cells in enumerate(self.shape):
                for col, occupied in enumerate(cells):
                    if occupied:
                        pygame.draw.rect(
                            screen, self.color,
                            ((self.x + col) * CELL_SIZE,
                             (self.y + row) * CELL_SIZE, CELL_SIZE, CELL_SIZE),
                        )
        for x in range(COLS + 1):
            pygame.draw.line(screen, GRID_COLOR, (x * CELL_SIZE, 0),
                             (x * CELL_SIZE, ROWS * CELL_SIZE))
        for y in range(ROWS + 1):
            pygame.draw.line(screen, GRID_COLOR, (0, y * CELL_SIZE),
                             (COLS * CELL_SIZE, y * CELL_SIZE))
        if self.game_over:
            text = pygame.font.Font(None, 48).render("Game Over", True, (255, 255, 255))
            screen.blit(text, text.get_rect(center=screen.get_rect().center))


def main():
    pygame.init()
    try:
        screen = pygame.display.set_mode((COLS * CELL_SIZE, ROWS * CELL_SIZE))
        pygame.display.set_caption("Tetris")
        pygame.key.set_repeat(200, 80)
        clock = pygame.time.Clock()
        game = Game()
        last_fall = pygame.time.get_ticks()
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        game.move(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        game.move(1, 0)
                    elif event.key == pygame.K_DOWN:
                        game.drop()
                        last_fall = pygame.time.get_ticks()
                    elif event.key == pygame.K_UP:
                        game.rotate()
            if not running:
                break
            now = pygame.time.get_ticks()
            if now - last_fall >= FALL_INTERVAL:
                game.drop()
                last_fall = now
            if game.game_over:
                pygame.display.set_caption("Tetris - Game over (close window to exit)")
            game.draw(screen)
            pygame.display.flip()
            clock.tick(60)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
