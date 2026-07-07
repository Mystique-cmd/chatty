import socket
import argparse
import time


def send_broadcast(host: str, port: int, message: str, count: int, interval: float) -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Enable sending broadcast datagrams
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

        data = message.encode("utf-8")
        target = (host, port)

        for i in range(count):
            payload = data if count == 1 else f"{message} [{i+1}/{count}]".encode("utf-8")
            sock.sendto(payload, target)
            print(f"Sent to {host}:{port} -> {payload.decode('utf-8', errors='replace')}")
            if i != count - 1 and interval > 0:
                time.sleep(interval)
    finally:
        sock.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="UDP broadcast sender")
    parser.add_argument("--host", default="255.255.255.255", help="Broadcast address")
    parser.add_argument("--port", type=int, default=5007, help="UDP port")
    parser.add_argument("--message", default="Broadcast message", help="Message to broadcast")
    parser.add_argument("--count", type=int, default=1, help="How many times to send")
    parser.add_argument("--interval", type=float, default=1.0, help="Seconds between sends")
    args = parser.parse_args()

    send_broadcast(
        host=args.host,
        port=args.port,
        message=args.message,
        count=max(1, args.count),
        interval=max(0.0, args.interval),
    )


if __name__ == "__main__":
    main()

