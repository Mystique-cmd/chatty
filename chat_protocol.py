import base64
import hashlib
import json
import os
from dataclasses import dataclass
from typing import Any, Dict, Literal, Optional, Tuple

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

PacketType = Literal["JOIN", "LEAVE", "CHAT"]


def derive_key(passphrase: str) -> bytes:
    # Deterministic 32-byte key from passphrase.
    return hashlib.sha256(passphrase.encode("utf-8")).digest()


def b64e(b: bytes) -> str:
    return base64.b64encode(b).decode("ascii")


def b64d(s: str) -> bytes:
    return base64.b64decode(s.encode("ascii"))


def encrypt_dict(passphrase: str, plaintext_dict: Dict[str, Any]) -> Dict[str, str]:
    key = derive_key(passphrase)
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)  # recommended size for AES-GCM
    plaintext = json.dumps(plaintext_dict, separators=(",", ":")).encode("utf-8")
    ciphertext = aesgcm.encrypt(nonce, plaintext, associated_data=None)
    # ciphertext includes tag at the end
    return {"nonce": b64e(nonce), "ciphertext": b64e(ciphertext)}


def decrypt_dict(passphrase: str, enc: Dict[str, str]) -> Dict[str, Any]:
    key = derive_key(passphrase)
    aesgcm = AESGCM(key)
    nonce = b64d(enc["nonce"])
    ciphertext = b64d(enc["ciphertext"])
    plaintext = aesgcm.decrypt(nonce, ciphertext, associated_data=None)
    return json.loads(plaintext.decode("utf-8"))


def make_packet(packet_type: PacketType, username: str, passphrase: str, body: Dict[str, Any]) -> bytes:
    enc = encrypt_dict(passphrase, body)
    pkt = {"type": packet_type, "username": username, "enc": enc}
    return json.dumps(pkt, separators=(",", ":")).encode("utf-8")


def parse_packet(data: bytes) -> Dict[str, Any]:
    return json.loads(data.decode("utf-8"))


def decrypt_body(passphrase: str, pkt: Dict[str, Any]) -> Dict[str, Any]:
    return decrypt_dict(passphrase, pkt["enc"])  

