"""Connected Region Size Analyzer - Case Study 122.

Finds connected groups of 1s in a rectangular binary grid using BFS.
Input: rectangular binary grid (list of lists of 0/1)
Output: number of regions and region sizes in descending order.

Adjacency:
  diagonal=False -> 4-connectivity (up, down, left, right)
  diagonal=True  -> 8-connectivity (also includes diagonals)
"""

from collections import deque
import argparse
import sys


N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def validate(grid):
    """Check that the grid is rectangular and contains only 0s and 1s."""
    if not isinstance(grid, (list, tuple)):
        raise ValueError("grid must be a list of rows")

    if len(grid) == 0:
        return 0, 0

    cols = len(grid[0])

    for r, row in enumerate(grid):
        if len(row) != cols:
            raise ValueError(
                f"row {r} has length {len(row)}, expected {cols}"
            )

        for c, value in enumerate(row):
            if value not in (0, 1) or isinstance(value, str):
                raise ValueError(
                    f"cell ({r},{c}) = {value!r}; only 0 or 1 allowed"
                )

    return len(grid), cols


def regions_bfs(grid, diagonal=False):
    """Find all connected regions of 1s using Breadth-First Search."""
    rows, cols = validate(grid)
    neighbours = N8 if diagonal else N4

    visited = [[False] * cols for _ in range(rows)]
    region_sizes = []

    for r in range(rows):
        for c in range(cols):

            # Start BFS when an unvisited cell containing 1 is found.
            if grid[r][c] == 1 and not visited[r][c]:
                queue = deque([(r, c)])
                visited[r][c] = True
                region_size = 0

                while queue:
                    current_r, current_c = queue.popleft()
                    region_size += 1

                    # Check all allowed neighbouring cells.
                    for dr, dc in neighbours:
                        nr = current_r + dr
                        nc = current_c + dc

                        if (
                            0 <= nr < rows
                            and 0 <= nc < cols
                            and grid[nr][nc] == 1
                            and not visited[nr][nc]
                        ):
                            visited[nr][nc] = True
                            queue.append((nr, nc))

                region_sizes.append(region_size)

    region_sizes.sort(reverse=True)
    return len(region_sizes), region_sizes


def parse_grid(text):
    """Read a grid from text.

    Format:
        R C
        row 1
        row 2
        ...
        row R

    Spaces between cell values are optional.
    Blank lines and lines starting with # are ignored.
    """
    lines = [line.strip() for line in text.splitlines()]
    lines = [
        line for line in lines
        if line and not line.startswith("#")
    ]

    if not lines:
        raise ValueError("input is empty: expected a header line 'R C'")

    header = lines[0].split()

    if len(header) != 2 or not all(value.isdigit() for value in header):
        raise ValueError(
            f"header must be two non-negative integers 'R C', got {lines[0]!r}"
        )

    rows, cols = map(int, header)
    row_lines = lines[1:]

    if len(row_lines) != rows:
        raise ValueError(
            f"header says {rows} rows but {len(row_lines)} row lines were given"
        )

    grid = []

    for r, line in enumerate(row_lines):
        tokens = (
            line.split()
            if any(char.isspace() for char in line)
            else list(line)
        )

        if any(token not in ("0", "1") for token in tokens):
            raise ValueError(f"row {r}: only 0 or 1 values are allowed")

        if len(tokens) != cols:
            raise ValueError(
                f"row {r} has {len(tokens)} cells, header says {cols}"
            )

        grid.append([int(token) for token in tokens])

    return grid


def format_report(grid, diagonal, count, sizes):
    """Create the final result report."""
    rows = len(grid)
    cols = len(grid[0]) if grid else 0
    marked_cells = sum(sum(row) for row in grid)
    adjacency = "8-connectivity" if diagonal else "4-connectivity"

    lines = [
        f"Grid: {rows} x {cols}   marked cells: {marked_cells}   "
        f"adjacency: {adjacency}   method: BFS",
        f"Number of regions : {count}",
        f"Largest region    : {sizes[0] if sizes else 0}",
    ]

    shown_sizes = sizes if len(sizes) <= 30 else sizes[:30]
    size_text = " ".join(map(str, shown_sizes)) if shown_sizes else "-"

    if len(sizes) > 30:
        size_text += f" ... (+{len(sizes) - 30} more)"

    lines.append("Region sizes (descending): " + size_text)
    return "\n".join(lines)


DEMO_GRID = [
    [1, 1, 0, 0, 1],
    [0, 1, 0, 1, 0],
    [0, 0, 1, 0, 0],
    [1, 0, 0, 0, 1],
    [1, 1, 0, 1, 1],
]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "Connected Region Size Analyzer. Finds connected groups of "
            "1s in a binary grid using BFS."
        )
    )

    parser.add_argument(
        "file",
        nargs="?",
        help="grid file ('-' = read standard input); omit to run the demo",
    )
    parser.add_argument(
        "--diagonal",
        action="store_true",
        help="use 8-connectivity (default is 4-connectivity)",
    )

    args = parser.parse_args(argv)

    try:
        if args.file is None:
            grid = DEMO_GRID
            print("(no file given: running the built-in 5x5 demo grid)")
        else:
            input_text = (
                sys.stdin.read()
                if args.file == "-"
                else open(args.file, encoding="utf-8").read()
            )
            grid = parse_grid(input_text)

    except (OSError, ValueError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2

    count, sizes = regions_bfs(grid, args.diagonal)
    print(format_report(grid, args.diagonal, count, sizes))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
