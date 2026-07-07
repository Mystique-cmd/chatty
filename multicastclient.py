import argparse
import json
import socket
import struct
import sys
import threading
from typing import Any, Dict

from chat_protocol import decrypt_body, make_packet, parse_packet

MULTICAST_DEFAULT_GROUP = "224.1.1.1"
DEFAULT_PORT = 5007


def recv_loop(sock: socket.socket, passphrase: str) -> None:
    while True:
        try:
            data, addr = sock.recvfrom(65535)
        except OSError:
            return

        try:
            pkt = parse_packet(data)
            pkt_type = pkt.get("type")
            username = pkt.get("username")
            body = decrypt_body(passphrase, pkt)
        except Exception:
            # Ignore malformed/invalid packets or wrong keys.
            continue

        if pkt_type == "JOIN":
            text = body.get("text", "joined")
            print(f"* {username} {text}")
        elif pkt_type == "LEAVE":
            text = body.get("text", "left")
            print(f"* {username} {text}")
        elif pkt_type == "CHAT":
            msg = body.get("text", "")
            # Avoid printing user's own input with duplication concerns.
            print(f"{username}: {msg}")
        else:
            continue


def main() -> None:
    parser = argparse.ArgumentParser(description="Multicast group chat client (UDP) with AES-GCM encryption")
    parser.add_argument("--username", required=True, help="Your chat username")
    parser.add_argument("--group", default=MULTICAST_DEFAULT_GROUP, help="Multicast group IP")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Multicast port")
    parser.add_argument("--key", required=True, help="Shared passphrase for encryption")
    args = parser.parse_args()

    group = args.group
    port = args.port
    username = args.username
    passphrase = args.key

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("", port))

    mreq = struct.pack("4sL", socket.inet_aton(group), socket.INADDR_ANY)
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)

    # Announce join
    join_payload = make_packet("JOIN", username, passphrase, {"text": "joined"})
    sock.sendto(join_payload, (group, port))

    t = threading.Thread(target=recv_loop, args=(sock, passphrase), daemon=True)
    t.start()

    try:
        print(f"Joined chat {group}:{port} as {username}. Type messages and press Enter. (/quit to leave)")
        for line in sys.stdin:
            line = line.rstrip("\n")
            if not line:
                continue
            if line.strip() == "/quit":
                break

            pkt = make_packet("CHAT", username, passphrase, {"text": line})
            sock.sendto(pkt, (group, port))
    except KeyboardInterrupt:
        pass
    finally:
        try:
            leave_payload = make_packet("LEAVE", username, passphrase, {"text": "left"})
            sock.sendto(leave_payload, (group, port))
        except Exception:
            pass
        sock.close()


if __name__ == "__main__":
    main()

