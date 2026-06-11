from solveur        import build_sudoku_csp,            solve
from solveur_simple import build_sudoku_csp as build_sudoku_csp_simple, solve as solve_simple
 
 
# Grille sudoku 4x4
grid_9x9 = [
    [8, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 3, 6, 0, 0, 0, 0, 0],
    [0, 7, 0, 0, 9, 0, 2, 0, 0],
    [0, 5, 0, 0, 0, 7, 0, 0, 0],
    [0, 0, 0, 0, 4, 5, 7, 0, 0],
    [0, 0, 0, 1, 0, 0, 0, 3, 0],
    [0, 0, 1, 0, 0, 0, 0, 6, 8],
    [0, 0, 8, 5, 0, 0, 0, 1, 0],
    [0, 9, 0, 0, 0, 0, 4, 0, 0]
]
 
#  Construction des CSP 
csp_heuristics = build_sudoku_csp(grid_9x9, size=9)
csp_simple     = build_sudoku_csp_simple(grid_9x9, size=9) # Backtracking simple
 
# Résolution 
solution_heuristics, stats_heuristics = solve(csp_heuristics)
solution_simple,     stats_simple     = solve_simple(csp_simple)
 
#  Affichage de la grille 
def print_grid(solution, size=9):
    if solution is None:
        print("  Aucune solution trouvée.")
        return
    for row in range(size):
        print("  ", [solution[(row, col)] for col in range(size)])
 
# Tableau comparatif 

print(f"{'Solveur':<30} {'Nœuds':>8} {'Backtracks':>12} {'Temps (s)':>10}")

resultats = [
    ("Backtracking + AC-3 + FC",              stats_simple),
    ("Backtracking + AC-3 + MRV+Degree+LCV",  stats_heuristics),
]
 
for nom, stats in resultats:
    noeuds     = stats.get("nodes",      "N/A")
    backtracks = stats.get("backtracks", "N/A")
    temps      = f'{stats.get("time", 0):.6f}'
    print(f"{nom:<30} {noeuds:>8} {backtracks:>12} {temps:>10}")
 

 
# Solutions 
print("\nSolution :  Backtracking simple :")
print_grid(solution_simple)
 
print("\nSolution : Backtracking + MRV + Degree + LCV :")
print_grid(solution_heuristics)