import json
import os
from typing import List, Optional
from models import User, Transaction

class StorageRepository:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.users_file = os.path.join(data_dir, "users.json")
        self.tx_file = os.path.join(data_dir, "transactions.json")
        os.makedirs(self.data_dir, exist_ok=True)

    def _safe_read_json(self, file_path: str) -> list:
        if not os.path.exists(file_path):
            return []
        if os.path.getsize(file_path) == 0:
            return []
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, list) else [data]
        except (json.JSONDecodeError, IOError):
            return []

    def _safe_write_json(self, file_path: str, data: list):
        temp_file = f"{file_path}.tmp"
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(temp_file, file_path)

    #persist users
    def load_users(self) -> List[User]:
        raw_list = self._safe_read_json(self.users_file)
        return [User.from_dict(d) for d in raw_list]

    def save_users(self, users: List[User]):
        raw_list = [u.to_dict() for u in users]
        self._safe_write_json(self.users_file, raw_list)

    def find_user_by_id(self, user_id: int) -> Optional[User]:
        for u in self.load_users():
            if u.id == user_id:
                return u
        return None

    def find_user_by_email(self, email: str) -> Optional[User]:
        clean = email.strip().lower()
        for u in self.load_users():
            if u.email == clean:
                return u
        return None

    def find_user_by_account(self, account_no: str) -> Optional[User]:
        clean = str(account_no).strip()
        for u in self.load_users():
            if u.account_number == clean:
                return u
        return None

    def update_user(self, updated_user: User):
        users = self.load_users()
        found = False
        for i, u in enumerate(users):
            if u.id == updated_user.id:
                users[i] = updated_user
                found = True
                break
        if not found:
            users.append(updated_user)
        self.save_users(users)

    def get_next_user_id(self) -> int:
        users = self.load_users()
        if not users:
            return 1
        return max(u.id for u in users) + 1

    # persist transaction
    def record_transaction(self, tx: Transaction):
        raw_list = self._safe_read_json(self.tx_file)
        raw_list.append(tx.to_dict())
        self._safe_write_json(self.tx_file, raw_list)

    def get_account_transactions(self, account_no: str) -> List[Transaction]:
        raw_list = self._safe_read_json(self.tx_file)
        acc = str(account_no).strip()
        result = []
        for d in raw_list:
            if d.get("sender_account") == acc or d.get("recipient_account") == acc:
                result.append(Transaction.from_dict(d))
        return result

