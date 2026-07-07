import argparse
import socket
import struct
from chat_protocol import decrypt_body, parse_packet

MULTICAST_DEFAULT_GROUP = "224.1.1.1"
DEFAULT_PORT = 5007


def main() -> None:
    parser = argparse.ArgumentParser(description="Multicast group chat listener (prints decrypted messages)")
    parser.add_argument("--group", default=MULTICAST_DEFAULT_GROUP, help="Multicast group IP")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Multicast port")
    parser.add_argument("--key", required=True, help="Shared passphrase for encryption")
    args = parser.parse_args()

    group = args.group
    port = args.port
    passphrase = args.key

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("", port))

    mreq = struct.pack("4sL", socket.inet_aton(group), socket.INADDR_ANY)
    sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)

    print(f"Listening on {group}:{port} (encrypted). Press Ctrl+C to stop.")

    while True:
        data, addr = sock.recvfrom(65535)
        try:
            pkt = parse_packet(data)
            pkt_type = pkt.get("type")
            username = pkt.get("username")
            body = decrypt_body(passphrase, pkt)
        except Exception:
            continue

        if pkt_type == "JOIN":
            print(f"* {username} {body.get('text','joined')}")
        elif pkt_type == "LEAVE":
            print(f"* {username} {body.get('text','left')}")
        elif pkt_type == "CHAT":
            print(f"{username}: {body.get('text','')}")


if __name__ == "__main__":
    main()

