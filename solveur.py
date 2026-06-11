""" Sudoku CSP Solver using Backtracking, AC-3, MRV, Degree and LCV."""

from copy import deepcopy
from collections import deque
import time

DIFF = lambda a, b: a != b  


class CSP:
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
        bool: True if the domain was modified.
    """
    revised = False
    constraint = csp.get_constraint(x, y)

    if constraint is None:
        return False

    values_to_remove = []

    for a in domains[x]:
        supported = any(constraint(a, b) for b in domains[y])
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
        bool: True if arc consistency is achieved, False if inconsistency detected.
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
    Check whether assigning `value` to `var` is consistent
    with the current assignment.

    Returns:
        bool: True if consistent.
    """
    for neighbor in csp.neighbors[var]:
        if neighbor in assignment:
            constraint = csp.get_constraint(var, neighbor)
            if constraint is not None:
                if not constraint(value, assignment[neighbor]):
                    return False
    return True



def select_mrv(csp, assignment, domains):
    """
    MRV  Minimum Remaining Values.
    Selects the unassigned variable with the fewest legal values.

    In case of ties, the Degree heuristic is used as a tiebreaker:
    among variables with the same domain size, pick the one with
    the most constraints on unassigned neighbors.

    Returns:
        variable: Selected variable.
    """
    unassigned = [var for var in csp.variables if var not in assignment]

    def mrv_degree_key(var):
        mrv = len(domains[var])
       
        degree = len([n for n in csp.neighbors[var] if n not in assignment])
        return (mrv, -degree)

    return min(unassigned, key=mrv_degree_key)




def order_lcv(csp, domains, var, assignment):
    """
    LCV  Least Constraining Value.
    Orders the values of `var` from the one that eliminates the fewest
    choices for neighboring unassigned variables to the most constraining.

    This maximises future flexibility, reducing the chance of a dead-end.

    Returns:
        list: Values of var's domain ordered by LCV (least constraining first).
    """
    def count_conflicts(value):
        total = 0
        for neighbor in csp.neighbors[var]:
            if neighbor not in assignment:
                constraint = csp.get_constraint(var, neighbor)
                if constraint is not None:
                    # Count how many values in neighbor's domain would be eliminated
                    total += sum(
                        1 for nv in domains[neighbor]
                        if not constraint(value, nv)
                    )
        return total

    return sorted(domains[var], key=count_conflicts)



def forward_checking(csp, domains, var, value, assignment):
    """
    Apply Forward Checking after assigning `value` to `var`.
    Removes from each unassigned neighbor's domain the values
    that conflict with `value`.

    Returns:
        dict or None: Updated domains if consistent, otherwise None.
    """
    new_domains = deepcopy(domains)
    new_domains[var] = [value]

    for neighbor in csp.neighbors[var]:
        if neighbor in assignment:
            continue

        constraint = csp.get_constraint(var, neighbor)
        if constraint is None:
            continue

        values_to_remove = [
            nv for nv in new_domains[neighbor]
            if not constraint(value, nv)
        ]

        for v in values_to_remove:
            new_domains[neighbor].remove(v)

        if len(new_domains[neighbor]) == 0:
            return None   

    return new_domains




def backtrack(csp, assignment, domains, stats):
    """
    Solve the CSP using Backtracking combined with:
      - AC-3  (propagation par contraintes, appelée avant le backtracking)
      - MRV   (sélection de variable : domaine minimum)
      - Degree (tiebreaker de MRV : plus de contraintes sur voisins)
      - LCV   (ordre des valeurs : moins contraignante en premier)
      - Forward Checking (propagation locale à chaque assignation)

    Returns:
        dict or None: Complete assignment if a solution is found, else None.
    """
    stats["nodes"] += 1

    if len(assignment) == len(csp.variables):
        return assignment

    # MRV and Degree 
    var = select_mrv(csp, assignment, domains)

    # LCV : order of values of the  domains 
    ordered_values = order_lcv(csp, domains, var, assignment)

    for value in ordered_values:

        if is_consistent(csp, assignment, var, value):
            new_assignment = assignment.copy()
            new_assignment[var] = value

            # Forward Checking
            new_domains = forward_checking(csp, domains, var, value, assignment)

            if new_domains is None:
                stats["backtracks"] += 1
                continue

            result = backtrack(csp, new_assignment, new_domains, stats)

            if result is not None:
                return result

            stats["backtracks"] += 1

    return None




def solve(csp):
    """
    Solve a CSP instance using the full pipeline:
    AC-3 ,  Backtracking ,  MRV ,  Degree ,  LCV ,  Forward Checking.

    Returns:
        tuple: (solution dict or None, stats dict)
               stats keys: 'nodes', 'backtracks', 'time'
    """
    stats = {"nodes": 0, "backtracks": 0}
    domains = deepcopy(csp.domains)
    start_time = time.perf_counter()

    
    if not ac3(csp, domains):
        stats["time"] = time.perf_counter() - start_time
        return None, stats

    solution = backtrack(csp, {}, domains, stats)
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

    csp = CSP(variables, domains)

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