import threading
import time

from peer import Peer

network = [
    {
        "port": 5000,
        "neighbors": [5001, 5002, 5003, 5004],
        "files": ["blues.txt", "rock.txt", "jazz.txt", "funk.txt", "soul.txt"],
    },
    {
        "port": 5001,
        "neighbors": [5000, 5002],
        "files": ["reggae.txt", "metal.txt", "pop.txt", "indie.txt", "punk.txt"],
    },
    {
        "port": 5002,
        "neighbors": [5000, 5001, 5005],
        "files": ["classical.txt", "opera.txt", "techno.txt", "house.txt", "disco.txt"],
    },
    {
        "port": 5003,
        "neighbors": [5000],
        "files": ["country.txt", "folk.txt", "gospel.txt", "latin.txt", "swing.txt"],
    },
    {
        "port": 5004,
        "neighbors": [5000, 5005],
        "files": ["ambient.txt", "trance.txt", "dubstep.txt", "grime.txt", "ska.txt"],
    },
    {
        "port": 5005,
        "neighbors": [5002, 5004],
        "files": ["bluegrass.txt", "flamenco.txt", "salsa.txt", "tango.txt", "choir.txt"],
    },
]

def main():
    print("Starting the toy P2P network...\n")

    # Create each peer and start it in its own thread
    for entry in network:
        peer = Peer(entry["port"], entry["neighbors"], entry["files"])
        thread = threading.Thread(target=peer.start, daemon=True)
        thread.start()
        time.sleep(0.1)   # a small pause so the startup lines print in order

    print("\nAll peers are running. The network is ready.")
    print("Leave this window open. We'll send searches to it in the next step.")
    print("Press Ctrl+C here to shut the network down.\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down the network. Bye!")


if __name__ == "__main__":
    main()