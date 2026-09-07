
import pandas as pd
from ExistingCustomer import ExistingCustomer
from newCustKNN import newCust
from data import DataLoader

class NewOrNot:
    def __init__(self, customers_file, orders_file, menu_file):
        data_loader = DataLoader(menu_file, orders_file, customers_file)
        self.menu_df = data_loader.load_menu_data()
        self.orders_df = data_loader.load_orders_data()
        self.customers_df = data_loader.load_customers_data()
        self.customers_df['mail'] = self.customers_df['mail'].apply(self.clean_email)
        self.orders_df['mail'] = self.orders_df['mail'].apply(self.clean_email)
        self.new_cust_model = newCust(self.customers_df, self.orders_df)
        self.existing_customer_model = ExistingCustomer(customers_file, orders_file, menu_file)

    @staticmethod
    def clean_email(email):
        import re
        return re.sub(r"[\'\"]", '', str(email)).replace('\n', '').replace('\r', '').replace('\ufeff', '').replace('\u200e', '').strip()

    def recommend_for_customer(self, customer_email):
        # ניקוי ואחידות מיילים
        customer_email = self.clean_email(customer_email).strip().lower()
        self.customers_df['mail'] = self.customers_df['mail'].astype(str).apply(self.clean_email).str.strip().str.lower()
        self.orders_df['mail'] = self.orders_df['mail'].astype(str).apply(self.clean_email).str.strip().str.lower()
    
        print("Looking for:", repr(customer_email))
        print("All mails after clean:", [repr(mail) for mail in self.customers_df['mail']])
    
        # בדיקה אם הלקוח קיים
        customer_row = self.customers_df[self.customers_df['mail'] == customer_email]
        if customer_row.empty:
            print("customer_row is empty!")
            return "Customer not found."
        else:
            print("customer_row found:", customer_row)
            print("Customers DataFrame:")
            print(self.customers_df[['mail']])
            print("Looking for:", customer_email)
    
        # בדיקה האם ללקוח יש היסטוריית קנייה
        if customer_email in self.orders_df['mail'].values:
            recommendations = self.existing_customer_model.get_recommendations(customer_email)
            return recommendations
        else:
            similar_customers = self.new_cust_model.find_similar_customers(customer_email, n_neighbors=7)
            recommended_dishes = self.new_cust_model.get_most_frequent_dishes(similar_customers, top_n=4)
            print("Recommended dishes:", recommended_dishes)
            if recommended_dishes:
                return recommended_dishes
            else:
                return "No similar customers found."
if __name__ == "__main__":
    new_or_not = NewOrNot("tmp2.csv", "order2.csv", "menu.csv")
    customer_email = "sdfghj.noa2@gmail.com"
    recommendations = new_or_not.recommend_for_customer(customer_email)
    print(f"Recommendations for {customer_email}: {recommendations}")