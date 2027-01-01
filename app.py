import getpass
import os
import sys
from typing import Optional

from models import User
from repository import StorageRepository
from bank_service import BankService

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def pause():
    input("\nPress [Enter] to continue...")

class TerminalBankApp:
    def __init__(self):
        self.repo = StorageRepository()
        self.bank = BankService(self.repo)
        self.current_user: Optional[User] = None

    def run(self):
        """Main application lifecycle loop."""
        while True:
            if not self.current_user:
                self.guest_menu()
            else:
                self.dashboard_menu()

#Unauthenticated
    def guest_menu(self):
        clear_screen()
        print("=" * 50)
        print("              TERMINAL BANK NIGERIA                 ")
        print("=" * 50)
        print("  1. Create New Account (Sign Up)")
        print("  2. Sign In to Existing Account")
        print("  3. Verify Account (OTP Activation)")
        print("  0. Exit")
        print("=" * 50)

        choice = input("Select an option (0-3): ").strip()
        if choice == "1":
            self.handle_signup()
        elif choice == "2":
            self.handle_signin()
        elif choice == "3":
            self.handle_verify_email()
        elif choice == "0":
            print("\nThank you for banking with us. Goodbye!")
            sys.exit(0)
        else:
            print("Invalid option. Please choose between 0 and 3.")
            pause()

    def handle_signup(self):
        clear_screen()
        print("=== NEW ACCOUNT REGISTRATION] ===")
        full_name = input("Enter Full Name: ").strip()
        while len(full_name) < 2:
            print("Full name is required.")
            full_name = input("Enter Full Name: ").strip()

        email = input("Enter Email Address: ").strip().lower()
        while "@" not in email or "." not in email:
            print("Please enter a valid email address.")
            email = input("Enter Email Address: ").strip().lower()

        phone = input("Enter 11-digit Phone Number: ").strip()
        while len(phone) < 11 or not phone.isdigit():
            print("Phone must be 11 numeric digits.")
            phone = input("Enter 11-digit Phone Number: ").strip()

        while True:
            password = getpass.getpass("Enter Password (min 6 characters): ").strip()
            if len(password) < 6:
                print("Password must be at least 6 characters.")
                continue
            confirm = getpass.getpass("Confirm Password: ").strip()
            if password != confirm:
                print("Passwords do not match. Try again.")
                continue
            break

        success, message, _ = self.bank.register_user(full_name, email, phone, password)
        print("\n" + message)
        pause()

    def handle_signin(self):
        clear_screen()
        print("=== SIGN IN ===")
        email = input("Enter Email: ").strip().lower()
        password = getpass.getpass("Enter Password: ").strip()

        success, message, user = self.bank.authenticate(email, password)
        if success:
            self.current_user = user
            print(f"\n Welcome back, {user.full_name}!")
        else:
            print(f"\n {message}")
        pause()

    def handle_verify_email(self):
        clear_screen()
        print("=== ACTIVATE / VERIFY ACCOUNT ===")
        email = input("Enter Email Address: ").strip().lower()
        otp = input("Enter 6-digit OTP Code: ").strip()

        success, message = self.bank.verify_account(email, otp)
        print("\n" + message)
        pause()

#authenticated
    def dashboard_menu(self):
        clear_screen()
        u = self.current_user
        print("=" * 50)
        print(f"  DASHBOARD | Welcome, {u.full_name}")
        print(f"  Account: {u.account_number} | Balance: ₦{u.balance:,.2f}")
        print("=" * 50)
        print("  1. Send Money (Transfer)")
        print("  2. Deposit Money (Add Funds)")
        print("  3. Check Balance")
        print("  4. View Account Statement / History")
        print("  5. Set / Change Transaction PIN")
        print("  6. My Profile Details")
        print("  7. Sign Out")
        print("  0. Exit")
        print("=" * 50)

        choice = input("Select an option (0-7): ").strip()
        if choice == "1":
            self.handle_transfer()
        elif choice == "2":
            self.handle_deposit()
        elif choice == "3":
            self.handle_check_balance()
        elif choice == "4":
            self.handle_view_history()
        elif choice == "5":
            self.handle_set_pin()
        elif choice == "6":
            self.handle_view_profile()
        elif choice == "7":
            self.current_user = None
            print("\n Successfully signed out.")
            pause()
        elif choice == "0":
            print("\nThank you for banking with us. Goodbye!")
            sys.exit(0)
        else:
            print("Invalid option. Please select 0 through 7.")
            pause()

    def handle_transfer(self):
        clear_screen()
        print("=== SEND MONEY / TRANSFER ===")
        if not self.current_user.pin_hash:
            print("You have not set a transaction PIN yet.")
            print("Please navigate to option 5 on your Dashboard to set a PIN before transferring funds.")
            pause()
            return

        recipient_acc = input("Enter Recipient 10-digit Account Number: ").strip()
        recipient = self.repo.find_user_by_account(recipient_acc)

        if not recipient:
            print("Account number not found. Please verify the account number.")
            pause()
            return

        if recipient.id == self.current_user.id:
            print("You cannot transfer funds to yourself.")
            pause()
            return

        print(f"👤 Recipient Name: {recipient.full_name}")

        amount_str = input(f"Enter Amount to send (Available: ₦{self.current_user.balance:,.2f}): ₦").strip()
        try:
            amount = float(amount_str)
        except ValueError:
            print("Invalid amount. Digits only.")
            pause()
            return

        pin = getpass.getpass("Enter your 4-digit Transaction PIN: ").strip()

        # Execute safe transfer via BankService
        success, message = self.bank.transfer_money(self.current_user, recipient_acc, amount, pin)
        print("\n" + message)
        pause()

    def handle_deposit(self):
        clear_screen()
        print("--- [DEPOSIT MONEY] ---")
        amount_str = input("Enter amount to deposit: ₦").strip()
        try:
            amount = float(amount_str)
        except ValueError:
            print("Invalid amount format.")
            pause()
            return

        success, message = self.bank.deposit(self.current_user, amount)
        print("\n" + message)
        pause()

    def handle_check_balance(self):
        clear_screen()
        print("=" * 40)
        print("          ACCOUNT BALANCE               ")
        print("=" * 40)
        print(f"Account Name  : {self.current_user.full_name}")
        print(f"Account Number: {self.current_user.account_number}")
        print(f"Active Balance: ₦{self.current_user.balance:,.2f}")
        print("=" * 40)
        pause()

    def handle_view_history(self):
        clear_screen()
        print("=" * 65)
        print("                    TRANSACTION STATEMENT                        ")
        print("=" * 65)
        txs = self.bank.get_statement(self.current_user)
        if not txs:
            print("No transactions recorded on this account yet.")
        else:
            print(f"{'Date':<20} {'Type':<10} {'Amount (₦)':<14} {'Description'}")
            print("-" * 65)
            for t in reversed(txs):  
                sign = "+" if t.recipient_account == self.current_user.account_number else "-"
                formatted_amount = f"{sign}₦{t.amount:,.2f}"
                print(f"{t.timestamp:<20} {t.transaction_type:<10} {formatted_amount:<14} {t.description}")
        print("=" * 65)
        pause()

    def handle_set_pin(self):
        clear_screen()
        print("--- [SET / CHANGE TRANSACTION PIN] ---")
        pin = getpass.getpass("Enter New 4-digit PIN: ").strip()
        confirm = getpass.getpass("Confirm New 4-digit PIN: ").strip()

        if pin != confirm:
            print("PINs do not match.")
            pause()
            return

        success, message = self.bank.set_transaction_pin(self.current_user, pin)
        print("\n" + message)
        pause()

    def handle_view_profile(self):
        clear_screen()
        u = self.current_user
        print("=" * 40)
        print("             USER PROFILE               ")
        print("=" * 40)
        print(f"User ID        : {u.id}")
        print(f"Full Name      : {u.full_name}")
        print(f"Email          : {u.email}")
        print(f"Phone Number   : {u.phone}")
        print(f"Account Number : {u.account_number}")
        print(f"Email Verified : {'Yes' if u.is_verified else 'No'}")
        print(f"PIN Configured : {'Yes' if u.pin_hash else 'No'}")
        print(f"Member Since   : {u.created_at[:10]}")
        print("=" * 40)
        pause()


if __name__ == "__main__":
    app = TerminalBankApp()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user. Exiting safely...")
        sys.exit(0)
