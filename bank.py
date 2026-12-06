import gradio as gr
# ======================= Model =======================
class InsufficientFundsError(Exception):
    """Raised when withdrawing more than the available balance."""
 
 
class BankAccount:
    account_count = 0  # static variable
 
    def __init__(self, name: str, email: str, balance: float = 0):
        name, email = name.strip(), email.strip()
        if not name:
            raise ValueError("Name cannot be empty.")
        if "@" not in email or "." not in email:
            raise ValueError("Please enter a valid email.")
 
        self.name = name
        self.email = email
        self._balance = 0.0
        self.balance = balance  # goes through the setter (validation)
        BankAccount.account_count += 1
 
    @property
    def balance(self) -> float:
        return self._balance
 
    @balance.setter
    def balance(self, value: float):
        if value < 0:
            raise ValueError("Balance cannot be negative.")
        self._balance = float(value)
 
    def deposit(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Deposit amount must be greater than zero.")
        self._balance += amount
        return self._balance
 
    def withdraw(self, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be greater than zero.")
        if amount > self._balance:
            raise InsufficientFundsError("Insufficient funds.")
        self._balance -= amount
        return self._balance
 
    def __str__(self):
        return f"{self.name} ({self.email}) - Balance: {self._balance:,.2f}"
 
 
# ======================= Helpers =======================
def table_data(accounts):
    return [[a.name, a.email, f"{a.balance:,.2f}"] for a in accounts]
 
 
def dropdown_update(accounts, value=None):
    choices = [(f"{i + 1}. {a.name} ({a.email})", i) for i, a in enumerate(accounts)]
    return gr.Dropdown(choices=choices, value=value)
 
 
def get_account(accounts, idx):
    if idx is None:
        raise gr.Error("Please select an account first.")
    return accounts[idx]
 
 
# ======================= Actions =======================
def create_account(name, email, balance, accounts):
    try:
        account = BankAccount(name, email, balance or 0)
    except ValueError as e:
        raise gr.Error(str(e))
 
    accounts = accounts + [account]
    status = (f"✅ Account created for **{account.name}**. "
              f"Total accounts: {BankAccount.account_count}")
    # state, table, dropdown, status, then clear the three input fields
    return (accounts, table_data(accounts),
            dropdown_update(accounts, value=len(accounts) - 1),
            status, "", "", 0)
 
 
def make_transaction(method_name, verb):
    def action(idx, amount, accounts):
        account = get_account(accounts, idx)
        if amount is None:
            raise gr.Error("Please enter an amount.")
        try:
            new_balance = getattr(account, method_name)(amount)
        except (ValueError, InsufficientFundsError) as e:
            raise gr.Error(str(e))
        status = f"✅ {verb} {amount:,.2f}. New balance: **{new_balance:,.2f}**"
        return table_data(accounts), status, None
    return action
 
 
def show_details(idx, accounts):
    account = get_account(accounts, idx)
    return (f"### Account Information\n"
            f"- **Account Holder:** {account.name}\n"
            f"- **Email:** {account.email}\n"
            f"- **Balance:** {account.balance:,.2f}")
 
 
# ======================= GUI =======================
with gr.Blocks(title="Bank Account Manager") as demo:
    gr.Markdown("# 🏦 Bank Account Manager")
 
    accounts_state = gr.State([])  # each user session gets its own list
 
    with gr.Group():
        gr.Markdown("### Create Account")
        with gr.Row():
            name_in = gr.Textbox(label="Name")
            email_in = gr.Textbox(label="Email")
            balance_in = gr.Number(label="Initial Balance", value=0, minimum=0)
        create_btn = gr.Button("Create", variant="primary")
 
    accounts_table = gr.Dataframe(
        headers=["Name", "Email", "Balance"],
        value=[],
        interactive=False,
        label="Accounts",
    )
 
    with gr.Group():
        gr.Markdown("### Operations")
        with gr.Row():
            account_dd = gr.Dropdown(label="Select Account", choices=[])
            amount_in = gr.Number(label="Amount")
        with gr.Row():
            deposit_btn = gr.Button("Deposit")
            withdraw_btn = gr.Button("Withdraw")
            details_btn = gr.Button("Show Details")
 
    status_md = gr.Markdown("Ready.")
 
    create_btn.click(
        create_account,
        inputs=[name_in, email_in, balance_in, accounts_state],
        outputs=[accounts_state, accounts_table, account_dd,
                 status_md, name_in, email_in, balance_in],
    )
    deposit_btn.click(
        make_transaction("deposit", "Deposited"),
        inputs=[account_dd, amount_in, accounts_state],
        outputs=[accounts_table, status_md, amount_in],
    )
    withdraw_btn.click(
        make_transaction("withdraw", "Withdrew"),
        inputs=[account_dd, amount_in, accounts_state],
        outputs=[accounts_table, status_md, amount_in],
    )
    details_btn.click(
        show_details,
        inputs=[account_dd, accounts_state],
        outputs=status_md,
    )
 
 
if __name__ == "__main__":
    demo.launch()