"""Two constructed 11/15 proposals on one synthetic 36/45 incumbent."""
from certificate import possible

base = ("100",)*4 + ("110",) + ("111",)*10
proposals = dict(A="0000"+"1"*11,B="1"*5+"0000"+"1"*6)


def audit(incumbent, candidate):
    if len(incumbent)!=15 or any(len(x)!=3 or set(x)-set("01") for x in incumbent):
        raise ValueError('Expect 15 complete incumbent triples')
    if len(candidate)!=15 or set(candidate)-set("01"):
        raise ValueError('Expect 15 binary candidate first attempts')
    losses = tuple(sum(a[j]>u for a,u in zip(incumbent,candidate)) for j in range(3))
    return losses, possible([x.count("1") for x in incumbent],candidate)


if __name__ == '__main__':
    for name,c in proposals.items():
        losses,feasible=audit(base,c)
        print(name,losses,'could pass the full test:',feasible)
