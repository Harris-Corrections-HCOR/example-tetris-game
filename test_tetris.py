import unittest
from unittest.mock import patch

import pygame

from tetris import CELL_SIZE, COLS, FALL_INTERVAL, PANEL_WIDTH, ROWS, Game, TETROMINOES, main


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
        self.assertEqual(self.game.score, 300)
        self.assertEqual(self.game.lines_cleared, 2)

    def test_scoring_for_each_line_clear(self):
        for count, points in ((1, 100), (2, 300), (3, 500), (4, 800)):
            with self.subTest(count=count):
                game = Game()
                game.shape = [[1], [1], [1], [1]]
                game.x = 4
                game.y = ROWS - 4
                for y in range(ROWS - count, ROWS):
                    game.grid[y] = [(1, 1, 1)] * COLS
                    game.grid[y][4] = None
                game.drop()
                self.assertEqual(game.score, points)
                self.assertEqual(game.lines_cleared, count)

    def test_level_increases_every_ten_lines_after_scoring(self):
        self.game.lines_cleared = 9
        self.game.grid[ROWS - 1] = [(1, 1, 1)] * COLS
        self.game.grid[ROWS - 1][4:6] = [None, None]
        self.game.x = 4
        self.game.y = ROWS - 2
        self.game.drop()
        self.assertEqual((self.game.score, self.game.lines_cleared, self.game.level),
                         (100, 10, 2))
        self.assertLess(self.game.fall_interval, FALL_INTERVAL)
        self.game.grid[ROWS - 1] = [(1, 1, 1)] * COLS
        self.game.grid[ROWS - 1][4:6] = [None, None]
        self.game.x = 4
        self.game.y = ROWS - 2
        self.game.drop()
        self.assertEqual(self.game.score, 300)
        self.game.level = 12
        interval = self.game.fall_interval
        self.game.level = 13
        self.assertLess(self.game.fall_interval, interval)

    def test_next_piece_becomes_current_on_spawn(self):
        with patch("tetris.random.choice", side_effect=[TETROMINOES["I"],
                                                         TETROMINOES["T"],
                                                         TETROMINOES["L"]]):
            game = Game()
            self.assertEqual((game.shape, game.color), TETROMINOES["I"])
            self.assertEqual(game.next_piece, TETROMINOES["T"])
            game.hard_drop()
            self.assertEqual((game.shape, game.color), TETROMINOES["T"])
            self.assertEqual(game.next_piece, TETROMINOES["L"])

    def test_hard_drop_locks_at_ghost_position_on_stack(self):
        self.game.grid[ROWS - 1][4] = (1, 1, 1)
        self.game.x = 4
        offset = self.game.landing_offset()
        self.assertEqual(offset, ROWS - 3)
        self.assertEqual(self.game.y, 0)
        self.game.hard_drop()
        self.assertEqual(self.game.grid[offset][4], TETROMINOES["O"][1])
        self.assertEqual(self.game.grid[offset + 1][5], TETROMINOES["O"][1])
        self.assertEqual(self.game.y, 0)

    def test_hard_drop_locks_immediately_when_already_blocked(self):
        self.game.y = ROWS - 2
        self.game.hard_drop()
        self.assertEqual(self.game.grid[ROWS - 1][4], TETROMINOES["O"][1])
        self.assertEqual(self.game.y, 0)

    def test_hard_drop_does_nothing_after_game_over(self):
        self.game.game_over = True
        self.game.hard_drop()
        self.assertTrue(all(cell is None for row in self.game.grid for cell in row))
        self.assertEqual(self.game.y, 0)

    def test_draw_shows_ghost_and_next_piece(self):
        pygame.font.init()
        self.addCleanup(pygame.font.quit)
        screen = pygame.Surface((COLS * CELL_SIZE + PANEL_WIDTH, ROWS * CELL_SIZE))
        self.game.draw(screen)
        ghost_color = tuple(component // 3 for component in self.game.color)
        self.assertEqual(screen.get_at((4 * CELL_SIZE + 1, 18 * CELL_SIZE + 1))[:3],
                         ghost_color)
        self.assertEqual(screen.get_at((COLS * CELL_SIZE + PANEL_WIDTH // 2, 250))[:3],
                         self.game.next_piece[1])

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


class InputTests(unittest.TestCase):
    def run_game(self, events, make_game):
        with patch.dict("os.environ", {"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"}), \
             patch("tetris.Game", side_effect=make_game), \
             patch("tetris.pygame.event.get", side_effect=[events, [pygame.event.Event(pygame.QUIT)]]), \
             patch("tetris.pygame.time.Clock"):
            main()

    def test_restart_replaces_game_and_resets_state(self):
        games = []

        def make_game():
            game = Game()
            games.append(game)
            if len(games) == 1:
                game.game_over = True
                game.score = 500
                game.lines_cleared = 10
                game.level = 2
                game.grid[0][0] = (1, 1, 1)
            return game

        self.run_game([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r)], make_game)
        self.assertEqual(len(games), 2)
        self.assertEqual((games[1].score, games[1].lines_cleared, games[1].level), (0, 0, 1))
        self.assertFalse(games[1].game_over)
        self.assertTrue(all(cell is None for row in games[1].grid for cell in row))

    def test_space_repeat_does_not_drop_new_piece_until_released(self):
        games = []

        def make_game():
            game = Game()
            games.append(game)
            return game

        events = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE),
                  pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE),
                  pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
                  pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)]
        with patch("tetris.random.choice", return_value=TETROMINOES["O"]):
            self.run_game(events, make_game)
        self.assertEqual(sum(cell is not None for row in games[0].grid for cell in row), 8)


if __name__ == "__main__":
    unittest.main()
