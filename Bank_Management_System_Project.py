from abc import ABC, abstractmethod
from datetime import datetime
import sqlite3

# =================== PERSON ===================
class Person(ABC):
    def __init__(self, name, person_id, contact_info):
        self._name = name
        self._person_id = person_id
        self._contact_info = contact_info

    def get_name(self):
        return self._name

    def get_person_id(self):
        return self._person_id

    def get_contact_info(self):
        return self._contact_info

    @abstractmethod
    def show_info(self):
        pass

# =================== CUSTOMER ===================
class Customer(Person):
    def __init__(self, name, customer_id, contact_info, tier="Regular"):
        super().__init__(name, customer_id, contact_info)
        self._accounts = []
        self._tier = tier

    def add_account(self, account):
        self._accounts.append(account)

    def remove_account(self, account_number):
        for account in self._accounts:
            if account.get_account_number() == account_number:
                self._accounts.remove(account)
                return True
        return False

    def get_accounts(self):
        return self._accounts

    def update_contact(self, new_contact):
        self._contact_info = new_contact

    def set_tier(self, new_tier):
        self._tier = new_tier

    def get_tier(self):
        return self._tier

    def show_info(self):
        return f"Customer: {self._name} | ID: {self._person_id} | Contact: {self._contact_info} | Tier: {self._tier} | Accounts: {len(self._accounts)}"

# =================== EMPLOYEE ===================
class Employee(Person):
    _ROLE_PERMISSIONS = {
        "Teller": ["deposit", "withdraw", "view_customer"],
        "Manager": ["deposit", "withdraw", "view_customer", "create_account", "close_account", "approve_loan", "manage_employees"],
        "Admin": ["deposit", "withdraw", "view_customer", "create_account", "close_account", "approve_loan", "manage_employees", "system_settings", "full_access"]
    }

    def __init__(self, name, person_id, contact_info, role, salary):
        super().__init__(name, person_id, contact_info)
        if role not in Employee._ROLE_PERMISSIONS:
            raise ValueError("Invalid Role!")
        self._role = role
        self._salary = salary

    def set_role(self, new_role):
        if new_role not in Employee._ROLE_PERMISSIONS:
            raise ValueError("Invalid Role!")
        self._role = new_role

    def get_role(self):
        return self._role

    def set_salary(self, amount):
        self._salary = amount

    def get_salary(self):
        return self._salary

    def get_permission(self):
        return Employee._ROLE_PERMISSIONS[self._role]

    def has_permission(self, action):
        return action in Employee._ROLE_PERMISSIONS[self._role]

    def show_info(self):
        return f"Employee: {self._name} | Role: {self._role} | Salary: {self._salary}"

# =================== ACCOUNT ===================
class Account(ABC):
    def __init__(self, account_number, balance, owner):
        self._account_number = account_number
        self._balance = balance
        self._owner = owner
        self._transactions = []

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        self._balance += amount
        return self._balance

    @abstractmethod
    def withdraw(self, amount):
        pass

    def get_balance(self):
        return self._balance

    def get_owner(self):
        return self._owner

    def get_account_number(self):
        return self._account_number

    @abstractmethod
    def add_transaction(self, trans_type, amount, note=""):
        pass

    def get_transactions(self):
        return self._transactions

    @abstractmethod
    def get_info(self):
        pass

# =================== SAVING ACCOUNT ===================
class SavingAccount(Account):
    def __init__(self, account_number, balance, owner, interest_rate):
        super().__init__(account_number, balance, owner)
        self._interest_rate = interest_rate

    def withdraw(self, amount):
        if self._balance < amount:
            return "رصيدك غير كاف"
        self._balance -= amount
        return self._balance

    def apply_interest(self):
        self._balance += self._balance * self._interest_rate
        return self._balance

    def add_transaction(self, trans_type, amount, note=""):
        if trans_type == "deposit":
            self.deposit(amount)
        elif trans_type == "withdraw":
            self.withdraw(amount)

        transaction = {
            "type": trans_type,
            "amount": amount,
            "balance_after": self._balance,
            "note": note,
            "date": datetime.now()
        }
        self._transactions.append(transaction)

    def get_info(self):
        return f"""
===== Saving Account Info =====
Account number: {self._account_number}
Balance: {self._balance}
Owner: {self._owner.get_name() if isinstance(self._owner, Customer) else self._owner}
Interest rate: {self._interest_rate}
Transactions: {self._transactions}
==============================
"""

# =================== CHECKING ACCOUNT ===================
class CheckingAccount(Account):
    def __init__(self, account_number, balance, owner, over_draft_limit=1000, monthly_fee=20, daily_limit=5000):
        super().__init__(account_number, balance, owner)
        self._over_draft_limit = over_draft_limit
        self._monthly_fee = monthly_fee
        self._daily_limit = daily_limit
        self._daily_used = 0

    def withdraw(self, amount, note=""):
        if self._daily_used + amount > self._daily_limit:
            raise ValueError("Daily withdraw limit exceeded!")
        if self._balance - amount < -self._over_draft_limit:
            raise ValueError("Overdraft limit exceeded!")
        self._balance -= amount
        self._daily_used += amount
        self.add_transaction("withdraw", amount, note)
        return self._balance

    def deposit(self, amount):
        super().deposit(amount)
        self.add_transaction("deposit", amount)

    def add_transaction(self, trans_type, amount, note=""):
        transaction = {
            "type": trans_type,
            "amount": amount,
            "balance_after": self._balance,
            "note": note,
            "date": datetime.now()
        }
        self._transactions.append(transaction)

    def apply_monthly_fee(self):
        if self._balance - self._monthly_fee < -self._over_draft_limit:
            raise ValueError("Cannot apply fee: overdraft limit will be exceeded.")
        self._balance -= self._monthly_fee
        self.add_transaction("fee", self._monthly_fee, "Monthly checking fee")

    def reset_daily_limit(self):
        self._daily_used = 0

    def get_info(self):
        return f"""
===== Checking Account Info =====
Account number: {self._account_number}
Balance: {self._balance}
Owner: {self._owner.get_name() if isinstance(self._owner, Customer) else self._owner}
Daily limit: {self._daily_limit}
Daily used: {self._daily_used}
Overdraft limit: {self._over_draft_limit}
Transactions: {self._transactions}
==============================
"""

# =================== TRANSACTION ===================
class Transaction():
    def __init__(self, trans_type, amount, balance_after, note=""):
        self._trans_type = trans_type
        self._amount = amount
        self._balance_after = balance_after
        self._note = note
        self._date = datetime.now()

    def transaction_info(self):
        return f"""
===== Transaction Info =====
Date: {self._date}
Transaction_type: {self._trans_type}
Amount: {self._amount}
Balance_after: {self._balance_after}
Note: {self._note}
==============================
"""




DB_PATH = "bank_system.db"

def init_db(db_path=DB_PATH):
    """Create tables if they don't exist."""
    with sqlite3.connect(db_path) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        cur = conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            contact_info TEXT,
            tier TEXT
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            employee_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            contact_info TEXT,
            role TEXT,
            salary REAL
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            account_number TEXT PRIMARY KEY,
            balance REAL NOT NULL,
            owner_id TEXT NOT NULL,
            type TEXT NOT NULL,            -- 'saving' أو 'checking'
            interest_rate REAL,
            over_draft_limit REAL,
            monthly_fee REAL,
            daily_limit REAL,
            daily_used REAL DEFAULT 0,
            FOREIGN KEY(owner_id) REFERENCES customers(customer_id)
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            tx_id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_number TEXT NOT NULL,
            tx_type TEXT NOT NULL,
            amount REAL NOT NULL,
            balance_after REAL NOT NULL,
            note TEXT,
            date TEXT NOT NULL,
            FOREIGN KEY(account_number) REFERENCES accounts(account_number)
        )
        """)

class BankManagementSystem:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        init_db(self.db_path)

    # ------------------- Helper -------------------
    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    # ------------------- CUSTOMERS -------------------
    def add_customer(self, customer):
        """Insert or update a customer (customer is Customer object)."""
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT OR REPLACE INTO customers (customer_id, name, contact_info, tier)
                VALUES (?, ?, ?, ?)
            """, (customer.get_person_id(), customer.get_name(), customer.get_contact_info(), customer.get_tier()))
            return True

    def get_customer(self, customer_id):
        """Return a Customer object or None."""
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))
            row = cur.fetchone()
            if not row:
                return None
            
            return Customer(row["name"], row["customer_id"], row["contact_info"], row["tier"])

    def remove_customer(self, customer_id):
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM customers WHERE customer_id = ?", (customer_id,))
            return cur.rowcount > 0

    def list_customers(self):
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT customer_id, name FROM customers")
            rows = cur.fetchall()
            print("\n===== ALL CUSTOMERS =====")
            for r in rows:
                print(f"{r[0]} -> {r[1]}")
            print("==========================\n")

    # ------------------- EMPLOYEES -------------------
    def add_employee(self, employee):
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT OR REPLACE INTO employees (employee_id, name, contact_info, role, salary)
                VALUES (?, ?, ?, ?, ?)
            """, (employee.get_person_id(), employee.get_name(), employee.get_contact_info(), employee.get_role(), employee.get_salary()))
            return True

    def get_employee(self, employee_id):
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("SELECT * FROM employees WHERE employee_id = ?", (employee_id,))
            row = cur.fetchone()
            if not row:
                return None
            
            return Employee(row["name"], row["employee_id"], row["contact_info"], row["role"], row["salary"])

    def remove_employee(self, employee_id):
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM employees WHERE employee_id = ?", (employee_id,))
            return cur.rowcount > 0

    def list_employees(self):
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT employee_id, name, role FROM employees")
            rows = cur.fetchall()
            print("\n===== ALL EMPLOYEES =====")
            for r in rows:
                print(f"{r[0]} -> {r[1]} ({r[2]})")
            print("==========================\n")

    # ------------------- ACCOUNTS -------------------
    def add_account(self, account):
        """
        account must be SavingAccount or CheckingAccount.
        owner must be a Customer object (so we can get owner_id).
        """
        owner = account.get_owner()
        if not isinstance(owner, Customer):
            raise ValueError("Account owner must be a Customer object (with get_person_id).")

        acc_type = "saving" if isinstance(account, SavingAccount) else "checking"
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT OR REPLACE INTO accounts
                (account_number, balance, owner_id, type, interest_rate, over_draft_limit, monthly_fee, daily_limit, daily_used)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                account.get_account_number(),
                account.get_balance(),
                owner.get_person_id(),
                acc_type,
                getattr(account, "_interest_rate", None),
                getattr(account, "_over_draft_limit", None),
                getattr(account, "_monthly_fee", None),
                getattr(account, "_daily_limit", None),
                getattr(account, "_daily_used", 0)
            ))
            return True

    def get_account(self, account_number):
        """Return an Account object (SavingAccount or CheckingAccount) with transactions loaded."""
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("SELECT * FROM accounts WHERE account_number = ?", (account_number,))
            row = cur.fetchone()
            if not row:
                return None
            owner = self.get_customer(row["owner_id"])
            if row["type"] == "saving":
                acct = SavingAccount(row["account_number"], row["balance"], owner, row["interest_rate"])
            else:
                acct = CheckingAccount(
                    row["account_number"], row["balance"], owner,
                    over_draft_limit=row["over_draft_limit"],
                    monthly_fee=row["monthly_fee"],
                    daily_limit=row["daily_limit"]
                )
                acct._daily_used = row["daily_used"]
            # load transactions
            cur.execute("SELECT tx_type, amount, balance_after, note, date FROM transactions WHERE account_number = ? ORDER BY tx_id", (account_number,))
            txs = cur.fetchall()
            for tx in txs:
                acct._transactions.append({
                    "type": tx["tx_type"],
                    "amount": tx["amount"],
                    "balance_after": tx["balance_after"],
                    "note": tx["note"],
                    "date": tx["date"]
                })
            return acct

    def remove_account(self, account_number):
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM accounts WHERE account_number = ?", (account_number,))
            return cur.rowcount > 0

    def list_accounts(self):
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT account_number, balance FROM accounts")
            rows = cur.fetchall()
            print("\n===== ALL ACCOUNTS =====")
            for r in rows:
                print(f"{r[0]} -> Balance: {r[1]}")
            print("==========================\n")

    # ------------------- TRANSACTIONS -------------------
    def record_transaction(self, account_number, tx_type, amount, note=""):
        """
        Update account balance and insert a transaction row.
        tx_type: 'deposit', 'withdraw', 'fee', ...
        """
        with self._connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT balance, daily_used FROM accounts WHERE account_number = ?", (account_number,))
            row = cur.fetchone()
            if not row:
                raise ValueError("Account not found")

            current_balance = row[0]
            daily_used = row[1] if row[1] is not None else 0

            
            if tx_type == "deposit":
                new_balance = current_balance + amount
            elif tx_type == "withdraw":
                if current_balance < amount:
                    raise ValueError ("رصيدك غير كاف")
                new_balance = current_balance - amount
                daily_used = daily_used + amount
            elif tx_type == "fee":
                new_balance = current_balance - amount
            else:
                
                new_balance = current_balance + amount

        
            cur.execute("UPDATE accounts SET balance = ?, daily_used = ? WHERE account_number = ?", (new_balance, daily_used, account_number))

            # insert transaction
            cur.execute("""
                INSERT INTO transactions (account_number, tx_type, amount, balance_after, note, date)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (account_number, tx_type, amount, new_balance, note, datetime.now().isoformat()))

            return {"account_number": account_number, "tx_type": tx_type, "amount": amount, "balance_after": new_balance}

    def get_transactions(self, account_number, limit=None):
        with self._connect() as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            q = "SELECT tx_id, tx_type, amount, balance_after, note, date FROM transactions WHERE account_number = ? ORDER BY tx_id DESC"
            if limit:
                q += " LIMIT ?"
                cur.execute(q, (account_number, limit))
            else:
                cur.execute(q, (account_number,))
            rows = cur.fetchall()
            return [dict(r) for r in rows]
   
   

           


if __name__ == "__main__":
    
    b = BankManagementSystem()

    
    c = Customer("Osama", "C001", "osama@example.com")
    b.add_customer(c)
    b.list_customers()


    s = SavingAccount("A100", 1000.0, c, 0.03)
    b.add_account(s)

    
    b.record_transaction("A100", "deposit", 200, "Initial deposit")
    b.record_transaction("A100", "withdraw", 150, "ATM withdrawal")

    
    acct = b.get_account("A100")
    print(acct.get_info())

    
    txs = b.get_transactions("A100", limit=5)
    print("Last transactions:", txs)
            
                

                






        
