"""
Модуль для работы с банковскими счетами.
"""

import json
from datetime import datetime
from collections import Counter


class BankAccount:
    """Базовый класс банковского счета."""

    def __init__(self, account_number, owner, initial_balance=0, currency="RUB", interest_rate=0.0):
        if not account_number or not owner:
            raise ValueError("Номер счета и владелец обязательны")
        if initial_balance < 0:
            raise ValueError("Начальный баланс не может быть отрицательным")

        self._account_number = account_number
        self._owner = owner
        self._balance = initial_balance
        self._currency = currency
        self._interest_rate = interest_rate
        self._transactions = []
        self._is_active = True
        self._created_date = datetime.now()

        if initial_balance > 0:
            self._add_transaction("DEPOSIT", initial_balance, "Начальный взнос")

        print(f"✅ Счет {account_number} создан для {owner}")

    def _add_transaction(self, trans_type, amount, description=""):
        self._transactions.append({
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "type": trans_type,
            "amount": amount,
            "balance_after": self._balance,
            "description": description
        })

    @property
    def balance(self):
        return self._balance

    @property
    def account_number(self):
        return self._account_number

    @property
    def owner(self):
        return self._owner

    @property
    def currency(self):
        return self._currency

    # Задание 1: Процентная ставка
    def set_interest_rate(self, rate):
        """Изменяет процентную ставку."""
        if 0 <= rate <= 100:
            self._interest_rate = rate
            print(f"📈 Ставка изменена: {rate}%")
            return True
        print("❌ Ставка должна быть от 0 до 100")
        return False

    def add_interest(self):
        """Начисляет проценты."""
        if not self._is_active:
            print("❌ Счет закрыт")
            return False
        if self._interest_rate <= 0:
            print("ℹ️ Ставка не установлена")
            return False

        interest = self._balance * (self._interest_rate / 100)
        self._balance += interest
        self._add_transaction("INTEREST", interest, f"Проценты {self._interest_rate}%")
        print(f"💰 Начислено процентов: {interest:.2f} {self._currency}")
        return True

    def deposit(self, amount, description=""):
        """Внесение денег."""
        if not self._is_active or amount <= 0:
            return False
        self._balance += amount
        self._add_transaction("DEPOSIT", amount, description)
        print(f"💰 Внесено: {amount:.2f} {self._currency}")
        return True

    def withdraw(self, amount, description=""):
        """Снятие денег."""
        if not self._is_active or amount <= 0 or amount > self._balance:
            print("❌ Ошибка операции")
            return False
        self._balance -= amount
        self._add_transaction("WITHDRAWAL", amount, description)
        print(f"💸 Снято: {amount:.2f} {self._currency}")
        return True

    def transfer(self, to_account, amount, description=""):
        """Перевод на другой счет."""
        if self.withdraw(amount, f"Перевод: {description}"):
            to_account.deposit(amount, f"Перевод от {self._owner}")
            print("🔄 Перевод выполнен")
            return True
        return False

    # Задание 3: Сохранение и загрузка
    def save_to_file(self, filename):
        """Сохраняет данные в JSON."""
        data = {
            "account_number": self._account_number,
            "owner": self._owner,
            "balance": self._balance,
            "currency": self._currency,
            "interest_rate": self._interest_rate,
            "is_active": self._is_active,
            "transactions": self._transactions
        }
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"💾 Сохранено в {filename}")

    def load_from_file(self, filename):
        """Загружает данные из JSON."""
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self._account_number = data["account_number"]
        self._owner = data["owner"]
        self._balance = data["balance"]
        self._currency = data["currency"]
        self._interest_rate = data["interest_rate"]
        self._is_active = data["is_active"]
        self._transactions = data["transactions"]
        print(f"📂 Загружено из {filename}")

    # Задание 4: Статистика
    def total_deposits(self):
        """Сумма всех пополнений."""
        total = sum(t["amount"] for t in self._transactions if t["type"] == "DEPOSIT")
        print(f"📊 Пополнения: {total:.2f} {self._currency}")
        return total

    def total_withdrawals(self):
        """Сумма всех снятий."""
        total = sum(t["amount"] for t in self._transactions if t["type"] == "WITHDRAWAL")
        print(f"📊 Снятия: {total:.2f} {self._currency}")
        return total

    def average_transaction(self):
        """Средняя сумма операции."""
        if not self._transactions:
            return 0
        avg = sum(t["amount"] for t in self._transactions) / len(self._transactions)
        print(f"📊 Средняя операция: {avg:.2f} {self._currency}")
        return avg

    def busiest_day(self):
        """День с наибольшим количеством операций."""
        if not self._transactions:
            return None
        days = Counter(t["date"][:10] for t in self._transactions)
        busiest = max(days.items(), key=lambda x: x[1])
        print(f"📊 Самый активный день: {busiest[0]} ({busiest[1]} операций)")
        return busiest[0]

    def display_info(self):
        """Информация о счете."""
        print(f"\n{'=' * 40}")
        print(f"Счет: {self._account_number}")
        print(f"Владелец: {self._owner}")
        print(f"Баланс: {self._balance:.2f} {self._currency}")
        print(f"Ставка: {self._interest_rate}%")
        print(f"Операций: {len(self._transactions)}")
        print(f"{'=' * 40}")


# Задание 2: Разные типы счетов
class SavingsAccount(BankAccount):
    """Сберегательный счет - лимит снятий."""

    def __init__(self, account_number, owner, initial_balance=0, currency="RUB", interest_rate=5.0, withdrawal_limit=3):
        super().__init__(account_number, owner, initial_balance, currency, interest_rate)
        self._withdrawal_limit = withdrawal_limit
        self._monthly_withdrawals = 0
        print(f"   Лимит снятий: {withdrawal_limit} в месяц")

    def withdraw(self, amount, description=""):
        if self._monthly_withdrawals >= self._withdrawal_limit:
            print(f"❌ Превышен лимит снятий ({self._withdrawal_limit})")
            return False
        result = super().withdraw(amount, description)
        if result:
            self._monthly_withdrawals += 1
        return result


class CreditAccount(BankAccount):
    """Кредитный счет - можно уходить в минус."""

    def __init__(self, account_number, owner, initial_balance=0, currency="RUB", credit_limit=10000, credit_rate=15.0):
        super().__init__(account_number, owner, initial_balance, currency, 0)
        self._credit_limit = credit_limit
        self._credit_rate = credit_rate
        print(f"   Кредитный лимит: {credit_limit} {currency}")

    def withdraw(self, amount, description=""):
        if not self._is_active or amount <= 0:
            return False
        if self._balance - amount < -self._credit_limit:
            print(f"❌ Превышен кредитный лимит")
            return False
        self._balance -= amount
        self._add_transaction("WITHDRAWAL", amount, description)
        print(f"💸 Снято: {amount:.2f} {self._currency}")
        return True


class DepositAccount(BankAccount):
    """Депозитный счет - нельзя снимать до срока."""

    def __init__(self, account_number, owner, initial_balance=0, currency="RUB", interest_rate=8.0, term_months=12):
        super().__init__(account_number, owner, initial_balance, currency, interest_rate)
        self._maturity_date = datetime.now().replace(month=datetime.now().month + term_months)
        print(f"   Срок до: {self._maturity_date.strftime('%Y-%m-%d')}")

    def withdraw(self, amount, description=""):
        if datetime.now() < self._maturity_date:
            print(f"❌ Депозит заморожен до {self._maturity_date.strftime('%Y-%m-%d')}")
            return False
        return super().withdraw(amount, description)


# Тестирование
if __name__ == "__main__":
    print("=" * 50)
    print("ТЕСТИРОВАНИЕ")
    print("=" * 50)

    # Задание 1
    print("\n--- Задание 1: Проценты ---")
    acc = BankAccount("001", "Иван", 10000, "RUB", 5.0)
    acc.add_interest()
    acc.set_interest_rate(7.0)
    acc.add_interest()
    acc.display_info()

    # Задание 2
    print("\n--- Задание 2: Сберегательный счет ---")
    savings = SavingsAccount("SAV001", "Петр", 50000, "RUB", 4.5, 2)
    savings.withdraw(1000, "Покупка")
    savings.withdraw(2000, "Кафе")
    savings.withdraw(500, "Еще")  # Ошибка - лимит

    print("\n--- Кредитный счет ---")
    credit = CreditAccount("CRD001", "Анна", 10000, "RUB", 50000)
    credit.withdraw(15000, "Техника")
    credit.display_info()

    print("\n--- Депозитный счет ---")
    deposit = DepositAccount("DEP001", "Сергей", 100000, "RUB", 9.0, 1)
    deposit.withdraw(10000)  # Ошибка - заморожен

    # Задание 3
    print("\n--- Задание 3: Сохранение/загрузка ---")
    test = BankAccount("TEST", "Тест", 5000)
    test.deposit(1000)
    test.save_to_file("account.json")

    new_acc = BankAccount("", "", 0)
    new_acc.load_from_file("account.json")
    new_acc.display_info()

    # Задание 4
    print("\n--- Задание 4: Статистика ---")
    stat = BankAccount("STAT", "Стат", 10000)
    stat.deposit(500)
    stat.deposit(200)
    stat.withdraw(150)
    stat.withdraw(300)
    stat.total_deposits()
    stat.total_withdrawals()
    stat.average_transaction()
    stat.busiest_day()
