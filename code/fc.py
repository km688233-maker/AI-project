from heuristics import select_mrv_variable, order_lcv_values

def forward_checking(assignment, domains, N, counter):
    if -1 not in assignment:
        return True

    row = select_mrv_variable(domains, assignment)

    for col in order_lcv_values(row, domains, assignment):
        assignment[row] = col
        removed = [] 


        for r in range(N):
            if assignment[r] == -1 and r != row:
                for c in list(domains[r]):
                    counter.checks += 1  # فحص قيد
                    if c == col or abs(c - col) == abs(r - row):
                        domains[r].remove(c)
                        removed.append((r, c))

                if not domains[r]:
                    break
        else:

            if forward_checking(assignment, domains, N, counter):
                return True

        for r, c in removed:
            domains[r].add(c)

        assignment[row] = -1

    return False
