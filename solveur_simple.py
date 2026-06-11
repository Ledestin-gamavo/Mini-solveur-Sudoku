""" Sudoku CSP Solver using Backtracking ."""

from copy import deepcopy 
from collections import deque
import time

DIFF = lambda a, b: a != b

class CSP_Backtracking:
    """ 
    Represents a Constraint Satisfaction Problem (CSP).
    """
    
    def __init__(self, variables, domains):
        """ 
        Initialize the CSP.
        """
        
        self.variables = variables
        self.domains = domains
        self.constraints = {}
        self.neighbors = {var: [] for var in variables}
        
    def add_constraint(self, x, y, constraint):
        """ 
        Add a binary constraint between two variables.
        """
        
        self.constraints[(x, y)] = constraint
        
        if y not in self.neighbors[x]:
            self.neighbors[x].append(y)
            
    def get_constraint(self, x, y):
        """ 
        Return the constraint between two variables.
        """
        
        return self.constraints.get((x, y), None)
    
  
def revise(csp, domains, x, y):
    """
    Revise the domain of x with respect to y.

    Returns:
        bool:
            True if the domain was modified.
    """

    revised = False
    constraint = csp.get_constraint(x, y)

    if constraint is None:
        return False

    values_to_remove = []

    for a in domains[x]:

        supported = False

        for b in domains[y]:

            if constraint(a, b):
                supported = True
                break

        if not supported:
            values_to_remove.append(a)

    for value in values_to_remove:

        domains[x].remove(value)
        revised = True

    return revised


def ac3(csp, domains):
    """
    Apply the AC-3 algorithm.

    Returns:
        bool:
            True if arc consistency is achieved.
            False if inconsistency is detected.
    """

    queue = deque(csp.constraints.keys())

    while queue:

        x, y = queue.popleft()

        if revise(csp, domains, x, y):

            if len(domains[x]) == 0:
                return False

            for z in csp.neighbors[x]:

                if z != y:
                    queue.append((z, x))

    return True

  
def is_consistent(csp, assignment, var, value):
    """ 
    Check whether a value assignment is consistent.
    
    Returns:
        bool:
            True if consistent.
    """
    
    for neighbor in csp.neighbors[var]:
        
        if neighbor in assignment:
            constraint = csp.get_constraint(var, neighbor)
            
            if constraint is not None:
                
                if not constraint(value, assignment[neighbor]):
                    return False
                
    return True


def select_first_variable(csp, assignment, domains):
    """ 
    Select the first unassigned variable.
    
    Returns:
        variable:
            Selected variable.
    """
    
    for var in csp.variables:
        
        if var not in assignment:
            return var
        
        

def forward_checking(csp, domains, var, value, assignment):
    """ 
    Apply Forward Checking.
    
    Returns:
        dict or None: 
            Updated domains if consistent, otherwise None.
    """
    
    new_domains = deepcopy(domains)
    new_domains[var] = [value]
    
    for neighbor in csp.neighbors[var]:
        
        if neighbor in assignment:
            continue
        
        constraint = csp.get_constraint(var, neighbor)
        
        if constraint is None:
            continue
        
        values_to_remove = []
        
        for neighbor_value in new_domains[neighbor]:
            
            if not constraint(value, neighbor_value):
                values_to_remove.append(neighbor_value)
                
        for v in values_to_remove:
            new_domains[neighbor].remove(v)
            
        if len(new_domains[neighbor]) == 0:
            return None
        
    return new_domains


def backtrack_(csp, assignment, domains, selector, stats):
    """ 
    Solve the CSP using backtracking.
    
    Returns:
        dict or None: 
            Solution if found, otherwise None.
    """
    
    stats["nodes"] += 1
    
    if len(assignment) == len(csp.variables):
        return assignment
    
    var = selector(csp, assignment, domains)
    
    for value in domains[var]:
        
        if is_consistent(csp, assignment, var, value):
            new_assignment = assignment.copy()
            new_assignment[var] = value
            new_domains = forward_checking(csp, domains, var, value, assignment)
            
            if new_domains is None:
                continue
            
            result = backtrack_(csp, new_assignment, new_domains, selector, stats)
            
            if result is not None:
                return result
            stats["backtracks"] += 1
            
    return None

   
    
def solve(csp):
    stats = {"nodes": 0, "backtracks": 0}
    domains = deepcopy(csp.domains)
    start_time = time.perf_counter()
    
    if not ac3(csp, domains):
        stats["time"] = time.perf_counter() - start_time
        return None, stats
    
    solution = backtrack_(csp, {}, domains, select_first_variable, stats)
    stats["time"] = time.perf_counter() - start_time
    return solution, stats


def build_sudoku_csp(grid, size=4):
    """
    Build a CSP representation of a size×size Sudoku grid.
    Supports 4×4 (box 2×2) and 9×9 (box 3×3).

    Args:
        grid: 2D list of integers, 0 = empty cell.
        size: Grid dimension (default 4).

    Returns:
        CSP: Sudoku CSP instance.
    """
    
    box_size = int(size ** 0.5)
    variables = []
    domains = {}

    for row in range(size):
        for col in range(size):
            cell = (row, col)
            variables.append(cell)
            domains[cell] = [grid[row][col]] if grid[row][col] != 0 \
                            else list(range(1, size + 1))

    csp = CSP_Backtracking(variables, domains)

    for row in range(size):
        for col in range(size):
            current = (row, col)

            for c in range(size):
                if c != col:
                    csp.add_constraint(current, (row, c), DIFF)

            for r in range(size):
                if r != row:
                    csp.add_constraint(current, (r, col), DIFF)

            block_row = (row // box_size) * box_size
            block_col = (col // box_size) * box_size
            for r in range(block_row, block_row + box_size):
                for c in range(block_col, block_col + box_size):
                    if (r, c) != current:
                        csp.add_constraint(current, (r, c), DIFF)

    return csp
