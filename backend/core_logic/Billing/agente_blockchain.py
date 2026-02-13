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
# בקרו בקישורים לעיל למידע נוסף על המפתח.
################################################################################

# agente inteligente + blockchain simple

import hashlib
import time
import random

# --------- BLOQUE DE BLOCKCHAIN ---------
class Block:
    def __init__(self, index, previous_hash, transactions, timestamp=None):
        self.index = index
        self.previous_hash = previous_hash
        self.transactions = transactions
        self.timestamp = timestamp or time.time()
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = f"{self.index}{self.previous_hash}{self.transactions}{self.timestamp}"
        return hashlib.sha256(block_string.encode()).hexdigest()


# --------- BLOCKCHAIN ---------
class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, "0", ["Genesis Block"])

    def get_last_block(self):
        return self.chain[-1]

    def add_block(self, transactions):
        last_block = self.get_last_block()
        new_block = Block(len(self.chain), last_block.hash, transactions)
        self.chain.append(new_block)


# --------- AGENTE ---------
class TransactionAgent:
    def __init__(self, blockchain, threshold=1000):
        self.blockchain = blockchain
        self.threshold = threshold  # monto máximo antes de marcar como sospechoso

    def perceive(self, transaction):
        """Recibe una transacción simulada"""
        return transaction

    def think(self, transaction):
        """Evalúa si es válida o sospechosa"""
        amount = transaction["amount"]
        if amount > self.threshold:
            return "suspicious"
        return "valid"

    def act(self, transaction, decision):
        """Decide qué hacer con la transacción"""
        if decision == "valid":
            self.blockchain.add_block([transaction])
            print(f" Transacción añadida al blockchain: {transaction}")
        else:
            print(f"Transacción sospechosa detectada: {transaction}")

    def handle_transaction(self, transaction):
        data = self.perceive(transaction)
        decision = self.think(data)
        self.act(data, decision)


# --------- DEMO ---------
if __name__ == "__main__":
    # Crear blockchain y agente
    blockchain = Blockchain()
    agent = TransactionAgent(blockchain, threshold=1000)

    # Simular 5 transacciones
    print("\n--- Simulación de transacciones ---")
    for i in range(1, 6):
        tx = {
            "id": i,
            "from": f"user_{random.randint(1,5)}",
            "to": f"user_{random.randint(6,10)}",
            "amount": random.randint(100, 2000)
        }
        agent.handle_transaction(tx)
        time.sleep(1)

    # Mostrar blockchain resultante
    print("\n--- Blockchain generado ---")
    for block in blockchain.chain:
        print(f"Block {block.index}: {block.transactions}, Hash: {block.hash[:10]}...")
