import re
import string
import datetime
import hashlib
import json
import os
import pickle
import random


class User:
    def __init__(self, full_name: str, email: str, password: str):
        name_pattern = r'[a-zA-Z]+ [a-zA-Z]+'

        if not re.fullmatch(name_pattern, full_name.strip()):
            raise ValueError('Wrong format: please enter "<your name> <your family name>"')

        self.full_name = ' '.join(list(map(lambda n: (n.lower()).capitalize(), full_name.split())))

        basic_email_pattern = r'^[a-z0-9._-]+@[a-z0-9.-]+[a-z0-9]\.*[a-z]{2,}$'

        if not re.fullmatch(basic_email_pattern, email.strip()):
            raise ValueError('Wrong format: invalid email used')

        self.email = email.strip()

        password_criterias = {
            'at_least_one_capital': False,
            'at_least_one_lowercase': False,
            'at_least_one_digit': False,
            'at_least_one_special': False,
        }

        if len(password) < 8 or len(password) > 32 or ' ' in password:
            raise ValueError('Wrong format: length of password can not be less than 8 characters and can not exceed 32 characters. It can not contain spaces')

        upper = set(string.ascii_uppercase)
        lower = set(string.ascii_lowercase)
        digits = set(string.digits)
        specials = set(string.punctuation)

        for char in password:
            if char in upper:
                password_criterias['at_least_one_capital'] = True
            elif char in lower:
                password_criterias['at_least_one_lowercase'] = True
            elif char in digits:
                password_criterias['at_least_one_digit'] = True
            elif char in specials:
                password_criterias['at_least_one_special'] = True

        if any(not password_criterias[c] for c in password_criterias):
            raise ValueError(f'Password must contain: uppercase, lowercase, digit, and special character')

        self._password_hashed = hashlib.sha256(password.encode()).hexdigest()

        self._sign_up_date = datetime.datetime.now()
        self._status_logged_in = True
        self._password_trials = 3
        self._user_blocked = False
        self._has_checking_acc = False
        self._has_savings_acc = False

    def __str__(self):
        return f'Full name: {self.full_name}, email address: {self.email}, sign up date: {self._sign_up_date}'

    def log_in(self, log_in_password: str):
        if self.is_blocked():
            print('For security reasons your user profile was blocked. Contact support')
            return

        if self.is_authenticated():
            print('You are logged in already')
            return

        if not self._check_password(log_in_password):
            self._password_trials -= 1
            print(f'Wrong password entered. Tries left: {self._password_trials}')

            if self._password_trials == 0:
                self._user_blocked = True
                print('For security reasons your user profile was blocked. To restore access to it please contact support')
        else:
            self._status_logged_in = True
            self._password_trials = 3
            print('You have logged in successfully')

    def log_out(self):
        if not self.is_authenticated():
            print('You are logged out already')
            return

        self._status_logged_in = False
        print('You have logged out successfully')

    def _check_password(self, password_attempt: str):
        return hashlib.sha256(password_attempt.encode()).hexdigest() == self._password_hashed

    def is_authenticated(self):
        return self._status_logged_in

    def is_blocked(self):
        return self._user_blocked


class Account:
    def __init__(self, owner: User):
        self.owner = owner
        self._balance = 0
        self._transactions = []

        if not os.path.exists('ids.pkl'):
            self.id = random.randint(1000000000000000, 10000000000000000)
            ids_pickle = pickle.dumps({self.id})

            with open('ids.pkl', 'wb') as f:
                f.write(ids_pickle)
        else:
            with open('ids.pkl', 'rb') as f:
                data = pickle.loads(f.read())

            id_added = False

            while not id_added:
                new_id = random.randint(1000000000000000, 10000000000000000)

                if new_id not in data:
                    self.id = new_id
                    data.add(self.id)
                    ids_pickle = pickle.dumps(data)

                    with open('ids.pkl', 'wb') as f:
                        f.write(ids_pickle)
                    id_added = True

    def __str__(self):
        if self._check_authenticity():
            return f'Owner: {self.owner}, balance: {self._balance}, transactions: {self._transactions}'
        print('Access denied')
        return None

    def deposit(self, sum_to_deposit: float):
        if self._check_authenticity():
            self._balance += sum_to_deposit
            new_transaction = Transaction(self.id, 'DEPOSIT', sum_to_deposit)
            new_transaction.save_to_json()
            print('Deposit successful')
            return
        print('Access denied')

    def withdraw(self, sum_to_withdraw: float):
        if self._check_authenticity():
            if sum_to_withdraw <= self._balance:
                self._balance -= sum_to_withdraw
                print(f'Funds were withdrawn. Your overdraft limit now: {self._overdraft_limit}')
                return
            print('Insufficient funds')
            return
        print('Access denied')

    def get_balance(self):
        if self._check_authenticity():
            return self._balance
        print('Access denied')
        return None

    def get_transactions(self):
        if self._check_authenticity():
            return self._transactions
        print('Access denied')
        return None

    def _check_authenticity(self):
        return self.owner.is_authenticated()


class CheckingAccount(Account):
    def __init__(self, owner: User):
        if owner._has_checking_acc:
            raise ValueError('User has an active checking account')

        super().__init__(owner)
        self._overdraft_limit = 1000
        owner._has_checking_acc = True

    def withdraw(self, sum_to_withdraw: float):
        if self._check_authenticity():
            if sum_to_withdraw <= self._balance:
                self._balance -= sum_to_withdraw
                print(f'Funds were withdrawn. Your overdraft limit now: {self._overdraft_limit}')
                return
            else:
                overdraft = sum_to_withdraw - self._balance
                if self._overdraft_limit >= overdraft:
                    self._balance = 0
                    self._overdraft_limit -= overdraft
                    print(f'Funds were withdrawn. Your overdraft limit now: {self._overdraft_limit}')

            print('Insufficient funds')
            return
        print('Access denied')


class SavingsAccount(Account):
    def __init__(self, owner: User):
        if owner._has_savings_acc:
            raise ValueError('User has an active savings account')

        super().__init__(owner)
        self.interest_rate = 0.05
        owner._has_savings_acc = True

    def apply_interest(self):
        if self._check_authenticity():
            self._balance *= (1 + self.interest_rate)
            print(f'Interest {self.interest_rate * 100} % was applied')
            return
        print('Access denied')


class Transaction:
    def __init__(self, source_acc: int, transaction_type: str, amount: float):
        self.source_acc = source_acc

        if not os.path.exists('last_transaction_id.txt'):
            self.id = 0
        else:
            with open('last_transaction_id.txt', 'r') as f:
                self.id = int(f.read()) + 1

        with open('last_transaction_id.txt', 'w') as f:
            f.write(str(self.id))

        self.transaction_type = transaction_type
        self.amount = amount
        self.timestamp = datetime.datetime.now()

    def __str__(self):
        return f'[{self.timestamp}] Transaction {self.id}: {self.amount} {self.transaction_type}'

    def save_to_json(self):
        data = {
            "transaction_id": self.id,
            "source_account_id": self.source_acc,
            "timestamp": str(self.timestamp),
            "transaction_type": self.transaction_type,
            "amount": self.amount
        }

        if not os.path.exists('transactions.json'):
            with open('transactions.json', 'w', encoding='utf-8') as f:
                json.dump([data], f, ensure_ascii=False, indent=4)
        else:
            with open('transactions.json', 'r', encoding='utf-8') as f:
                data_loaded = json.load(f)

            data_loaded.append(data)

            with open('transactions.json', 'w', encoding='utf-8') as f:
                json.dump(data_loaded, f, ensure_ascii=False, indent=4)