# One peer in our toy unstructured peer-to-peer network.

import socket
import threading
import json
import random
import time


DEFAULT_TTL = 7
HOST = "127.0.0.1"

VERBOSE = True


def read_one_message(connection):
    """Read a single message (one line ending in newline) from a socket."""
    data = b""
    while not data.endswith(b"\n"):
        chunk = connection.recv(1024)
        if not chunk:
            break
        data = data + chunk
    return data.decode().strip()


class Peer:
    def __init__(self, peer_port, neighbor_ports, my_files):
        self.peer_port = peer_port
        self.neighbor_ports = neighbor_ports
        self.my_files = my_files

        self.seen_queries = set()
        self.pending_searches = {}
        self.lock = threading.Lock()

    def start(self):
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, self.peer_port))
        server.listen()

        print(f"Peer {self.peer_port} is online | "
              f"neighbors: {self.neighbor_ports} | files: {self.my_files}")

        while True:
            connection, _ = server.accept()
            worker = threading.Thread(target=self.handle_connection,
                                      args=(connection,), daemon=True)
            worker.start()

    def handle_connection(self, connection):
        raw = read_one_message(connection)
        if not raw:
            connection.close()
            return

        try:
            message = json.loads(raw)
        except json.JSONDecodeError:
            connection.close()
            return

        kind = message.get("type")

        if kind == "SEARCH":
            self.start_search(message["keyword"],
                              message.get("mode", "flood"),
                              connection)
        else:
            if kind == "QUERY":
                self.handle_query(message)
            elif kind == "HIT":
                self.handle_hit(message)
            connection.close()

    def start_search(self, keyword, mode, client_connection):
        query_id = f"{self.peer_port}-{time.time()}-{random.randint(0, 999999)}"
        start_time = time.time()

        if VERBOSE:
            print(f"[SEARCH] Peer {self.peer_port} is starting a search for "
                  f"'{keyword}' (mode: {mode})")

        with self.lock:
            self.pending_searches[query_id] = (client_connection, start_time)
            self.seen_queries.add(query_id)

        if self.find_matches(keyword):
            self.finish_search(query_id, found=True)
            return

        query = {
            "type": "QUERY",
            "query_id": query_id,
            "keyword": keyword,
            "ttl": DEFAULT_TTL,
            "mode": mode,
            "origin_port": self.peer_port,
        }
        self.forward_query(query)

        timeout = threading.Timer(2.0, self.finish_search,
                                  args=(query_id,), kwargs={"found": False})
        timeout.daemon = True
        timeout.start()

    def finish_search(self, query_id, found):
        with self.lock:
            if query_id not in self.pending_searches:
                return
            client_connection, start_time = self.pending_searches.pop(query_id)

        if VERBOSE:
            outcome = "FOUND" if found else "not found (timed out)"
            print(f"[RESULT] Peer {self.peer_port} search finished: {outcome}")

        latency = time.time() - start_time
        reply = {"found": found, "latency": latency}
        try:
            client_connection.sendall((json.dumps(reply) + "\n").encode())
        except OSError:
            pass
        client_connection.close()

    def handle_hit(self, message):
        self.finish_search(message["query_id"], found=True)

    def handle_query(self, message):
        query_id = message["query_id"]

        with self.lock:
            if query_id in self.seen_queries:
                return
            self.seen_queries.add(query_id)

        if VERBOSE:
            print(f"[QUERY]  Peer {self.peer_port} received a search for "
                  f"'{message['keyword']}' (ttl {message['ttl']})")

        if self.find_matches(message["keyword"]):
            if VERBOSE:
                print(f"[MATCH]  Peer {self.peer_port} HAS '{message['keyword']}' "
                      f"-> sending a hit back to peer {message['origin_port']}")
            self.send_hit(message["origin_port"], query_id, message["keyword"])

        message["ttl"] -= 1
        if message["ttl"] > 0:
            if VERBOSE:
                print(f"[FWD]    Peer {self.peer_port} forwarding "
                      f"'{message['keyword']}' onward (ttl now {message['ttl']})")
            self.forward_query(message)

    def forward_query(self, query):
        if query["mode"] == "walk":
            if self.neighbor_ports:
                next_peer = random.choice(self.neighbor_ports)
                self.send_message(next_peer, query)
        else:
            for neighbor in self.neighbor_ports:
                self.send_message(neighbor, query)

    def find_matches(self, keyword):
        keyword = keyword.lower()
        return [name for name in self.my_files if keyword in name.lower()]

    def send_hit(self, origin_port, query_id, keyword):
        hit = {
            "type": "HIT",
            "query_id": query_id,
            "keyword": keyword,
            "from_port": self.peer_port,
        }
        self.send_message(origin_port, hit)

    def send_message(self, target_port, message):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((HOST, target_port))
            sock.sendall((json.dumps(message) + "\n").encode())
            sock.close()
        except OSError:
            pass


if __name__ == "__main__":
    print("This file defines a Peer. Run run_network.py to start the network.")