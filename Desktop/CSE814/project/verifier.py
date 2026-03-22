# 1. For ∀S ∈ I1,there exists a state q ∈ I2 such that (s,q) ∈ R.
def check_initial_condition(K1, K2, R):
    for s in K1.initial_states:
        found_match = False
        for q in K2.initial_states:
            if (s, q) in R:
                found_match = True
                break
        if not found_match:
            return False, f"Condition 1 failed: no initial state in K2 matches {s}"
    return True, "Condition 1 passed!"

# 2. For ∀(t,r) ∈ R, where t ∈ S1, r ∈ S2; L1(t) = L2(r);
def check_label_condition(K1, K2, R):
    for (s, q) in R:
        if K1.labels[s] != K2.labels[q]:
            return False, (
                f"Condition 2 failed: labels do not match for ({s}, {q}). "
                f"L1({s}) = {K1.labels[s]}, L2({q}) = {K2.labels[q]}"
            )
    return True, "Condition 2 passed!"

# 3. For ∀(t, r) ∈ R, where t' as the successor state of t and r' as the successor 
# state of r, if for ∀t' such that (t, t') ∈ δ1, then ∃r such that (r,r') ∈ δ2 and (t,r) ∈ R.
def check_transition_condition(K1, K2, R):
    for (s, q) in R:
        s_successors = K1.transitions.get(s, set())
        q_successors = K2.transitions.get(q, set())

        for s_next in s_successors:
            found_match = False
            for q_next in q_successors:
                if (s_next, q_next) in R:
                    found_match = True
                    break

            if not found_match:
                return False, (
                    f"Condition 3 failed: transition {s} -> {s_next} "
                    f"is not simulated by any successor of {q}"
                )
    return True, "Condition 3 passed!"


# if any of the three conditions are not satisfied then that simulation is not a valid relation. 
def verify_simulation(K1, K2, R):
    ok, msg = check_initial_condition(K1, K2, R)
    if not ok:
        return False, msg

    ok, msg = check_label_condition(K1, K2, R)
    if not ok:
        return False, msg

    ok, msg = check_transition_condition(K1, K2, R)
    if not ok:
        return False, msg

    return True, "Relation is a valid simulation"