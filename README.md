# Smart Banking System

Object-oriented banking system in Python with authentication and account management.

## Description

Test project demonstrating OOP principles: encapsulation, inheritance, and polymorphism. The system allows creating users, managing bank accounts, and conducting transactions with full logging.

## Features

- **User Management**
  - Registration with validation (email, password, name)
  - Password hashing (SHA-256)
  - Authentication system with account lockout after 3 failed attempts
  
- **Account Types**
  - `CheckingAccount` - current account with overdraft (limit 1000)
  - `SavingsAccount` - savings account with interest accrual (5%)
  
- **Operations**
  - Account deposit
  - Withdrawal
  - Balance inquiry
  - Transaction history
  
- **Security**
  - All financial operations require authentication
  - Hashed password storage
  - Access control for account operations

## Tech Stack

- Python 3.x
- Standard libraries: `hashlib`, `json`, `pickle`, `datetime`, `re` etc.

## Installation

```bash
git clone https://github.com/yourusername/smart-banking-system.git
cd smart-banking-system
python main.py
```

## Usage Example

```python
# Create user
user = User('John Smith', 'john@email.com', 'SecurePass123!')

# Create checking account
checking = CheckingAccount(user)

# Deposit funds
checking.deposit(1000)

# Withdraw
checking.withdraw(200)

# Check balance
print(checking.get_balance())

# Create savings account with interest
savings = SavingsAccount(user)
savings.deposit(5000)
savings.apply_interest()
```

## Project Structure

```
├── main.py           # Main file with all classes
├── ids.pkl           # Stored account IDs
├── transactions.json # Transaction log
└── last_transaction_id.txt # Transaction counter
```

## Classes

- `User` - user with authentication
- `Account` - base account class
- `CheckingAccount` - checking account with overdraft
- `SavingsAccount` - savings account with interest
- `Transaction` - transaction logging

## Future Development

- AI assistant for each account
- Financial analytics and recommendations
- Transfer between accounts
- Database integration (PostgreSQL/SQLite)
- RESTful API

## License

MIT