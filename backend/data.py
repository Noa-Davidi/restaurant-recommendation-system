import pandas as pd

class DataLoader:
    def __init__(self, menu_path, orders_path, customers_path):
        """
        Constructor for DataLoader
        :param menu_path: Path to the menu CSV file
        :param orders_path: Path to the orders CSV file
        :param customers_path: Path to the customers CSV file
        """
        self.menu_path = menu_path
        self.orders_path = orders_path
        self.customers_path = customers_path

    def load_menu_data(self):
        "קריאת קובץ התפריט"
        return pd.read_csv(self.menu_path, encoding='utf-8-sig')

    def load_orders_data(self):
        """קריאת קובץ ההזמנות"""
        return pd.read_csv(self.orders_path, encoding='utf-8-sig')

    def load_customers_data(self):
        """קריאת קובץ הלקוחות."""
        return pd.read_csv(self.customers_path, encoding='utf-8-sig')

