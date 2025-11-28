def select_mrv_variable(domains, assignment):
  
    unassigned = [v for v in domains if assignment[v] == -1]

    return min(unassigned, key=lambda v: len(domains[v]))


def order_lcv_values(var, domains, assignment):

    def conflict_count(value):
        conflicts = 0

        for other in domains:

            if assignment[other] == -1 and other != var:
                for v in domains[other]:

                    if v == value or abs(v - value) == abs(other - var):
                        conflicts += 1

        return conflicts

    return sorted(domains[var], key=conflict_count)
