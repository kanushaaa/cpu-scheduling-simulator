import matplotlib.pyplot as plt
from collections import deque
import os
import csv

SAVE_DIR = "charts"
os.makedirs(SAVE_DIR, exist_ok=True)

# ===============================
# Pseudocode Generator
# ===============================
PSEUDOCODE = {
    "FCFS":
"""FCFS (First Come First Serve)
--------------------------------
Sort processes by Arrival Time
time = 0
For each process P in sorted list:
    If time < arrival[P]:
        time = arrival[P]
    start = time
    end = start + burst[P]
    Append (P, start, end) to schedule
    time = end
""",

    "SJF":
"""SJF (Non-Preemptive)
------------------------
Sort processes by Arrival Time
time = 0
completed = 0
While completed < n:
    ready = processes with arrival <= time
    If ready empty:
        time = next arrival
    Else:
        choose P with smallest burst
        start = time
        end = time + burst[P]
        mark P complete
        append to schedule
        time = end
""",

    "Priority":
"""Priority Scheduling (Non-Preemptive)
----------------------------------------
Sort processes by Arrival Time
time = 0
completed = 0
While completed < n:
    ready = processes with arrival <= time
    If ready empty:
        time = next arrival
    Else:
        choose P with highest priority (lowest number)
        start = time
        end = time + burst[P]
        mark P complete
        append to schedule
        time = end
""",

    "Round Robin":
"""Round Robin (RR)
--------------------
Sort processes by Arrival Time
Initialize queue
time = 0
While processes left:
    Add all arrivals to queue
    If queue empty:
        time = next arrival
    Else:
        P = queue.pop()
        exec_time = min(quantum, remaining[P])
        start = time
        time += exec_time
        end = time
        remaining[P] -= exec_time
        If remaining[P] > 0:
            queue.push(P)
"""
}

# ===============================
# Compute Metrics
# ===============================
def compute_metrics(schedule, arrivals, bursts):
    completion = {}
    for pid, start, end in schedule:
        completion[pid] = end

    tat = {pid: completion[pid] - arrivals[pid] for pid in completion}
    wt = {pid: tat[pid] - bursts[pid] for pid in completion}

    avg_wt = sum(wt.values()) / len(wt)
    avg_tat = sum(tat.values()) / len(tat)

    return completion, wt, tat, avg_wt, avg_tat


# ===============================
# Gantt Chart
# ===============================
def draw_gantt(schedule, title, filename):
    fig, ax = plt.subplots(figsize=(8, 2))
    ax.set_title(title)
    ax.set_xlabel("Time")
    ax.set_yticks([10])
    ax.set_yticklabels(['CPU'])
    ax.set_ylim(5, 25)
    ax.grid(axis='x')

    colors = ['tab:blue', 'tab:orange', 'tab:green', 'tab:red',
              'tab:purple', 'tab:brown', 'tab:gray']

    for pid, start, end in schedule:
        ax.broken_barh([(start, end - start)], (8, 6),
                       facecolors=colors[(pid-1) % len(colors)])
        mid = start + (end - start) / 2
        ax.text(mid, 11, f"P{pid}", ha='center', va='center', color='white')

    plt.tight_layout()
    plt.savefig(filename, bbox_inches="tight")
    plt.close()


# ===============================
# Algorithms
# ===============================

def fcfs(processes):
    procs = sorted(processes, key=lambda x: (x[1], x[0]))
    time = 0
    schedule = []

    arrivals = {p[0]: p[1] for p in procs}
    bursts = {p[0]: p[2] for p in procs}

    for pid, at, bt, pr in procs:
        if time < at:
            time = at
        start = time
        end = start + bt
        schedule.append((pid, start, end))
        time = end

    return schedule, compute_metrics(schedule, arrivals, bursts)


def sjf(processes):
    procs = sorted(processes, key=lambda x: (x[1], x[0]))
    n = len(procs)
    time = 0
    schedule = []
    completed = 0
    visited = [False] * n

    arrivals = {p[0]: p[1] for p in procs}
    bursts = {p[0]: p[2] for p in procs}

    while completed < n:
        ready = [(p[0], p[1], p[2], p[3], i)
                 for i, p in enumerate(procs)
                 if (p[1] <= time and not visited[i])]

        if not ready:
            time = min(p[1] for i, p in enumerate(procs) if not visited[i])
            continue

        ready.sort(key=lambda x: (x[2], x[1], x[0]))
        pid, at, bt, pr, idx = ready[0]

        visited[idx] = True
        start = time
        end = start + bt
        schedule.append((pid, start, end))
        time = end
        completed += 1

    return schedule, compute_metrics(schedule, arrivals, bursts)


def priority_scheduling(processes):
    procs = sorted(processes, key=lambda x: (x[1], x[0]))
    n = len(procs)
    time = 0
    schedule = []
    completed = 0
    visited = [False] * n

    arrivals = {p[0]: p[1] for p in procs}
    bursts = {p[0]: p[2] for p in procs}

    while completed < n:
        ready = [(p[0], p[1], p[2], p[3], i)
                 for i, p in enumerate(procs)
                 if (p[1] <= time and not visited[i])]

        if not ready:
            time = min(p[1] for i, p in enumerate(procs) if not visited[i])
            continue

        ready.sort(key=lambda x: (x[3], x[1], x[0]))
        pid, at, bt, pr, idx = ready[0]

        visited[idx] = True
        start = time
        end = time + bt
        schedule.append((pid, start, end))
        time = end
        completed += 1

    return schedule, compute_metrics(schedule, arrivals, bursts)


def round_robin(processes, quantum):
    procs = sorted(processes, key=lambda x: (x[1], x[0]))
    time = 0
    schedule = []
    remaining = {p[0]: p[2] for p in procs}
    arrivals = {p[0]: p[1] for p in procs}
    bursts = {p[0]: p[2] for p in procs}

    queue = deque()
    i = 0
    n = len(procs)

    while True:
        while i < n and procs[i][1] <= time:
            queue.append(procs[i])
            i += 1

        if not queue:
            if i < n:
                time = procs[i][1]
                continue
            else:
                break

        pid, at, bt, pr = queue.popleft()
        exec_time = min(quantum, remaining[pid])

        start = time
        time += exec_time
        end = time

        schedule.append((pid, start, end))
        remaining[pid] -= exec_time

        while i < n and procs[i][1] <= time:
            queue.append(procs[i])
            i += 1

        if remaining[pid] > 0:
            queue.append((pid, at, bt, pr))

        if all(remaining[x] == 0 for x in remaining):
            break

    return schedule, compute_metrics(schedule, arrivals, bursts)


# ===============================
# CSV Export
# ===============================
def save_csv(name, schedule, metrics, processes):
    completion, wt, tat, avg_wt, avg_tat = metrics

    filename = f"{name}.csv"
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["PID", "AT", "BT", "PR", "CT", "WT", "TAT"])

        for (pid, at, bt, pr) in processes:
            writer.writerow([pid, at, bt, pr,
                             completion[pid], wt[pid], tat[pid]])

        writer.writerow([])
        writer.writerow(["Avg WT", avg_wt])
        writer.writerow(["Avg TAT", avg_tat])

    print("Exported:", filename)


# ===============================
# Input from file
# ===============================
def read_input():
    if os.path.exists("input.txt"):
        print("Reading input from input.txt ...")
        with open("input.txt") as f:
            lines = [line.strip() for line in f if line.strip()]

        n = int(lines[0])
        processes = []
        for i in range(1, n+1):
            at, bt, pr = map(int, lines[i].split())
            processes.append((i, at, bt, pr))

        quantum = int(lines[n+1].split()[1])
        return processes, quantum

    else:
        print("No input file. Switching to manual mode.\n")
        return manual_input()


def manual_input():
    n = int(input("Enter number of processes: "))
    processes = []

    for i in range(n):
        pid = i + 1
        at = int(input(f"Arrival of P{pid}: "))
        bt = int(input(f"Burst of P{pid}: "))
        pr = int(input(f"Priority of P{pid}: "))
        processes.append((pid, at, bt, pr))

    quantum = int(input("Enter Quantum for RR: "))
    return processes, quantum


# ===============================
# Main
# ===============================
def main():
    processes, quantum = read_input()

    algorithms = {
        "FCFS": fcfs,
        "SJF": sjf,
        "Priority": priority_scheduling,
        "Round Robin": lambda p: round_robin(p, quantum)
    }

    for name, func in algorithms.items():
        print("\n===============================")
        print(f"{name} ALGORITHM")
        print("===============================")

        schedule, metrics = func(processes)

        print("\n-- PSEUDOCODE --")
        print(PSEUDOCODE[name])

        completion, wt, tat, avg_wt, avg_tat = metrics
        print("-- METRICS --")
        print(f"Avg WT: {avg_wt:.2f}")
        print(f"Avg TAT: {avg_tat:.2f}")

        # Save CSV
        save_csv(f"results_{name.replace(' ','_').lower()}",
                 schedule, metrics, processes)

        # Save Chart
        filename = f"{SAVE_DIR}/gantt_{name.replace(' ','_')}.png"
        draw_gantt(schedule, f"{name} Gantt Chart", filename)
        print("Saved chart:", filename)


if __name__ == "__main__":
    main()
