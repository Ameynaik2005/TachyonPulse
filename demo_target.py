
import os
import time

def perform_work():
    total = 0

    for i in range(500000):
        total += i * i

    return total

if __name__ == "__main__":
    print("Target program started!")
    print("Process ID:", os.getpid())

    while True:
        perform_work()
        time.sleep(0.1)
