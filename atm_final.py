import tkinter as tk
import sqlite3
from datetime import datetime

#DATABASE
conn = sqlite3.connect("atm.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS accounts(
card TEXT PRIMARY KEY,
pin TEXT,
balance REAL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS transactions(
card TEXT,
type TEXT,
amount REAL,
date TEXT
)
""")

# Create account and force balance to 10 Crore
cursor.execute("INSERT OR IGNORE INTO accounts VALUES('123456789012','1234',100000000)")
cursor.execute("UPDATE accounts SET balance = 100000000 WHERE card='123456789012'")
conn.commit()

#FUNCTIONS

def update_screen(text):
    screen_var.set(text)

def verify_login():
    card = card_entry.get()
    pin = pin_entry.get()

    cursor.execute("SELECT * FROM accounts WHERE card=? AND pin=?", (card, pin))
    data = cursor.fetchone()

    if data:
        global current_card
        current_card = card
        login_frame.pack_forget()
        menu_frame.pack(fill="both", expand=True)
        update_screen("Login Successful\nSelect Transaction")
    else:
        update_screen("Invalid Card or PIN")

def get_balance():
    cursor.execute("SELECT balance FROM accounts WHERE card=?", (current_card,))
    return cursor.fetchone()[0]

def update_balance(new_balance):
    cursor.execute("UPDATE accounts SET balance=? WHERE card=?", (new_balance, current_card))
    conn.commit()

def record_transaction(t_type, amount):
    cursor.execute("INSERT INTO transactions VALUES(?,?,?,?)",
                   (current_card, t_type, amount, str(datetime.now())))
    conn.commit()

def balance_enquiry():
    bal = get_balance()
    update_screen(f"Current Balance\n₹ {bal}")

def withdraw():
    try:
        amount = float(amount_entry.get())
        bal = get_balance()

        if amount <= bal:
            new_bal = bal - amount
            update_balance(new_bal)
            record_transaction("Withdraw", amount)
            update_screen(f"Withdrawn ₹{amount}\nRemaining Balance ₹{new_bal}")
        else:
            update_screen("Insufficient Balance")
    except:
        update_screen("Enter valid amount")

def deposit():
    try:
        amount = float(amount_entry.get())
        bal = get_balance()

        new_bal = bal + amount
        update_balance(new_bal)
        record_transaction("Deposit", amount)
        update_screen(f"Deposited ₹{amount}\nBalance ₹{new_bal}")
    except:
        update_screen("Enter valid amount")

def press(num):
    amount_entry.insert(tk.END, str(num))

def clear():
    amount_entry.delete(0, tk.END)

#GUI

root = tk.Tk()
root.title("ATM Simulator")
root.geometry("1200x700")
root.configure(bg="black")

# ATM Screen
screen_var = tk.StringVar()
screen_var.set("Welcome to Python ATM")

screen = tk.Label(
    root,
    textvariable=screen_var,
    bg="darkgreen",
    fg="white",
    font=("Courier", 26),
    width=45,
    height=4
)
screen.pack(pady=20)

#LOGIN

login_frame = tk.Frame(root, bg="black")
login_frame.pack()

tk.Label(login_frame, text="Card Number", fg="white", bg="black",
font=("Arial",18)).pack()

card_entry = tk.Entry(login_frame, font=("Arial",18))
card_entry.pack(pady=10)

tk.Label(login_frame, text="PIN", fg="white", bg="black",
font=("Arial",18)).pack()

pin_entry = tk.Entry(login_frame, show="*", font=("Arial",18))
pin_entry.pack(pady=10)

tk.Button(login_frame,
text="LOGIN",
font=("Arial",18),
width=20,
bg="green",
fg="white",
command=verify_login).pack(pady=20)

#ATM MENU

menu_frame = tk.Frame(root, bg="black")

left_panel = tk.Frame(menu_frame, bg="black")
left_panel.pack(side="left", padx=120)

right_panel = tk.Frame(menu_frame, bg="black")
right_panel.pack(side="right", padx=120)

# Transaction Buttons
tk.Button(left_panel,
text="BALANCE ENQUIRY",
font=("Arial",18),
width=20,
height=2,
command=balance_enquiry).pack(pady=20)

tk.Button(left_panel,
text="WITHDRAW CASH",
font=("Arial",18),
width=20,
height=2,
command=withdraw).pack(pady=20)

tk.Button(left_panel,
text="DEPOSIT CASH",
font=("Arial",18),
width=20,
height=2,
command=deposit).pack(pady=20)

tk.Button(left_panel,
text="EXIT",
font=("Arial",18),
width=20,
height=2,
bg="red",
fg="white",
command=root.quit).pack(pady=20)

# Amount Entry
tk.Label(right_panel,
text="Enter Amount",
fg="white",
bg="black",
font=("Arial",20)).pack(pady=10)

amount_entry = tk.Entry(right_panel, font=("Arial",22), width=12)
amount_entry.pack(pady=10)

# Keypad
keypad = tk.Frame(right_panel, bg="black")
keypad.pack(pady=20)

numbers = [
(1,0,0),(2,0,1),(3,0,2),
(4,1,0),(5,1,1),(6,1,2),
(7,2,0),(8,2,1),(9,2,2),
(0,3,1)
]

for n,r,c in numbers:
    tk.Button(keypad,
    text=str(n),
    font=("Arial",18),
    width=5,
    height=2,
    command=lambda num=n: press(num)
    ).grid(row=r,column=c,padx=10,pady=10)

tk.Button(keypad,
text="CLEAR",
font=("Arial",16),
width=5,
height=2,
command=clear).grid(row=3,column=0,padx=10,pady=10)

root.mainloop()
