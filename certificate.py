"""A full-rule feasibility check. No model and no access to hidden outcomes."""
def possible(incumbent, partial):
    """True iff some completion passes the three final checks, ignoring the screen.

    Supply three-trial incumbent totals and each challenger's observed bit string
    in the same task order. Missing trailing bits are free binary outcomes.
    """
    if len(incumbent) != len(partial) or not incumbent:
        raise ValueError("Expected paired nonempty tasks")
    if not all(type(b) is int and 0 <= b <= 3 for b in incumbent):
        raise ValueError("Expected integer incumbent counts from 0 to 3")
    if not all(type(s) is str and len(s)<=3 and set(s)<=set("01") for s in partial):
        raise ValueError("Expected binary prefixes of length at most 3")
    best = [3-s.count('0') for s in partial]
    return (sum(best)>sum(incumbent)
            and sum(a>b for a,b in zip(best,incumbent))>=2
            and all(a>=2 or b!=3 for a,b in zip(best,incumbent)))
