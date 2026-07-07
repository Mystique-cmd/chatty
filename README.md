# Multicast Group Chat (UDP) + Encryption

This project provides:
1) **Encrypted multicast group chat** (real-time delivery, usernames, join/leave notifications)
2) A simple **multicast listener** (server-side “monitor” that decrypts and prints)
3) A **UDP broadcast sender** utility (separate from chat)

Encryption:
- Uses **AES-GCM** from `cryptography`
- Key is derived deterministically from `--key` (SHA256 of the passphrase)
- Packet format is handled by `chat_protocol.py`

---

## Files
- `multicastclient.py` — Interactive group chat client (JOIN/LEAVE + encrypted CHAT)
- `multicastserver.py` — Encrypted multicast listener that prints decrypted packets
- `chat_protocol.py` — Shared encrypted packet protocol
- `broadcast_sender.py` — UDP broadcast sender (broadcast, not multicast chat)

---

## Common Settings
- Default multicast group: `224.1.1.1`
- Default port: `5007`
- Use the **same** `--key` on all terminals/clients.

---

## 1) Test: Encrypted Chat Application (Multicast Group Chat)

Open **two terminals** (or more), and run a client in each.

### Terminal A
```bash
python3 multicastclient.py --username Alice --key secret123
```

### Terminal B
```bash
python3 multicastclient.py --username Bob --key secret123
```

### What you should see
- Each terminal prints a join notification, e.g.:
  - `* Alice joined`
  - `* Bob joined`
- Typing a message in one terminal shows on the other:
  - `Bob: hello`
- Typing `/quit` (or Ctrl+C) sends a leave notification:
  - `* Bob left`

Notes:
- The input loop sends packets on Enter.
- `/quit` exits cleanly.

---

## 2) Test: “Basic Server/Client” Communication (Encrypted Listener)

Run the listener in one terminal (optional monitor):

```bash
python3 multicastserver.py --key secret123
```

Then run one or more chat clients (`multicastclient.py`) as in Section 1.

### What you should see
- The server/monitor prints decrypted JOIN/LEAVE/CHAT events it receives.

---

## 3) Test: Broadcast Communication (Separate from Chat)

`broadcast_sender.py` sends UDP **broadcast** datagrams to a target host/port.

Example:
```bash
python3 broadcast_sender.py --host 255.255.255.255 --port 5007 --message "Test broadcast" --count 1
```

To receive broadcast traffic, you can use any UDP listener tool (e.g., a netcat command). For example:
```bash
nc -u -l 5007
```

---

## Troubleshooting
- Ensure all participants use the **same** `--key`.
- If multicast doesn’t work, check that multicast is allowed on your network and that all clients are on the same LAN.
- If you see no packets, verify you are using the same multicast group and port.

---

## Dependencies
Requires `cryptography`:
```bash
python3 -c "import cryptography; print(cryptography.__version__)"
```

If missing, install it:
```bash
pip3 install cryptography
```

