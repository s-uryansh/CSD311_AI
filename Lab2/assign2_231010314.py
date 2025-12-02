import heapq
import math
from typing import List, Tuple, Set, Optional, Dict

class Assign2_AI:
    def __init__(self, grid: List[List[str]]):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0
        self.start = self.finder('S')
        self.end = self.finder('E')
        self.directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    def distHeuristic(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
        return math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)

    def finder(self, target: str) -> Tuple[int, int]:
        for i in range(self.rows):
            for j in range(self.cols):
                if self.grid[i][j] == target:
                    return (i, j)
        raise ValueError(f"{target} position not found in grid")

    def isValidPos(self, row: int, col: int) -> bool:
        return (
            0 <= row < self.rows and
            0 <= col < self.cols and
            self.grid[row][col] != 'X'
        )

    def pathReconstr(self, parent: Dict[Tuple[int, int], Optional[Tuple[int, int]]],
                     end_pos: Tuple[int, int]) -> List[Tuple[int, int]]:
        path = []
        current = end_pos
        while current is not None:
            path.append(current)
            current = parent[current]
        path.reverse()
        return path

    def makeProbGraph(self) -> Dict[Tuple[int, int], Dict[str, any]]:
        graph = {}
        for i in range(self.rows):
            for j in range(self.cols):
                if self.isValidPos(i, j):
                    pos = (i, j)
                    graph[pos] = {
                        'neighbors': [],
                        'distHeuristic': self.distHeuristic(pos, self.end),
                        'position': pos
                    }

        for pos in graph:
            row, col = pos
            for dr, dc in self.directions:
                neighbor = (row + dr, col + dc)
                if neighbor in graph:
                    graph[pos]['neighbors'].append(neighbor)

        return graph

    def fetchNeighbors(self, pos: Tuple[int, int]) -> List[Tuple[int, int]]:
        neighbors = []
        row, col = pos
        for dr, dc in self.directions:
            new_row, new_col = row + dr, col + dc
            if self.isValidPos(new_row, new_col):
                neighbors.append((new_row, new_col))
        return neighbors

    def greedySearch(self) -> Optional[List[Tuple[int, int]]]:
        print("\n>>> Running Greedy Best-First Search <<<\n")
        open_list = [(self.distHeuristic(self.start, self.end), self.start)]
        closed_set: Set[Tuple[int, int]] = set()
        parent: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {self.start: None}

        while open_list:
            current_h, current_pos = heapq.heappop(open_list)
            if current_pos in closed_set:
                continue
            closed_set.add(current_pos)
            print(f"[GREEDY] Visiting {current_pos} | h={current_h:.2f}")

            if current_pos == self.end:
                print(">>> Goal Found using Greedy <<<")
                return self.pathReconstr(parent, current_pos)

            for neighbor in self.fetchNeighbors(current_pos):
                if neighbor not in closed_set:
                    distHeuristic = self.distHeuristic(neighbor, self.end)
                    heapq.heappush(open_list, (distHeuristic, neighbor))
                    if neighbor not in parent:
                        parent[neighbor] = current_pos

        print("No path discovered (Greedy)")
        return None

    def searchAStar(self) -> Optional[List[Tuple[int, int]]]:
        print("\n>>> Running A* Search <<<\n")
        open_list = []
        closed_set: Set[Tuple[int, int]] = set()

        start_g = 0
        start_h = self.distHeuristic(self.start, self.end)
        start_f = start_g + start_h

        g_score: Dict[Tuple[int, int], float] = {self.start: start_g}
        h_score: Dict[Tuple[int, int], float] = {self.start: start_h}
        f_score: Dict[Tuple[int, int], float] = {self.start: start_f}

        heapq.heappush(open_list, (start_f, self.start))
        parent: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {self.start: None}

        print(f"Start: {self.start} | g={start_g:.1f}, h={start_h:.1f}, f={start_f:.1f}")

        while open_list:
            _, current_pos = heapq.heappop(open_list)
            if current_pos in closed_set:
                continue
            closed_set.add(current_pos)

            current_g = g_score[current_pos]
            current_h = h_score[current_pos]

            print(f"\n[A*] At {current_pos} | g={current_g:.1f}, h={current_h:.1f}, f={current_g+current_h:.1f}")

            if current_pos == self.end:
                print(">>> Goal Found using A* <<<")
                print(f"Total path cost: {current_g:.2f}")
                return self.pathReconstr(parent, current_pos)

            for neighbor in self.fetchNeighbors(current_pos):
                if neighbor in closed_set:
                    continue
                tentative_g = g_score[current_pos] + 1
                neighbor_h = self.distHeuristic(neighbor, self.end)
                tentative_f = tentative_g + neighbor_h

                print(f"  Neighbor {neighbor} | g={tentative_g:.1f}, h={neighbor_h:.1f}, f={tentative_f:.1f}")

                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    print(f"    -> Updating path for {neighbor}")
                    parent[neighbor] = current_pos
                    g_score[neighbor] = tentative_g
                    h_score[neighbor] = neighbor_h
                    f_score[neighbor] = tentative_f
                    heapq.heappush(open_list, (tentative_f, neighbor))

        print("No path discovered (A*)")
        return None

    def print_grid_with_path(self, path: List[Tuple[int, int]], title: str):
        print(f"\n### {title} ###")
        display_grid = [row[:] for row in self.grid]

        for i, pos in enumerate(path):
            row, col = pos
            if display_grid[row][col] not in ['S', 'E']:
                display_grid[row][col] = str(i)

        for row in display_grid:
            print(" ".join(f"{cell:^3}" if cell else " . " for cell in row))

        print(f"\nPath length = {len(path)}")
        print("Route: " + " → ".join([f"({r},{c})" for r, c in path]))

    def printLegend(self):
        print("\n--- Grid Legend ---")
        print("S  = Start")
        print("E  = End / Goal")
        print("X  = Wall / Blocked cell")
        print(".  = Empty cell")
        print("Numbers = Path steps (0 = Start step, higher numbers = later in path)")

def main():
    grid = [
        ['',     '',     'X',   'E'],
        ['',     'X',    '',    ''],
        ['X',    '',     '',    ''],
        ['S',    '',     '',    'X']
    ]

    pathfinder = Assign2_AI(grid)

    pathfinder.printLegend()

    print("\n--- Problem Grid ---")
    for row in grid:
        print(" ".join(f"{cell if cell else '.' :^3}" for cell in row))

    print(f"\nStart = {pathfinder.start}")
    print(f"End   = {pathfinder.end}")

    problem_graph = pathfinder.makeProbGraph()

    print("\n--- Greedy Search Run ---")
    greedy_path = pathfinder.greedySearch()
    if greedy_path:
        pathfinder.print_grid_with_path(greedy_path, "Greedy Path")

    print("\n--- A* Search Run ---")
    astar_path = pathfinder.searchAStar()
    if astar_path:
        pathfinder.print_grid_with_path(astar_path, "A* Path")

if __name__ == "__main__":
    main()
