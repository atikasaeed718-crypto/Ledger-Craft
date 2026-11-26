from abc import ABC, abstractmethod


# 1. INHERITANCE: Base class for Freelancer and Client
class Entity:
    def __init__(self, name, email="", address="", phone=""):
        self.name = name.strip() or "Unnamed"
        self.email = email.strip()
        self.address = address.strip()
        self.phone = phone.strip()


class Freelancer(Entity):
    def __init__(self, name, email="", address="", phone="", payment_info="", payment_link=""):
        super().__init__(name, email, address, phone)
        self.payment_info = payment_info.strip()
        self.payment_link = payment_link.strip()


class Client(Entity):
    def __init__(self, name, company="", email="", address=""):
        super().__init__(name, email, address)
        self.company = company.strip()


# 2. POLYMORPHISM (Strategy Pattern): Platform Fee Calculators
class FeeStrategy(ABC):
    @abstractmethod
    def calculate_gross(self, desired_net):
        pass

    @abstractmethod
    def label(self):
        pass


class DirectFee(FeeStrategy):
    def calculate_gross(self, desired_net):
        return desired_net

    def label(self):
        return "Direct Transfer (0%)"


class UpworkFee(FeeStrategy):
    def calculate_gross(self, desired_net):
        return desired_net / (1 - 0.10)  # Covers 10% platform fee

    def label(self):
        return "Upwork Fee Buffer (10%)"


class FiverrFee(FeeStrategy):
    def calculate_gross(self, desired_net):
        return desired_net / (1 - 0.20)  # Covers 20% platform fee

    def label(self):
        return "Fiverr Fee Buffer (20%)"


# 3. ENCAPSULATION: LineItem protects quantity & rate from invalid values
class LineItem:
    def __init__(self, description, quantity, rate):
        self.description = description.strip() or "Freelance Service"
        self.quantity = quantity
        self.rate = rate

    @property
    def quantity(self):
        return self.__quantity

    @quantity.setter
    def quantity(self, value):
        val = float(value)
        if val < 0:
            raise ValueError("Quantity cannot be negative.")
        self.__quantity = val

    @property
    def rate(self):
        return self.__rate

    @rate.setter
    def rate(self, value):
        val = float(value)
        if val < 0:
            raise ValueError("Rate cannot be negative.")
        self.__rate = val

    def total(self):
        return round(self.__quantity * self.__rate, 2)


# 4. COMPOSITION: Invoice owns Freelancer, Client, LineItems, and FeeStrategy
class Invoice:
    def __init__(self, invoice_number, issue_date, due_date, currency, freelancer, client):
        self.invoice_number = invoice_number
        self.issue_date = issue_date
        self.due_date = due_date
        self.currency = currency
        self.freelancer = freelancer
        self.client = client
        self.__items = []
        self.__tax_percent = 0.0
        self.__discount_percent = 0.0
        self.fee_strategy = DirectFee()
        self.notes = ""

    def add_item(self, item: LineItem):
        self.__items.append(item)

    @property
    def items(self):
        return list(self.__items)

    def set_adjustments(self, tax_percent=0.0, discount_percent=0.0):
        self.__tax_percent = max(0.0, float(tax_percent))
        self.__discount_percent = max(0.0, float(discount_percent))

    def subtotal(self):
        return round(sum(item.total() for item in self.__items), 2)

    def discount_amount(self):
        return round(self.subtotal() * (self.__discount_percent / 100), 2)

    def tax_amount(self):
        taxable = self.subtotal() - self.discount_amount()
        return round(taxable * (self.__tax_percent / 100), 2)

    def net_total(self):
        return round(self.subtotal() - self.discount_amount() + self.tax_amount(), 2)

    def grand_total(self):
        return round(self.fee_strategy.calculate_gross(self.net_total()), 2)

    def platform_fee_buffer(self):
        return round(self.grand_total() - self.net_total(), 2)
