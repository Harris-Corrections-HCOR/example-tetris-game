"""Falling-block game with scoring, previews, and keyboard controls."""

import random

import pygame


COLS = 10
ROWS = 20
CELL_SIZE = 30
FALL_INTERVAL = 500
PANEL_WIDTH = 180
LINE_SCORES = (0, 100, 300, 500, 800)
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
        self.score = 0
        self.lines_cleared = 0
        self.level = 1
        self.next_piece = random.choice(list(TETROMINOES.values()))
        self.spawn()

    def spawn(self):
        self.shape, self.color = self.next_piece
        self.next_piece = random.choice(list(TETROMINOES.values()))
        self.x = (COLS - len(self.shape[0])) // 2
        self.y = 0
        self.game_over = not self.can_move(0, 0)

    @property
    def fall_interval(self):
        return max(50, int(FALL_INTERVAL * 0.8 ** (self.level - 1)))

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
        cleared = ROWS - len(remaining)
        self.score += LINE_SCORES[cleared] * self.level
        self.lines_cleared += cleared
        self.level = self.lines_cleared // 10 + 1
        self.grid = [[None for _ in range(COLS)] for _ in range(ROWS - len(remaining))] + remaining
        self.spawn()

    def landing_offset(self):
        offset = 0
        while self.can_move(0, offset + 1):
            offset += 1
        return offset

    def hard_drop(self):
        if self.game_over:
            return
        self.y += self.landing_offset()
        self.drop()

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
            ghost_y = self.y + self.landing_offset()
            ghost_color = tuple(component // 3 for component in self.color)
            for row, cells in enumerate(self.shape):
                for col, occupied in enumerate(cells):
                    if occupied:
                        pygame.draw.rect(
                            screen, ghost_color,
                            ((self.x + col) * CELL_SIZE,
                             (ghost_y + row) * CELL_SIZE, CELL_SIZE, CELL_SIZE), 2,
                        )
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
        font = pygame.font.Font(None, 28)
        panel_x = COLS * CELL_SIZE + 15
        for y, label in ((25, f"Score: {self.score}"),
                         (65, f"Level: {self.level}"),
                         (105, f"Lines: {self.lines_cleared}"),
                         (165, "Next Piece")):
            screen.blit(font.render(label, True, (255, 255, 255)), (panel_x, y))
        preview = pygame.Rect(panel_x, 200, PANEL_WIDTH - 30, 100)
        pygame.draw.rect(screen, GRID_COLOR, preview, 2)
        shape, color = self.next_piece
        origin_x = preview.centerx - len(shape[0]) * CELL_SIZE // 2
        origin_y = preview.centery - len(shape) * CELL_SIZE // 2
        for row, cells in enumerate(shape):
            for col, occupied in enumerate(cells):
                if occupied:
                    pygame.draw.rect(screen, color,
                                     (origin_x + col * CELL_SIZE, origin_y + row * CELL_SIZE,
                                      CELL_SIZE, CELL_SIZE))
        if self.game_over:
            text = pygame.font.Font(None, 48).render("Game Over", True, (255, 255, 255))
            center_x = COLS * CELL_SIZE // 2
            screen.blit(text, text.get_rect(center=(center_x, ROWS * CELL_SIZE // 2)))
            restart = font.render("Press R to restart", True, (255, 255, 255))
            screen.blit(restart, restart.get_rect(center=(center_x, ROWS * CELL_SIZE // 2 + 35)))


def main():
    pygame.init()
    try:
        screen = pygame.display.set_mode((COLS * CELL_SIZE + PANEL_WIDTH, ROWS * CELL_SIZE))
        pygame.display.set_caption("Tetris")
        pygame.key.set_repeat(200, 80)
        clock = pygame.time.Clock()
        game = Game()
        last_fall = pygame.time.get_ticks()
        running = True
        hard_drop_pressed = False
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
                    hard_drop_pressed = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r and game.game_over:
                        game = Game()
                        last_fall = pygame.time.get_ticks()
                        pygame.display.set_caption("Tetris")
                    elif event.key == pygame.K_SPACE and not hard_drop_pressed:
                        hard_drop_pressed = True
                        game.hard_drop()
                        last_fall = pygame.time.get_ticks()
                    elif event.key == pygame.K_LEFT:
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
            if now - last_fall >= game.fall_interval:
                game.drop()
                last_fall = now
            if game.game_over:
                pygame.display.set_caption("Tetris - Game over (press R to restart)")
            game.draw(screen)
            pygame.display.flip()
            clock.tick(60)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
