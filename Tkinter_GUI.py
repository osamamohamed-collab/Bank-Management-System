import tkinter as tk
from tkinter import ttk, messagebox
from Bank_Management_System_Project import BankManagementSystem, Customer, Employee, SavingAccount, CheckingAccount

# ==================== MAIN APP ====================
class BankGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Bank Management System")
        self.root.geometry("900x600")
        
        
        self.bank = BankManagementSystem()
        
        # Tabs
        self.tab_control = ttk.Notebook(root)
        
        # عمل Tabs لكل قسم
        self.customer_tab = ttk.Frame(self.tab_control)
        self.employee_tab = ttk.Frame(self.tab_control)
        self.account_tab = ttk.Frame(self.tab_control)
        self.transaction_tab = ttk.Frame(self.tab_control)
        
        self.tab_control.add(self.customer_tab, text="Customers")
        self.tab_control.add(self.employee_tab, text="Employees")
        self.tab_control.add(self.account_tab, text="Accounts")
        self.tab_control.add(self.transaction_tab, text="Transactions")
        
        self.tab_control.pack(expand=1, fill="both")
        
        # إعداد كل Tab
        self.setup_customer_tab()
        self.setup_employee_tab()
        self.setup_account_tab()
        self.setup_transaction_tab()

    # ==================== CUSTOMER TAB ====================
    def setup_customer_tab(self):
        frame = self.customer_tab
        
        # Labels & Entries
        tk.Label(frame, text="Customer Name").grid(row=0, column=0, padx=5, pady=5)
        self.cust_name_entry = tk.Entry(frame)
        self.cust_name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(frame, text="Customer ID").grid(row=1, column=0, padx=5, pady=5)
        self.cust_id_entry = tk.Entry(frame)
        self.cust_id_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(frame, text="Contact Info").grid(row=2, column=0, padx=5, pady=5)
        self.cust_contact_entry = tk.Entry(frame)
        self.cust_contact_entry.grid(row=2, column=1, padx=5, pady=5)
        
        # Buttons
        tk.Button(frame, text="Add Customer", command=self.add_customer).grid(row=3, column=0, padx=5, pady=10)
        tk.Button(frame, text="View Customer", command=self.view_customer).grid(row=3, column=1, padx=5, pady=10)
        tk.Button(frame, text="Remove Customer", command=self.remove_customer).grid(row=4, column=0, padx=5, pady=10)
        tk.Button(frame, text="List Customers", command=self.list_customers).grid(row=4, column=1, padx=5, pady=10)
        
        # Output
        self.cust_output = tk.Text(frame, width=80, height=15)
        self.cust_output.grid(row=5, column=0, columnspan=4, padx=5, pady=10)
    
    def add_customer(self):
        name = self.cust_name_entry.get()
        cid = self.cust_id_entry.get()
        contact = self.cust_contact_entry.get()
        if not name or not cid:
            messagebox.showerror("Error", "Name and ID are required")
            return
        customer = Customer(name, cid, contact)
        self.bank.add_customer(customer)
        messagebox.showinfo("Success", f"Customer {name} added.")
        self.cust_name_entry.delete(0, tk.END)
        self.cust_id_entry.delete(0, tk.END)
        self.cust_contact_entry.delete(0, tk.END)
    
    def view_customer(self):
        cid = self.cust_id_entry.get()
        customer = self.bank.get_customer(cid)
        self.cust_output.delete("1.0", tk.END)
        if customer:
            self.cust_output.insert(tk.END, customer.show_info())
        else:
            self.cust_output.insert(tk.END, "Customer not found.")
    
    def remove_customer(self):
        cid = self.cust_id_entry.get()
        success = self.bank.remove_customer(cid)
        if success:
            messagebox.showinfo("Success", "Customer removed.")
        else:
            messagebox.showerror("Error", "Customer not found.")
    
    def list_customers(self):
        with self.bank._connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT customer_id, name FROM customers")
            rows = cur.fetchall()
            self.cust_output.delete("1.0", tk.END)
            self.cust_output.insert(tk.END, "All Customers:\n")
            for r in rows:
                self.cust_output.insert(tk.END, f"{r[0]} -> {r[1]}\n")
    
    # ==================== EMPLOYEE TAB ====================
    def setup_employee_tab(self):
        frame = self.employee_tab
        
        tk.Label(frame, text="Employee Name").grid(row=0, column=0, padx=5, pady=5)
        self.emp_name_entry = tk.Entry(frame)
        self.emp_name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(frame, text="Employee ID").grid(row=1, column=0, padx=5, pady=5)
        self.emp_id_entry = tk.Entry(frame)
        self.emp_id_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(frame, text="Contact Info").grid(row=2, column=0, padx=5, pady=5)
        self.emp_contact_entry = tk.Entry(frame)
        self.emp_contact_entry.grid(row=2, column=1, padx=5, pady=5)
        
        tk.Label(frame, text="Role").grid(row=3, column=0, padx=5, pady=5)
        self.emp_role_entry = tk.Entry(frame)
        self.emp_role_entry.grid(row=3, column=1, padx=5, pady=5)
        
        tk.Label(frame, text="Salary").grid(row=4, column=0, padx=5, pady=5)
        self.emp_salary_entry = tk.Entry(frame)
        self.emp_salary_entry.grid(row=4, column=1, padx=5, pady=5)
        
        tk.Button(frame, text="Add Employee", command=self.add_employee).grid(row=5, column=0, padx=5, pady=10)
        tk.Button(frame, text="View Employee", command=self.view_employee).grid(row=5, column=1, padx=5, pady=10)
        tk.Button(frame, text="Remove Employee", command=self.remove_employee).grid(row=6, column=0, padx=5, pady=10)
        tk.Button(frame, text="List Employees", command=self.list_employees).grid(row=6, column=1, padx=5, pady=10)
        
        self.emp_output = tk.Text(frame, width=80, height=15)
        self.emp_output.grid(row=7, column=0, columnspan=4, padx=5, pady=10)
    
    def add_employee(self):
        try:
            name = self.emp_name_entry.get()
            eid = self.emp_id_entry.get()
            contact = self.emp_contact_entry.get()
            role = self.emp_role_entry.get()
            salary = float(self.emp_salary_entry.get())
            emp = Employee(name, eid, contact, role, salary)
            self.bank.add_employee(emp)
            messagebox.showinfo("Success", f"Employee {name} added.")
            self.emp_name_entry.delete(0, tk.END)
            self.emp_id_entry.delete(0, tk.END)
            self.emp_contact_entry.delete(0, tk.END)
            self.emp_role_entry.delete(0, tk.END)
            self.emp_salary_entry.delete(0, tk.END)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
    
    def view_employee(self):
        eid = self.emp_id_entry.get()
        emp = self.bank.get_employee(eid)
        self.emp_output.delete("1.0", tk.END)
        if emp:
            self.emp_output.insert(tk.END, emp.show_info())
        else:
            self.emp_output.insert(tk.END, "Employee not found.")
    
    def remove_employee(self):
        eid = self.emp_id_entry.get()
        success = self.bank.remove_employee(eid)
        if success:
            messagebox.showinfo("Success", "Employee removed.")
        else:
            messagebox.showerror("Error", "Employee not found.")
    
    def list_employees(self):
        with self.bank._connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT employee_id, name, role FROM employees")
            rows = cur.fetchall()
            self.emp_output.delete("1.0", tk.END)
            self.emp_output.insert(tk.END, "All Employees:\n")
            for r in rows:
                self.emp_output.insert(tk.END, f"{r[0]} -> {r[1]} ({r[2]})\n")
    
    # ==================== ACCOUNT TAB ====================
    def setup_account_tab(self):
        frame = self.account_tab
        
        tk.Label(frame, text="Account Number").grid(row=0, column=0, padx=5, pady=5)
        self.acc_num_entry = tk.Entry(frame)
        self.acc_num_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(frame, text="Owner Customer ID").grid(row=1, column=0, padx=5, pady=5)
        self.acc_owner_entry = tk.Entry(frame)
        self.acc_owner_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(frame, text="Account Type (saving/checking)").grid(row=2, column=0, padx=5, pady=5)
        self.acc_type_entry = tk.Entry(frame)
        self.acc_type_entry.grid(row=2, column=1, padx=5, pady=5)
        
        tk.Label(frame, text="Initial Balance").grid(row=3, column=0, padx=5, pady=5)
        self.acc_balance_entry = tk.Entry(frame)
        self.acc_balance_entry.grid(row=3, column=1, padx=5, pady=5)
        
        tk.Label(frame, text="Interest Rate (for Saving)").grid(row=4, column=0, padx=5, pady=5)
        self.acc_interest_entry = tk.Entry(frame)
        self.acc_interest_entry.grid(row=4, column=1, padx=5, pady=5)
        
        # Buttons
        tk.Button(frame, text="Add Account", command=self.add_account).grid(row=5, column=0, padx=5, pady=10)
        tk.Button(frame, text="View Account Info", command=self.view_account).grid(row=5, column=1, padx=5, pady=10)
        tk.Button(frame, text="Deposit", command=self.deposit_account).grid(row=6, column=0, padx=5, pady=10)
        tk.Button(frame, text="Withdraw", command=self.withdraw_account).grid(row=6, column=1, padx=5, pady=10)
        tk.Button(frame, text="List Accounts", command=self.list_accounts).grid(row=7, column=0, padx=5, pady=10)
        
        self.acc_output = tk.Text(frame, width=80, height=15)
        self.acc_output.grid(row=8, column=0, columnspan=4, padx=5, pady=10)
    
    def add_account(self):
        try:
            acc_num = self.acc_num_entry.get()
            owner_id = self.acc_owner_entry.get()
            acc_type = self.acc_type_entry.get().lower()
            balance = float(self.acc_balance_entry.get() or 0)
            interest = float(self.acc_interest_entry.get() or 0)
            owner = self.bank.get_customer(owner_id)
            if not owner:
                messagebox.showerror("Error", "Owner not found.")
                return
            if acc_type == "saving":
                acc = SavingAccount(acc_num, balance, owner, interest)
            else:
                acc = CheckingAccount(acc_num, balance, owner)
            self.bank.add_account(acc)
            messagebox.showinfo("Success", f"{acc_type.capitalize()} account added.")
        except ValueError:
            messagebox.showerror("Error", "Invalid input for balance or interest.")
    
    def view_account(self):
        acc_num = self.acc_num_entry.get()
        acc = self.bank.get_account(acc_num)
        self.acc_output.delete("1.0", tk.END)
        if acc:
            self.acc_output.insert(tk.END, acc.get_info())
        else:
            self.acc_output.insert(tk.END, "Account not found.")
    
    def deposit_account(self):
        try:
            acc_num = self.acc_num_entry.get()
            amount = float(self.acc_balance_entry.get())
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be positive")
                return
            self.bank.record_transaction(acc_num, "deposit", amount)
            messagebox.showinfo("Success", f"{amount} deposited.")
        except ValueError:
            messagebox.showerror("Error", "Invalid amount")
    
    def withdraw_account(self):
        try:
            acc_num = self.acc_num_entry.get()
            amount = float(self.acc_balance_entry.get())
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be positive")
                return
            account = self.bank.get_account(acc_num)
            if not account:
                messagebox.showerror("Error", "Account not found")
                return
            if account.get_balance() < amount:
                messagebox.showerror("Error", "رصيدك غير كاف")
                return
            self.bank.record_transaction(acc_num, "withdraw", amount)
            messagebox.showinfo("Success", f"{amount} withdrawn.")
        except ValueError:
            messagebox.showerror("Error", "Invalid amount")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def list_accounts(self):
        with self.bank._connect() as conn:
            cur = conn.cursor()
            cur.execute("SELECT account_number, balance FROM accounts")
            rows = cur.fetchall()
            self.acc_output.delete("1.0", tk.END)
            self.acc_output.insert(tk.END, "All Accounts:\n")
            for r in rows:
                self.acc_output.insert(tk.END, f"{r[0]} -> Balance: {r[1]}\n")
    
    # ==================== TRANSACTION TAB ====================
    def setup_transaction_tab(self):
        frame = self.transaction_tab
        
        tk.Label(frame, text="Account Number").grid(row=0, column=0, padx=5, pady=5)
        self.tx_acc_entry = tk.Entry(frame)
        self.tx_acc_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Button(frame, text="View Transactions", command=self.view_transactions).grid(row=1, column=0, padx=5, pady=10)
        
        self.tx_output = tk.Text(frame, width=80, height=25)
        self.tx_output.grid(row=2, column=0, columnspan=4, padx=5, pady=10)
    
    def view_transactions(self):
        acc_num = self.tx_acc_entry.get()
        txs = self.bank.get_transactions(acc_num)
        self.tx_output.delete("1.0", tk.END)
        if txs:
            for tx in txs:
                self.tx_output.insert(tk.END, f"{tx['date']} | {tx['tx_type']} | {tx['amount']} | Balance: {tx['balance_after']} | Note: {tx['note']}\n")
        else:
            self.tx_output.insert(tk.END, "No transactions found.")

# ==================== RUN APP ====================
if __name__ == "__main__":
    root = tk.Tk()
    app = BankGUI(root)
    root.mainloop()