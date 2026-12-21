
import pandas as pd
from datetime import datetime
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

class newCust:
    """
    מחלקה למציאת לקוחות דומים באמצעות KNN והמלצה על מנות,
    תוך התחשבות בתכונות, עונה ושעה נוכחית.
    """
    def __init__(self, customers_df, orders_df):
        self.customers_df = customers_df.copy()
        self.orders_df = orders_df.copy()
        self.knn_model = None
        self.scaler = None
        self.preprocess_data()

    # def preprocess_data(self):
    #     today = datetime.today()
    #     # ניקוי ואחידות מיילים
    #     if 'mail' in self.customers_df.columns:
    #         self.customers_df['mail'] = self.customers_df['mail'].astype(str).str.strip().str.lower()
    #     if 'mail' in self.orders_df.columns:
    #         self.orders_df['mail'] = self.orders_df['mail'].astype(str).str.strip().str.lower()
    #     self.customers_df['age'] = self.customers_df['born_date'].apply(lambda x: today.year - datetime.strptime(x, '%d/%m/%Y').year)
    #     features = ['age', 'gender', 'eda', 'Country_of_origin', 'Profession']
    #     self.X = self.customers_df[features]
    #     self.scaler = StandardScaler()
    #     self.X_scaled = self.scaler.fit_transform(self.X)

    def preprocess_data(self):
        today = pd.Timestamp.today()

        # המרת תאריכי הלידה לתאריכים תקינים
        self.customers_df['born_date_parsed'] = pd.to_datetime(
            self.customers_df.get('born_date', pd.Series(index=self.customers_df.index)),
            dayfirst=True,
            errors='coerce'
        )

        # חישוב גיל
        self.customers_df['age'] = (
                today.year - self.customers_df['born_date_parsed'].dt.year
        )

        # התכונות שמשמשות את מודל KNN
        features = ['age', 'gender', 'eda', 'Country_of_origin', 'Profession']

        # המרת כל התכונות לערכים מספריים
        for feature in features:
            self.customers_df[feature] = pd.to_numeric(
                self.customers_df[feature], errors='coerce'
            )

            # השלמת ערכים חסרים באמצעות החציון
            median_value = self.customers_df[feature].median()
            self.customers_df[feature] = self.customers_df[feature].fillna(median_value)

        # שמירת הנתונים לאחר העיבוד
        self.X = self.customers_df[features].copy()

        # אתחול ואימון ה-Scaler
        self.scaler = StandardScaler()
        self.X_scaled = self.scaler.fit_transform(self.X)

        print("הנתונים עובדו בהצלחה.")
        print("מספר הלקוחות:", len(self.X))

        # אם צריך גיל כ-int ו/או למלא ערכים חסרים:
        # self.customers_df['age'] = self.customers_df['age'].fillna(-1).astype(int)

    def train_knn_model(self, n_neighbors=7):
        self.knn_model = NearestNeighbors(n_neighbors=n_neighbors, metric='euclidean')
        self.knn_model.fit(self.X_scaled)

    def find_similar_customers(self, email, n_neighbors=7):
        """
        מוצא את הלקוחות הדומים ביותר ללקוח לפי המייל שלו.
        """
        idx = self.customers_df[self.customers_df['mail'] == email].index
        if len(idx) == 0:
            print(f"לקוח עם מייל {email} לא נמצא במסד הנתונים.")
            return []
        idx = idx[0]
        features = ['age', 'gender', 'eda', 'Country_of_origin', 'Profession']
        new_customer = pd.DataFrame([self.customers_df.iloc[idx][features].values], columns=features)
        new_customer_scaled = self.scaler.transform(new_customer)
        self.train_knn_model(n_neighbors=len(self.customers_df))
        distances, indices = self.knn_model.kneighbors(new_customer_scaled, n_neighbors=n_neighbors)
        similar_indices = indices[0][1:]
        return self.customers_df.iloc[similar_indices]['mail'].tolist()
    def get_most_frequent_dishes(self, customer_mails, top_n=4):
        now = datetime.now()
        current_month = now.month
        current_hour = now.hour
        current_season = self.get_season(current_month)
        similar_customers_orders = self.orders_df[self.orders_df['mail'].isin(customer_mails)].copy()
        if similar_customers_orders.empty:
            print(f"לא נמצאה היסטוריית הזמנות ללקוחות הדומים.")
            return []
        similar_customers_orders['orderHour'] = pd.to_datetime(
            similar_customers_orders['orderHour'],
            format='mixed',
            errors='coerce'
        ).dt.hour
        similar_customers_orders['orderDate'] = pd.to_datetime(
            similar_customers_orders['orderDate'],
            format='mixed',
            dayfirst=True,
            errors='coerce'
        )
        recommended_dishes = []
        for index, row in similar_customers_orders.iterrows():
            dish = row['Name_of_the_dish']
            order_hour = row['orderHour']
            order_month = row['orderDate'].month
            order_season = self.get_season(order_month)
            if order_season == current_season and abs(order_hour - current_hour) <= 2:
                recommended_dishes.append(dish)
        # אם אין תוצאות – תחזיר את המנות הכי נפוצות בלי סינון
        if not recommended_dishes:
            print("לא נמצאו מנות מתאימות לעונה ולשעה, מחזיר את המנות הכי נפוצות של הלקוחות הדומים.")
            recommended_dishes = similar_customers_orders['Name_of_the_dish'].tolist()
        dish_counts = pd.Series(recommended_dishes).value_counts()
        most_frequent_dishes = dish_counts.nlargest(top_n).index.tolist()
        return most_frequent_dishes
    def get_season(self, month):
        if month in [12, 1, 2]:
            return "winter"
        elif month in [3, 4, 5]:
            return "spring"
        elif month in [6, 7, 8]:
            return "summer"
        elif month in [9, 10, 11]:
            return "autumn"
        else:
            return "unknown"

# דוגמה לשימוש
if __name__ == "__main__":
    customers_df = pd.read_csv("tmp2.csv")
    orders_df = pd.read_csv("order2.csv")
    cust_finder = newCust(customers_df, orders_df)

    # מציאת הלקוחות הדומים ביותר לפי מייל
    customer_email = "user10130@example.com"
    similar_customers = cust_finder.find_similar_customers(customer_email, n_neighbors=7)

    if similar_customers:
        print(f"הלקוחות הדומים ביותר ללקוח {customer_email} הם:")
        for similar_customer_mail in similar_customers:
            print(similar_customer_mail)

        recommended_dishes = cust_finder.get_most_frequent_dishes(similar_customers, top_n=4)
        print(f"המנות המומלצות ללקוח {customer_email} הן:")
        if recommended_dishes:
            for dish in recommended_dishes:
                print(f"- {dish}")
        else:
            print("לא נמצאו מנות מומלצות.")
    else:
        print(f"לא נמצא לקוח עם מייל {customer_email}.")