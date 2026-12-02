import unittest
from unittest.mock import patch

import pygame

from tetris import COLS, ROWS, Game, TETROMINOES


class GameTests(unittest.TestCase):
    def setUp(self):
        self.choice = patch("tetris.random.choice", return_value=TETROMINOES["O"])
        self.choice.start()
        self.addCleanup(self.choice.stop)
        self.game = Game()

    def test_clockwise_rotation(self):
        self.game.shape = [[1, 0, 0], [1, 1, 1]]
        self.game.rotate()
        self.assertEqual(self.game.shape, [[1, 1], [1, 0], [1, 0]])

    def test_rotation_kicks_away_from_right_wall(self):
        self.game.shape = [[1], [1], [1], [1]]
        self.game.x = COLS - 1
        self.game.rotate()
        self.assertEqual(self.game.shape, [[1, 1, 1, 1]])
        self.assertEqual(self.game.x, COLS - 4)

    def test_rotation_kicks_around_locked_blocks(self):
        self.game.shape = [[1, 0, 0], [1, 1, 1]]
        self.game.x = 3
        self.game.grid[0][4] = (1, 1, 1)
        self.game.rotate()
        self.assertEqual(self.game.shape, [[1, 1], [1, 0], [1, 0]])
        self.assertEqual(self.game.x, 2)

    def test_blocked_rotation_leaves_piece_unchanged(self):
        self.game.shape = [[1, 1, 1, 1]]
        self.game.x = 3
        self.game.y = ROWS - 1
        self.game.rotate()
        self.assertEqual(self.game.shape, [[1, 1, 1, 1]])
        self.assertEqual((self.game.x, self.game.y), (3, ROWS - 1))

    def test_locked_blocks_can_prevent_every_rotation_kick(self):
        self.game.shape = [[1, 1, 1, 1]]
        self.game.x = 3
        self.game.grid[2] = [(1, 1, 1)] * COLS
        self.game.rotate()
        self.assertEqual(self.game.shape, [[1, 1, 1, 1]])
        self.assertEqual(self.game.x, 3)

    def test_drop_locks_on_existing_blocks(self):
        self.game.x = 3
        self.game.y = 5
        self.game.grid[7][3] = (1, 1, 1)
        self.game.drop()
        for y in (5, 6):
            for x in (3, 4):
                self.assertEqual(self.game.grid[y][x], TETROMINOES["O"][1])
        self.assertEqual(self.game.grid[7][3], (1, 1, 1))
        self.assertEqual(self.game.y, 0)

    def test_multiple_completed_rows_clear_and_shift(self):
        marker = (1, 1, 1)
        self.game.grid[ROWS - 3][0] = marker
        for y in (ROWS - 2, ROWS - 1):
            self.game.grid[y] = [marker] * COLS
            self.game.grid[y][4:6] = [None, None]
        self.game.x = 4
        self.game.y = ROWS - 2
        self.game.drop()
        self.assertEqual(len(self.game.grid), ROWS)
        self.assertEqual(self.game.grid[ROWS - 1][0], marker)
        self.assertTrue(all(cell is None for cell in self.game.grid[0]))
        self.assertTrue(all(cell is None for cell in self.game.grid[1]))
        self.assertFalse(self.game.game_over)

    def test_lines_clear_before_checking_next_spawn(self):
        marker = (1, 1, 1)
        for y in (0, 1):
            self.game.grid[y] = [marker] * COLS
            self.game.grid[y][4:6] = [None, None]
        self.game.grid[2][4] = marker
        self.game.x = 4
        self.game.y = 0
        self.game.drop()
        self.assertFalse(self.game.game_over)
        self.assertTrue(all(cell is None for cell in self.game.grid[0]))

    def test_blocked_spawn_ends_game_and_disables_controls(self):
        self.game.grid[0][4] = (1, 1, 1)
        self.game.spawn()
        self.assertTrue(self.game.game_over)
        before = (self.game.x, self.game.y, self.game.shape, [row[:] for row in self.game.grid])
        self.game.move(-1, 0)
        self.game.rotate()
        self.game.drop()
        self.assertEqual((self.game.x, self.game.y, self.game.shape, self.game.grid), before)

    def test_game_over_overlay_is_drawn(self):
        pygame.font.init()
        self.addCleanup(pygame.font.quit)
        screen = pygame.Surface((COLS * 30, ROWS * 30))
        self.game.game_over = True
        self.game.draw(screen)
        self.assertTrue(any(screen.get_at((x, y))[:3] == (255, 255, 255)
                            for x in range(60, 240) for y in range(275, 325)))


if __name__ == "__main__":
    unittest.main()
