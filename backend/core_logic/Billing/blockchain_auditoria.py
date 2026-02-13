################################################################################
# AUTHOR / AUTOR: Helio David Espinosa Contreras
# LinkedIn: https://www.linkedin.com/in/hdecontable/
# GitHub: https://github.com/Helda21
#
# 🔷 ENGLISH 🔷
# This project was created by Helio David Espinosa Contreras.
# Visit the links above for more information about the developer.
#
# 🔷 ESPAÑOL 🔷
# Este proyecto fue creado por Helio David Espinosa Contreras.
# Visite los enlaces anteriores para más información sobre el desarrollador.
#
# 🔷 עברית - HEBREW 🔷
# פרויקט זה נוצר על ידי Helio David Espinosa Contreras.
# בקרו בקישורים לעיבל למידע נוסף על המפתח.
################################################################################

import hashlib, hmac, json, time, os
from typing import List, Dict, Any

SECRET_KEY = os.environ.get("LEDGER_SECRET", "cambia-esto-en-produccion")

def sha256(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()

def sign(s: str) -> str:
    return hmac.new(SECRET_KEY.encode(), s.encode(), hashlib.sha256).hexdigest()

class Block:
    def __init__(self, index: int, previous_hash: str, record: Dict[str, Any], ts=None):
        self.index = index
        self.previous_hash = previous_hash
        self.record = record
        self.timestamp = ts or time.time()
        payload = f"{self.index}|{self.previous_hash}|{json.dumps(self.record,sort_keys=True)}|{self.timestamp}"
        self.hash = sha256(payload)
        self.signature = sign(payload)

    def to_dict(self):
        return {
            "index": self.index, "previous_hash": self.previous_hash,
            "record": self.record, "timestamp": self.timestamp,
            "hash": self.hash, "signature": self.signature
        }

class BlockchainAudit:
    def __init__(self, storage_path="audit_log.jsonl"):
        self.path = storage_path
        self.chain: List[Block] = []
        self._load_or_init()

    def _load_or_init(self):
        if not os.path.exists(self.path):
            genesis = Block(0, "0", {"genesis": True})
            self.chain = [genesis]
            self._append(genesis)
        else:
            self.chain = []
            with open(self.path, "r", encoding="utf-8") as f:
                for line in f:
                    b = json.loads(line)
                    blk = Block(b["index"], b["previous_hash"], b["record"], b["timestamp"])
                    blk.hash = b["hash"]; blk.signature = b.get("signature")
                    self.chain.append(blk)

    def _append(self, block: Block):
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(block.to_dict(), ensure_ascii=False) + "\n")

    def last(self) -> Block:
        return self.chain[-1]

    def add_record(self, record: Dict[str, Any]) -> Block:
        prev = self.last()
        blk = Block(len(self.chain), prev.hash, record)
        self.chain.append(blk)
        self._append(blk)
        return blk

    def is_valid(self) -> bool:
        for i in range(1, len(self.chain)):
            prev, cur = self.chain[i-1], self.chain[i]
            payload = f"{cur.index}|{cur.previous_hash}|{json.dumps(cur.record,sort_keys=True)}|{cur.timestamp}"
            if cur.previous_hash != prev.hash: return False
            if sha256(payload) != cur.hash: return False
            if sign(payload) != cur.signature: return False
        return True