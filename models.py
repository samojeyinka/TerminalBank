from datetime import datetime
import hashlib
import uuid

def hash_secret(secret: str) -> str:
    return hashlib.sha256(secret.encode("utf-8")).hexdigest()

class User:
    def __init__(
        self,
        id: int,
        full_name: str,
        email: str,
        phone: str,
        password_hash: str,
        account_number: str,
        balance: float = 0.0,
        pin_hash: str = None,
        activation_code: str = None,
        email_verified_at: str = None,
        created_at: str = None,
        updated_at: str = None,
    ):
        self.id = id
        self.full_name = full_name
        self.email = email.lower().strip()
        self.phone = phone.strip()
        self.password_hash = password_hash
        self.account_number = str(account_number)
        self.balance = float(balance)
        self.pin_hash = pin_hash
        self.activation_code = str(activation_code) if activation_code else None
        self.email_verified_at = email_verified_at
        self.created_at = created_at or datetime.now().isoformat()
        self.updated_at = updated_at or datetime.now().isoformat()

    @property
    def is_verified(self) -> bool:
        return self.email_verified_at is not None

    def verify_password(self, plain_password: str) -> bool:
        return hash_secret(plain_password) == self.password_hash

    def verify_pin(self, plain_pin: str) -> bool:
        if not self.pin_hash:
            return False
        return hash_secret(plain_pin) == self.pin_hash

    def set_pin(self, plain_pin: str):
        self.pin_hash = hash_secret(plain_pin)
        self.updated_at = datetime.now().isoformat()

    def deposit(self, amount: float):
        if amount < 50:
            raise ValueError("Deposit amount must be 50 naira and above.")
        self.balance += amount
        self.updated_at = datetime.now().isoformat()


    def withdraw(self, amount: float):
        if amount < 50:
            raise ValueError("Withdrawal amount must be 50 naira and above.")
        if self.balance < amount:
            raise ValueError("Insufficient balance.")
        self.balance -= amount
        self.updated_at = datetime.now().isoformat()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "phone": self.phone,
            "password_hash": self.password_hash,
            "account_number": self.account_number,
            "balance": self.balance,
            "pin_hash": self.pin_hash,
            "activation_code": self.activation_code,
            "email_verified_at": self.email_verified_at,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        password_hash = data.get("password_hash")
        if not password_hash and "password" in data:
            password_hash = hash_secret(str(data["password"]))

        pin_hash = data.get("pin_hash")
        if not pin_hash and data.get("pin"):
            pin_hash = hash_secret(str(data["pin"]))

        return cls(
            id=data["id"],
            full_name=data["full_name"],
            email=data["email"],
            phone=data["phone"],
            password_hash=password_hash,
            account_number=str(data["account_number"]),
            balance=float(data.get("balance", 0.0)),
            pin_hash=pin_hash,
            activation_code=data.get("activation_code"),
            email_verified_at=data.get("email_verified_at"),
            created_at=data.get("created_at"),
            updated_at=data.get("updated_at"),
        )


class Transaction:
    def __init__(
        self,
        transaction_type: str,
        amount: float,
        sender_account: str,
        recipient_account: str,
        description: str = "",
        transaction_id: str = None,
        timestamp: str = None,
    ):
        self.transaction_id = transaction_id or str(uuid.uuid4())[:8].upper()
        self.transaction_type = transaction_type  
        self.amount = float(amount)
        self.sender_account = str(sender_account)
        self.recipient_account = str(recipient_account)
        self.description = description
        self.timestamp = timestamp or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self) -> dict:
        return {
            "transaction_id": self.transaction_id,
            "transaction_type": self.transaction_type,
            "amount": self.amount,
            "sender_account": self.sender_account,
            "recipient_account": self.recipient_account,
            "description": self.description,
            "timestamp": self.timestamp,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Transaction":
        return cls(
            transaction_id=data.get("transaction_id"),
            transaction_type=data["transaction_type"],
            amount=data["amount"],
            sender_account=data["sender_account"],
            recipient_account=data["recipient_account"],
            description=data.get("description", ""),
            timestamp=data.get("timestamp"),
        )
