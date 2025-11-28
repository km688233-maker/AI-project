from heuristics import select_mrv_variable, order_lcv_values

def is_safe(row, col, assignment, counter):

    for r, c in enumerate(assignment):

        if c != -1 and r != row:
            counter.checks += 1

            if c == col or abs(c - col) == abs(r - row):
                return False
    return True


def backtracking(assignment, domains, N, counter):
    if -1 not in assignment:
        return True

    row = select_mrv_variable(domains, assignment)

    for col in order_lcv_values(row, domains, assignment):
        if is_safe(row, col, assignment, counter):
            assignment[row] = col
            
            if backtracking(assignment, domains, N, counter):
                return True
            
            assignment[row] = -1

    return False