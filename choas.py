import time, threading

from fastapi import APIRouter

router = APIRouter()

# Never cleared, so everything added stays in memory (the "leak")
_leaked = []


def _burn(seconds):
    end = time.time() + seconds
    while time.time() < end:
        sum(i * i for i in range(10000))


@router.get("/leak")
def leak(mb: int = 1):
    _leaked.append("x" * (mb * 1024 * 1024))
    return {"leaked_chunks": len(_leaked), "approx_total_mb": len(_leaked) * mb}


@router.get("/cpu")
def cpu(seconds: int = 2):
    seconds = min(seconds, 10)
    _burn(seconds)
    return {"cpu_burned_seconds": seconds}


@router.get("/threads")
def threads(n: int = 4, seconds: int = 2):
    n, seconds = min(n, 16), min(seconds, 10)
    ts = [threading.Thread(target=_burn, args=(seconds,)) for _ in range(n)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    return {"threads": n, "seconds": seconds}
    
    @router.get("/checkout")
    def checkout():
    return {"total": checkout_total()}


def checkout_total():
    rounds = 60_000
    total = 0
    for i in range(rounds):
        total = (total + i * i) % 1_000_003
    return total

