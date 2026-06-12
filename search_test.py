import socket
import json
import time
import random

HOST = "127.0.0.1"

ENTRY_PEERS = [5000, 5001, 5002, 5003, 5004, 5005]

KEYWORDS = [
    "blues", "rock", "jazz", "funk", "soul",
    "reggae", "metal", "pop", "indie", "punk",
    "classical", "opera", "techno", "house", "disco",
    "country", "folk", "gospel", "latin", "swing",
    "ambient", "trance", "dubstep", "grime", "ska",
    "bluegrass", "flamenco", "salsa", "tango", "choir",
]

WORKLOAD_SIZES = [10, 20, 40]


def run_one_search(entry_port, keyword, mode):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((HOST, entry_port))

    request = {"type": "SEARCH", "keyword": keyword, "mode": mode}
    sock.sendall((json.dumps(request) + "\n").encode())

    reply_raw = sock.makefile("r").readline()
    sock.close()

    reply = json.loads(reply_raw)
    return reply["found"], reply["latency"]


def run_workload(num_queries, mode):
    latencies = []        # latency of each search that actually found a file
    found_count = 0
    batch_start = time.time()

    for _ in range(num_queries):
        keyword = random.choice(KEYWORDS)
        entry_port = random.choice(ENTRY_PEERS)
        found, latency = run_one_search(entry_port, keyword, mode)
        if found:
            found_count += 1
            latencies.append(latency)

    total_time = time.time() - batch_start

    # Average latency over the searches that succeeded(seconds)
    avg_latency = sum(latencies) / len(latencies) if latencies else 0
    # Throughput = how many searches we got through per second.
    throughput = num_queries / total_time
    # Success rate = fraction of searches that found their file
    success_rate = found_count / num_queries

    return {
        "mode": mode,
        "num_queries": num_queries,
        "avg_latency": avg_latency,
        "throughput": throughput,
        "success_rate": success_rate,
    }


def network_is_up():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((HOST, ENTRY_PEERS[0]))
        sock.close()
        return True
    except OSError:
        return False


def main():
    if not network_is_up():
        print("Can't reach the network. Is run_network.py running in another "
              "terminal? Start it first, then run this again.")
        return

    print("Sending searches into the network...\n")
    all_results = []

    for mode in ["flood", "walk"]:
        print(f"--- Routing mode: {mode} ---")
        for size in WORKLOAD_SIZES:
            result = run_workload(size, mode)
            all_results.append(result)
            print(f"{size:>3} queries | "
                  f"avg latency: {result['avg_latency'] * 1000:7.2f} ms | "
                  f"throughput: {result['throughput']:6.1f} q/s | "
                  f"found: {result['success_rate'] * 100:4.0f}%")
        print()

    # Save the numbers so the graphing script can read them later
    with open("results.json", "w") as f:
        json.dump(all_results, f, indent=2)

    print("Done. Results saved to results.json")


if __name__ == "__main__":
    main()