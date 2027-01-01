from datetime import datetime
import secrets
from typing import Tuple, Optional, List
from models import User, Transaction, hash_secret
from repository import StorageRepository

class BankService:
    def __init__(self, repo: StorageRepository):
        self.repo = repo

    def generate_account_number(self) -> str:
        while True:
            candidate = "".join(secrets.choice("0123456789") for _ in range(10))
            if not self.repo.find_user_by_account(candidate):
                return candidate

    def generate_otp(self) -> str:
        return "".join(secrets.choice("0123456789") for _ in range(6))

    def register_user(
        self, full_name: str, email: str, phone: str, password: str
    ) -> Tuple[bool, str, Optional[User]]:
        if self.repo.find_user_by_email(email):
            return False, "An account with this email already exists.", None

        user_id = self.repo.get_next_user_id()
        account_number = self.generate_account_number()
        otp = self.generate_otp()

        new_user = User(
            id=user_id,
            full_name=full_name,
            email=email,
            phone=phone,
            password_hash=hash_secret(password),
            account_number=account_number,
            balance=0.0,
            activation_code=otp,
        )

        users = self.repo.load_users()
        users.append(new_user)
        self.repo.save_users(users)

        return True, f"Registration successful! Your OTP code is: {otp}", new_user

    def verify_account(self, email: str, otp: str) -> Tuple[bool, str]:
        user = self.repo.find_user_by_email(email)
        if not user:
            return False, "No account found with this email."
        if user.is_verified:
            return True, "Account is already verified. You can log in."
        if str(user.activation_code) != str(otp).strip():
            return False, "Invalid activation code. Please check and try again."

        user.email_verified_at = datetime.now().isoformat()
        user.activation_code = None
        self.repo.update_user(user)
        return True, "Account verified successfully! You may now sign in."

    def authenticate(self, email: str, password: str) -> Tuple[bool, str, Optional[User]]:
        user = self.repo.find_user_by_email(email)
        if not user:
            return False, "Invalid email or password.", None
        if not user.verify_password(password):
            return False, "Invalid email or password.", None
        if not user.is_verified:
            return False, "Account is not verified. Please verify your OTP first.", None

        return True, "Login successful.", user

    def set_transaction_pin(self, user: User, pin: str) -> Tuple[bool, str]:
        if len(pin) != 4 or not pin.isdigit():
            return False, "PIN must be exactly 4 digits."
        user.set_pin(pin)
        self.repo.update_user(user)
        return True, "Transaction PIN configured successfully."

    def deposit(self, user: User, amount: float) -> Tuple[bool, str]:
        if amount < 50:
            return False, "Deposit amount must be 50 naira and above.."
        user.deposit(amount)
        self.repo.update_user(user)

        tx = Transaction(
            transaction_type="DEPOSIT",
            amount=amount,
            sender_account="EXTERNAL/CASH",
            recipient_account=user.account_number,
            description="Terminal Cash Deposit",
        )
        self.repo.record_transaction(tx)
        return True, f"Successfully deposited ₦{amount:,.2f}. New Balance: ₦{user.balance:,.2f}"

    def transfer_money(
        self, sender: User, recipient_account_no: str, amount: float, pin: str
    ) -> Tuple[bool, str]:
    
        if not sender.pin_hash:
            return False, "You have not set a transaction PIN. Please set it in Settings first."

        if not sender.verify_pin(pin):
            return False, "Incorrect transaction PIN."

        if amount < 50:
            return False, "Transfer amount must be 50 naira and above."

        if sender.balance < amount:
            return False, f"Insufficient funds. Your balance is ₦{sender.balance:,.2f}."

        if sender.account_number == str(recipient_account_no).strip():
            return False, "You cannot transfer money to your own account."

        recipient = self.repo.find_user_by_account(recipient_account_no)
        if not recipient:
            return False, f"Recipient account '{recipient_account_no}' not found."

        # Load fresh user list to ensure concurrency safety
        users = self.repo.load_users()
        sender_idx = None
        recipient_idx = None

        for i, u in enumerate(users):
            if u.id == sender.id:
                sender_idx = i
            if u.id == recipient.id:
                recipient_idx = i

        if sender_idx is None or recipient_idx is None:
            return False, "System error locating account balances."

        # Update in-memory objects
        users[sender_idx].withdraw(amount)
        users[recipient_idx].deposit(amount)

        # Atomically save all users back to disk
        self.repo.save_users(users)

        # Update current session user
        sender.balance = users[sender_idx].balance

        # Record transaction history
        tx = Transaction(
            transaction_type="TRANSFER",
            amount=amount,
            sender_account=sender.account_number,
            recipient_account=recipient.account_number,
            description=f"Transfer to {recipient.full_name}",
        )
        self.repo.record_transaction(tx)

        return True, (
            f"Success! Sent ₦{amount:,.2f} to {recipient.full_name} ({recipient.account_number}).\n"
            f"Remaining Balance: ₦{sender.balance:,.2f}"
        )

    def get_statement(self, user: User) -> List[Transaction]:
        return self.repo.get_account_transactions(user.account_number)
