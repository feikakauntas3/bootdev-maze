import unittest
from unittest.mock import patch

from main import Cell, Maze


class FakeWindow:
    def __init__(self):
        self.lines = []
        self.redraws = 0

    def draw_line(self, line, fill_color):
        self.lines.append((line, fill_color))

    def redraw(self):
        self.redraws += 1


class Tests(unittest.TestCase):
    def test_maze_create_cells(self):
        num_cols = 12
        num_rows = 10
        m1 = Maze(0, 0, num_rows, num_cols, 10, 10)
        self.assertEqual(
            len(m1._Maze__cells),
            num_cols,
        )
        self.assertEqual(
            len(m1._Maze__cells[0]),
            num_rows,
        )

    def test_maze_cells_are_cells(self):
        m1 = Maze(0, 0, 10, 12, 10, 10)
        for column in m1._Maze__cells:
            for cell in column:
                self.assertIsInstance(cell, Cell)

    def test_maze_different_dimensions(self):
        for num_rows, num_cols in [(1, 1), (5, 3), (20, 7), (4, 15)]:
            m = Maze(0, 0, num_rows, num_cols, 10, 10)
            self.assertEqual(len(m._Maze__cells), num_cols)
            for column in m._Maze__cells:
                self.assertEqual(len(column), num_rows)
                for cell in column:
                    self.assertIsInstance(cell, Cell)

    def test_maze_custom_position_and_cell_size(self):
        m = Maze(25, 50, 3, 4, 20, 30)
        self.assertEqual(len(m._Maze__cells), 4)
        for column in m._Maze__cells:
            self.assertEqual(len(column), 3)
            for cell in column:
                self.assertIsInstance(cell, Cell)

    def test_cell_default_walls(self):
        cell = Cell()
        self.assertTrue(cell.has_left_wall)
        self.assertTrue(cell.has_right_wall)
        self.assertTrue(cell.has_top_wall)
        self.assertTrue(cell.has_bottom_wall)

    def test_cell_draw_all_walls(self):
        win = FakeWindow()
        cell = Cell(win)
        cell.draw(0, 0, 10, 20)
        colors = [color for _, color in win.lines]
        self.assertEqual(colors, ["blue", "red", "green", "white"])

    def test_cell_draw_removed_walls_are_black(self):
        win = FakeWindow()
        cell = Cell(win)
        cell.has_left_wall = False
        cell.has_right_wall = False
        cell.has_top_wall = False
        cell.has_bottom_wall = False
        cell.draw(0, 0, 10, 20)
        colors = [color for _, color in win.lines]
        self.assertEqual(colors, ["black", "black", "black", "black"])

    def test_cell_draw_single_removed_wall(self):
        win = FakeWindow()
        cell = Cell(win)
        cell.has_top_wall = False
        cell.draw(0, 0, 10, 20)
        colors = [color for _, color in win.lines]
        self.assertEqual(colors, ["blue", "red", "green", "black"])

    def test_maze_opens_entrance_and_exit(self):
        for num_rows, num_cols in [(1, 1), (3, 5), (5, 3), (10, 12)]:
            m = Maze(0, 0, num_rows, num_cols, 10, 10)
            entrance = m._Maze__cells[0][0]
            exit_cell = m._Maze__cells[-1][-1]
            self.assertFalse(entrance.has_top_wall)
            self.assertFalse(exit_cell.has_bottom_wall)
            for col in range(num_cols):
                for row in range(num_rows):
                    cell = m._Maze__cells[col][row]
                    if col == 0:
                        self.assertTrue(cell.has_left_wall)
                    if col == num_cols - 1:
                        self.assertTrue(cell.has_right_wall)
                    if row == 0 and not (col == 0):
                        self.assertTrue(cell.has_top_wall)
                    if row == num_rows - 1 and not (
                        col == num_cols - 1 and row == num_rows - 1
                    ):
                        self.assertTrue(cell.has_bottom_wall)

    def test_entrance_and_exit_are_redrawn(self):
        win = FakeWindow()
        with patch("main.time.sleep"):
            m = Maze(0, 0, 3, 5, 10, 10, win)
        self.assertGreaterEqual(win.redraws, 3 * 5 + 2)
        self.assertGreaterEqual(len(win.lines), (3 * 5 + 2) * 4)
        self.assertIn("black", [color for _, color in win.lines])
        entrance = m._Maze__cells[0][0]
        exit_cell = m._Maze__cells[-1][-1]
        redraws = win.redraws
        lines = len(win.lines)
        with patch("main.time.sleep"):
            m._Maze__break_entrance_and_exit()
        self.assertEqual(win.redraws, redraws + 2)
        self.assertEqual(len(win.lines), lines + 8)
        self.assertIs(m._Maze__cells[0][0], entrance)
        self.assertIs(m._Maze__cells[-1][-1], exit_cell)
        self.assertFalse(entrance.has_top_wall)
        self.assertFalse(exit_cell.has_bottom_wall)

    def test_maze_generation_connects_all_cells(self):
        for num_rows, num_cols in [(1, 1), (3, 5), (5, 3), (8, 8)]:
            m = Maze(0, 0, num_rows, num_cols, 10, 10, seed=42)
            cells = m._Maze__cells
            seen = {(0, 0)}
            stack = [(0, 0)]
            while stack:
                col, row = stack.pop()
                cell = cells[col][row]
                neighbors = []
                if col > 0 and not cell.has_left_wall:
                    neighbors.append((col - 1, row))
                if col < num_cols - 1 and not cell.has_right_wall:
                    neighbors.append((col + 1, row))
                if row > 0 and not cell.has_top_wall:
                    neighbors.append((col, row - 1))
                if row < num_rows - 1 and not cell.has_bottom_wall:
                    neighbors.append((col, row + 1))
                for neighbor in neighbors:
                    if neighbor not in seen:
                        seen.add(neighbor)
                        stack.append(neighbor)
            self.assertEqual(len(seen), num_rows * num_cols)

    def test_maze_generation_is_perfect(self):
        for num_rows, num_cols in [(2, 2), (3, 5), (6, 4)]:
            m = Maze(0, 0, num_rows, num_cols, 10, 10, seed=7)
            cells = m._Maze__cells
            open_edges = 0
            for col in range(num_cols):
                for row in range(num_rows):
                    cell = cells[col][row]
                    if col < num_cols - 1 and not cell.has_right_wall:
                        open_edges += 1
                    if row < num_rows - 1 and not cell.has_bottom_wall:
                        open_edges += 1
            self.assertEqual(open_edges, num_rows * num_cols - 1)

    def test_maze_shared_walls_are_consistent(self):
        m = Maze(0, 0, 5, 6, 10, 10, seed=3)
        cells = m._Maze__cells
        for col in range(6):
            for row in range(5):
                cell = cells[col][row]
                if col < 5:
                    self.assertEqual(
                        cell.has_right_wall,
                        cells[col + 1][row].has_left_wall,
                    )
                if row < 4:
                    self.assertEqual(
                        cell.has_bottom_wall,
                        cells[col][row + 1].has_top_wall,
                    )

    def test_maze_seed_reproducible(self):
        m1 = Maze(0, 0, 5, 6, 10, 10, seed=123)
        m2 = Maze(0, 0, 5, 6, 10, 10, seed=123)
        for col in range(6):
            for row in range(5):
                c1 = m1._Maze__cells[col][row]
                c2 = m2._Maze__cells[col][row]
                self.assertEqual(
                    (
                        c1.has_left_wall,
                        c1.has_right_wall,
                        c1.has_top_wall,
                        c1.has_bottom_wall,
                    ),
                    (
                        c2.has_left_wall,
                        c2.has_right_wall,
                        c2.has_top_wall,
                        c2.has_bottom_wall,
                    ),
                )

    def test_maze_different_seeds_differ(self):
        m1 = Maze(0, 0, 5, 6, 10, 10, seed=1)
        m2 = Maze(0, 0, 5, 6, 10, 10, seed=2)
        walls1 = [
            (
                cell.has_left_wall,
                cell.has_right_wall,
                cell.has_top_wall,
                cell.has_bottom_wall,
            )
            for column in m1._Maze__cells
            for cell in column
        ]
        walls2 = [
            (
                cell.has_left_wall,
                cell.has_right_wall,
                cell.has_top_wall,
                cell.has_bottom_wall,
            )
            for column in m2._Maze__cells
            for cell in column
        ]
        self.assertNotEqual(walls1, walls2)

    def test_cells_visited_reset_after_generation(self):
        m = Maze(0, 0, 5, 6, 10, 10, seed=99)
        for column in m._Maze__cells:
            for cell in column:
                self.assertFalse(cell.visited)

    def test_reset_cells_visited_resets_all_cells(self):
        for num_rows, num_cols in [(1, 1), (3, 5), (5, 3), (10, 12)]:
            m = Maze(0, 0, num_rows, num_cols, 10, 10, seed=11)
            for column in m._Maze__cells:
                for cell in column:
                    cell.visited = True
            m._Maze__reset_cells_visited()
            for column in m._Maze__cells:
                for cell in column:
                    self.assertFalse(cell.visited)

    def test_reset_cells_visited_only_clears_visited(self):
        m = Maze(0, 0, 3, 4, 10, 10, seed=5)
        walls_before = [
            (
                cell.has_left_wall,
                cell.has_right_wall,
                cell.has_top_wall,
                cell.has_bottom_wall,
            )
            for column in m._Maze__cells
            for cell in column
        ]
        for column in m._Maze__cells:
            for cell in column:
                cell.visited = True
        m._Maze__reset_cells_visited()
        for column in m._Maze__cells:
            for cell in column:
                self.assertFalse(cell.visited)
        walls_after = [
            (
                cell.has_left_wall,
                cell.has_right_wall,
                cell.has_top_wall,
                cell.has_bottom_wall,
            )
            for column in m._Maze__cells
            for cell in column
        ]
        self.assertEqual(walls_before, walls_after)

    def test_solve_finds_path_in_generated_mazes(self):
        for num_rows, num_cols in [(1, 1), (3, 5), (5, 3), (10, 12)]:
            for seed in [1, 7, 42]:
                m = Maze(0, 0, num_rows, num_cols, 10, 10, seed=seed)
                self.assertTrue(m.solve())

    def test_solve_is_repeatable(self):
        m = Maze(0, 0, 5, 6, 10, 10, seed=13)
        self.assertTrue(m.solve())
        self.assertTrue(m.solve())

    def test_solve_marks_entrance_and_exit_visited(self):
        m = Maze(0, 0, 5, 6, 10, 10, seed=13)
        entrance = m._Maze__cells[0][0]
        exit_cell = m._Maze__cells[-1][-1]
        self.assertFalse(entrance.visited)
        self.assertFalse(exit_cell.visited)
        self.assertTrue(m.solve())
        self.assertTrue(entrance.visited)
        self.assertTrue(exit_cell.visited)

    def test_solve_returns_false_when_path_is_blocked(self):
        m = Maze(0, 0, 2, 2, 10, 10, seed=1)
        for column in m._Maze__cells:
            for cell in column:
                cell.has_left_wall = True
                cell.has_right_wall = True
                cell.has_top_wall = True
                cell.has_bottom_wall = True
        self.assertFalse(m.solve())

    def test_solve_draws_moves_and_backtracks(self):
        win = FakeWindow()
        with patch("main.time.sleep"):
            m = Maze(0, 0, 2, 2, 10, 10, win, seed=1)
        cells = m._Maze__cells
        for column in cells:
            for cell in column:
                cell.has_left_wall = True
                cell.has_right_wall = True
                cell.has_top_wall = True
                cell.has_bottom_wall = True
        cells[0][0].has_right_wall = False
        cells[1][0].has_left_wall = False
        cells[0][0].has_bottom_wall = False
        cells[0][1].has_top_wall = False
        cells[0][1].has_right_wall = False
        cells[1][1].has_left_wall = False
        win.lines.clear()
        with patch("main.time.sleep"):
            self.assertTrue(m.solve())
        colors = [color for _, color in win.lines]
        self.assertEqual(colors, ["red", "gray", "red", "red"])

    def test_solve_works_without_window(self):
        m = Maze(0, 0, 4, 4, 10, 10, seed=21)
        self.assertTrue(m.solve())


if __name__ == "__main__":
    unittest.main()
