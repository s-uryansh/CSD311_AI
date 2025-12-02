from collections import deque
import copy

class AI_Assign_1:
# Initial state (R = Red, G = Green)
    def __init__(self):
        self.grid_size = 4 
        self.colors = ['R', 'G']  

        self.initial_state = self.initialState() 

        self.graph = {} 
        self.adjacency_matrix = []
# 4x4 grid with (2,3) colored Red
    def initialState(self):
#  Empty 4x4 grid
        state = [[None for _ in range(4)] for _ in range(4)]  
# Initial state as defined in question
        state[1][2] = 'R'  
        return state

# 2D grid to string for hashing and storage
    def stateToString(self, state):
        result = "" 
        for row in state:
            for cell in row:
                result += str(cell) if cell else "."
        return result

# String back to 2D grid
    def stringToState(self, state_str):
        state = [[None for _ in range(4)] for _ in range(4)]
        idx = 0
        for i in range(4):
            for j in range(4):
                if state_str[idx] != '.' and state_str[idx] != 'N':
                    state[i][j] = state_str[idx]
                idx += 1
        return state
    
# Fetch all the valid neighbors of a cell
    def fetchNeighbors(self, row, col):
        neighbors = [] 
        directions = [(0,1), (0,-1), (1,0), (-1,0)]
        for dr, dc in directions:
            nr, nc = row + dr, col + dc 
            if 0 <= nr < 4 and 0 <= nc < 4:
                neighbors.append((nr, nc))
        return neighbors
# Fetch all the colored positions in the grid
    def fetchColoredPos(self, state):
        colored = []
        for i in range(4):
            for j in range(4):
                if state[i][j] is not None:
                    colored.append((i, j))
        return colored

# Get valid next positions to color
    def fetchValidNextPos(self, state):
        colored = self.fetchColoredPos(state)
        valid_positions = set()
        
        for row, col in colored:
            neighbors = self.fetchNeighbors(row, col)
            for nr, nc in neighbors:
                if state[nr][nc] is None:
                    valid_positions.add((nr, nc))
        
        return list(valid_positions)

# Check if coloring a position with given color violates adjacency constraint
    def isValidColoring(self, state, row, col, color):
        neighbors = self.fetchNeighbors(row, col)
        for nr, nc in neighbors:
            if state[nr][nc] == color:
                return False
        return True

# Check if the state is goal state (all cells colored)
    def isGoalState(self, state):
        for i in range(4):
            for j in range(4):
                if state[i][j] is None:
                    return False
        return True
# Gen all valid successor states
    def genSuccessors(self, state):
        successors = []
        valid_positions = self.fetchValidNextPos(state)
        
        for row, col in valid_positions:
            for color in self.colors:
                if self.isValidColoring(state, row, col, color):
                    new_state = copy.deepcopy(state)
                    new_state[row][col] = color
                    successors.append(new_state)
        
        return successors


# Problem Graph building
    def buildProblemGraph(self):
        visited = set()
        queue = deque([self.initial_state])
        visited.add(self.stateToString(self.initial_state))
        self.graph = {}
        
        while queue:
            current_state = queue.popleft()
            current_key = self.stateToString(current_state)
            self.graph[current_key] = [] 
            
            successors = self.genSuccessors(current_state)
            for successor in successors:
                successor_key = self.stateToString(successor)
                self.graph[current_key].append(successor_key) 
                
                if successor_key not in visited:
                    visited.add(successor_key)
                    queue.append(successor)
        
        return self.graph

# Adjacency Matrix building
    def buildAdjacencyMatrix(self):
        if not self.graph:
            self.buildProblemGraph()
        
        states = list(self.graph.keys())
        n = len(states)
        self.adjacency_matrix = [[0 for _ in range(n)] for _ in range(n)]
        
        state_to_index = {state: i for i, state in enumerate(states)}
        
        for i, state in enumerate(states):
            for successor in self.graph[state]:
                j = state_to_index[successor]
                self.adjacency_matrix[i][j] = 1 
        
        return self.adjacency_matrix, states

# DFS implementation (Depth-First Search)
    def dfs(self):
        if not self.graph:
            self.buildProblemGraph()
        
        start_state = self.stateToString(self.initial_state)
        visited = set()
        
        def recursiveDFS(state_key, path):
            if state_key in visited:  # Cycle detection
                return False, []
            
            visited.add(state_key)
            path.append(state_key)
            
            state = self.stringToState(state_key) 
            if self.isGoalState(state):
                return True, path.copy()
            
            for successor in self.graph.get(state_key, []):
                found, result_path = recursiveDFS(successor, path)
                if found:
                    return True, result_path
            
            path.pop() 
            return False, []
        
        found, solution_path = recursiveDFS(start_state, [])
        return solution_path if found else []
    
# BFS implementation (Breadth-First Search)  
    def bfs(self):
        if not self.graph:
            self.buildProblemGraph()
        
        start_state = self.stateToString(self.initial_state)
        queue = deque([(start_state, [start_state])]) 
        visited = {start_state}
        
        while queue:
            current_state, path = queue.popleft()
            
            state = self.stringToState(current_state) 
            if self.isGoalState(state):
                return path
            
            for successor in self.graph.get(current_state, []):
                if successor not in visited:
                    visited.add(successor)
                    new_path = path + [successor]
                    queue.append((successor, new_path))
        
        return []

# Depth Limited Search implementation  
    def depthLimitedSearch(self, depth_limit):
        if not self.graph:
            self.buildProblemGraph()
        
        start_state = self.stateToString(self.initial_state)
        # Helper function for recursive DLS
        def recursiveDLS(state_key, path, depth):
            if depth > depth_limit:
                return False, [], "cutoff"
            
            state = self.stringToState(state_key)
            if self.isGoalState(state):
                return True, path + [state_key], "found"
            
            cutoff_occurred = False
            
            for successor in self.graph.get(state_key, []):
                if successor not in path:
                    found, result_path, result = recursiveDLS(successor, path + [state_key], depth + 1)
                    if found:
                        return True, result_path, "found"
                    elif result == "cutoff":
                        cutoff_occurred = True
            
            return False, [], "cutoff" if cutoff_occurred else "failure"
        
        found, solution_path, result = recursiveDLS(start_state, [], 0)
        return solution_path if found else []

# Iterative Deepening Search implementation
    def iterativeDeepning(self, initial_depth=3, increment=2, max_depth=7):
        depth = initial_depth  # Current depth limit
        while depth <= max_depth:
            result = self.depthLimitedSearch(depth)
            if result:
                return result
            depth += increment 
        return []
   
# Print state in readable format
    def display(self, state_str):
        state = self.stringToState(state_str)
        for row in state:
            print([cell if cell else '.' for cell in row])

def main():
    problem = AI_Assign_1()
    
    print("Starting state:")
    problem.display(problem.stateToString(problem.initial_state))
    
# Q1. Problem graph
    problem.buildProblemGraph()
    print(f"Constructed problem graph with {len(problem.graph)} states")

# Q2. Adjacency matrix
    adj_matrix, states = problem.buildAdjacencyMatrix()
    print(f"Adjacency matrix dimensions: {len(states)}x{len(states)}")

# Q3. DFS
    dfs_solution = problem.dfs()
    print(f"DFS: {'Solution found' if dfs_solution else 'No solution'} - Length: {len(dfs_solution)}")

# Q4. BFS
    bfs_solution = problem.bfs()
    print(f"BFS: {'Solution found' if bfs_solution else 'No solution'} - Length: {len(bfs_solution)}")

# Q5. Depth Limited Search with limit 3
    dls_solution = problem.depthLimitedSearch(3)
    print(f"DLS (limit=3): {'Solution found' if dls_solution else 'No solution'} - Length: {len(dls_solution)}")

# Q6. Iterative Deepening starting at depth 3, increment 2
    iddfs_solution = problem.iterativeDeepning(3, 2)
    print(f"IDDFS: {'Solution found' if iddfs_solution else 'No solution'} - Length: {len(iddfs_solution)}")

if __name__ == "__main__":
    main()