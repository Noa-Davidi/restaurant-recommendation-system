import pandas as pd
from datetime import datetime
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
import numpy as np

class newCust:
    """
    מחלקה למציאת לקוחות דומים באמצעות KNN והמלצה על מנות,
    תוך התחשבות בתכונות, עונה ושעה נוכחית.
    """
    def __init__(self, customers_df, orders_df):
        """
        אתחול המחלקה.
        """
        self.customers_df = customers_df.copy()  # מניעת שינוי DataFrame מקורי
        self.orders_df = orders_df.copy()  # העתקת DataFrame של הזמנות
        self.knn_model = None
        self.scaler = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.preprocess_data()

    def preprocess_data(self):
        """
        עיבוד מקדים של הנתונים.
        """
        # המרת תאריך הלידה לגיל
        today = datetime.today()
        self.customers_df['age'] = self.customers_df['born_date'].apply(lambda x: today.year - datetime.strptime(x, '%d/%m/%Y').year)

        # בחירת תכונות רלוונטיות
        features = ['age', 'gender', 'eda', 'Country_of_origin', 'Profession']
        self.X = self.customers_df[features]
        self.y = self.customers_df['id']  # שימוש ב-ID כלייבל

        # המרה למערכים של numpy
        self.X = self.X.to_numpy()
        self.y = self.y.to_numpy()

        # נירמול הנתונים
        self.scaler = StandardScaler()
        self.X_scaled = self.scaler.fit_transform(self.X)

        # חלוקה לקבוצות אימון ובדיקה
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            self.X_scaled, self.y, test_size=0.2, random_state=42
        )

    def train_knn_model(self, n_neighbors=5):
        """
        אימון מודל KNN.
        """
        self.knn_model = NearestNeighbors(n_neighbors=n_neighbors, metric='euclidean')
        self.knn_model.fit(self.X_train)  # שימוש ב-X_train

    def find_optimal_k_gridsearch(self, k_range=range(1, 21), cv=5):
        """
        מציאת ה-k האופטימלי באמצעות GridSearchCV.
        """
        param_grid = {'n_neighbors': k_range}
        knn = KNeighborsClassifier()
        grid_search = GridSearchCV(knn, param_grid, cv=cv, scoring='accuracy')
        grid_search.fit(self.X_train, self.y_train)  # שימוש ב-X_train ו-y_train

        self.optimal_k = grid_search.best_params_['n_neighbors']
        self.train_knn_model(n_neighbors=self.optimal_k)  # אימון המודל עם ה-k האופטימלי
        return self.optimal_k, grid_search.cv_results_

    def find_similar_customers(self, customer_id, n_neighbors=5):
        """
        מוצא את הלקוחות הדומים ביותר ללקוח נתון על סמך התכונות שלו.
        """
        # שליפת נתוני הלקוח הנתון
        try:
            customer_data = self.customers_df[self.customers_df['id'] == customer_id].iloc[0]
        except IndexError:
            print(f"לקוח עם ID {customer_id} לא נמצא במסד הנתונים.")
            return None

        # הכנת נתוני הלקוח הנתון למודל KNN
        features = ['age', 'gender', 'eda', 'Country_of_origin', 'Profession']
        new_customer = pd.DataFrame([customer_data[features].values], columns=features)
        new_customer_scaled = self.scaler.transform(new_customer)

        # מציאת השכנים הקרובים ביותר
        distances, indices = self.knn_model.kneighbors(new_customer_scaled, n_neighbors=n_neighbors)

        # יצירת רשימה של לקוחות דומים
        similar_customers = []
        for i in indices[0]:
            if self.customers_df['id'].iloc[i] != customer_id:
                similar_customers.append(self.customers_df['id'].iloc[i])

        return similar_customers

    def get_most_frequent_dishes(self, customer_ids, top_n=4):
        """
        מחזירה את N המנות שהלקוחות הדומים הזמינו הכי הרבה פעמים,
        תוך התחשבות בעונה ובשעה הנוכחית.
        """
        # קבלת שעה וחודש נוכחיים
        now = datetime.now()
        current_month = now.month
        current_hour = now.hour
        current_season = self.get_season(current_month)

        # יצירת DataFrame של הזמנות של לקוחות דומים
        similar_customers_orders = self.orders_df[self.orders_df['id'].isin(customer_ids)].copy()

        # בדיקה אם יש היסטוריית הזמנות ללקוחות הדומים
        if similar_customers_orders.empty:
            print(f"לא נמצאה היסטוריית הזמנות ללקוחות הדומים.")
            return []

        # המרת עמודת שעת ההזמנה לפורמט datetime
        similar_customers_orders['orderHour'] = pd.to_datetime(similar_customers_orders['orderHour'], format='%H:%M:%S').dt.hour

        # המרת עמודת תאריך ההזמנה לפורמט datetime
        similar_customers_orders['orderDate'] = pd.to_datetime(similar_customers_orders['orderDate'], format='%d/%m/%Y %H:%M')

        # קבלת רשימה של מנות מומלצות
        recommended_dishes = []
        for index, row in similar_customers_orders.iterrows():
            dish = row['Name_of_the_dish']
            order_hour = row['orderHour']
            order_month = row['orderDate'].month
            order_season = self.get_season(order_month)

            # בדיקה אם המנה מתאימה לעונה ולשעה הנוכחית
            if order_season == current_season and abs(order_hour - current_hour) <= 2:
                recommended_dishes.append(dish)

        # ספירת המופעים של כל מנה מומלצת
        dish_counts = pd.Series(recommended_dishes).value_counts()

        # קבלת N המנות הנפוצות ביותר
        most_frequent_dishes = dish_counts.nlargest(top_n).index.tolist()

        return most_frequent_dishes

    def get_season(self, month):
        """
        מחזירה את העונה בהתאם לחודש.
        """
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
    # טעינת נתוני הלקוחות
    customers_df = pd.read_csv("tmp2.csv")
    # טעינת נתוני ההזמנות
    orders_df = pd.read_csv("order2.csv")

    # יצירת אובייקט newCust
    cust_finder = newCust(customers_df, orders_df)

    # מציאת ה-k האופטימלי באמצעות GridSearchCV
    optimal_k, grid_search_results = cust_finder.find_optimal_k_gridsearch(k_range=range(1, 11), cv=3)  # טווח קטן יותר למהירות

    print(f"The optimal K is: {optimal_k}")
    print("GridSearchCV results:")
    print(grid_search_results)

    # מציאת הלקוחות הדומים ביותר ללקוח עם ID 10029
    customer_id = 10029
    similar_customers = cust_finder.find_similar_customers(customer_id, n_neighbors=5)

    # אם נמצאו לקוחות דומים, קבלת המלצות
    if similar_customers:
        print(f"הלקוחות הדומים ביותר ללקוח {customer_id} הם:")
        for similar_customer_id in similar_customers:
            print(similar_customer_id)

        # קבלת N המנות שהלקוחות הדומים הזמינו הכי הרבה פעמים, בהתחשב בעונה ובשעה הנוכחית
        recommended_dishes = cust_finder.get_most_frequent_dishes(similar_customers, top_n=4)

        print(f"המנות המומלצות ללקוח {customer_id} הן:")
        if recommended_dishes:
            for dish in recommended_dishes:
                print(f"- {dish}")
        else:
            print("לא נמצאו מנות מומלצות.")
    else:
        print(f"לא נמצא לקוח עם ID {customer_id}.")


# """
#     "C:\Program Files\Python311\python.exe" "E:\סמינר\פרויקט גמר\19-5-קוד\choosK.py"
# C:\Program Files\Python311\Lib\site-packages\sklearn\model_selection\_split.py:805: UserWarning: The least populated class in y has only 1 members, which is less than n_splits=3.
#   warnings.warn(
# C:\Program Files\Python311\Lib\site-packages\sklearn\utils\validation.py:2732: UserWarning: X has feature names, but StandardScaler was fitted without feature names
#   warnings.warn(
# The optimal K is: 7
# GridSearchCV results:
# {'mean_fit_time': array([0.        , 0.00033323, 0.00033331, 0.00083391, 0.00033339,
#        0.00033323, 0.00033315, 0.        , 0.00033339, 0.        ]), 'std_fit_time': array([0.        , 0.00047126, 0.00047137, 0.00062431, 0.00047148,
#        0.00047126, 0.00047115, 0.        , 0.00047148, 0.        ]), 'mean_score_time': array([0.0013334 , 0.0016667 , 0.00133348, 0.00066741, 0.00133316,
#        0.0013334 , 0.00133371, 0.00133355, 0.00099961, 0.00133348]), 'std_score_time': array([4.71763734e-04, 5.22828273e-04, 4.71370394e-04, 4.71932954e-04,
#        4.71426560e-04, 4.71257962e-04, 4.71370394e-04, 4.71651343e-04,
#        2.97360213e-07, 4.72044743e-04]), 'param_n_neighbors': masked_array(data=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
#              mask=[False, False, False, False, False, False, False, False,
#                    False, False],
#        fill_value=999999), 'params': [{'n_neighbors': 1}, {'n_neighbors': 2}, {'n_neighbors': 3}, {'n_neighbors': 4}, {'n_neighbors': 5}, {'n_neighbors': 6}, {'n_neighbors': 7}, {'n_neighbors': 8}, {'n_neighbors': 9}, {'n_neighbors': 10}], 'split0_test_score': array([0.        , 0.        , 0.        , 0.        , 0.        ,
#        0.        , 0.03703704, 0.03703704, 0.03703704, 0.03703704]), 'split1_test_score': array([0.        , 0.        , 0.        , 0.        , 0.        ,
#        0.        , 0.03703704, 0.03703704, 0.03703704, 0.03703704]), 'split2_test_score': array([0., 0., 0., 0., 0., 0., 0., 0., 0., 0.]), 'mean_test_score': array([0.        , 0.        , 0.        , 0.        , 0.        ,
#        0.        , 0.02469136, 0.02469136, 0.02469136, 0.02469136]), 'std_test_score': array([0.        , 0.        , 0.        , 0.        , 0.        ,
#        0.        , 0.01745943, 0.01745943, 0.01745943, 0.01745943]), 'rank_test_score': array([5, 5, 5, 5, 5, 5, 1, 1, 1, 1])}
# הלקוחות הדומים ביותר ללקוח 10029 הם:
# 10068
# 10025
# 10116
# 10032
# 10123
# המנות המומלצות ללקוח 10029 הן:
# - דג ים בקארי ירוק / קארי אדום חריף
# - מוס ריבת חלב
# - קפה ומאפה
# - סלט קינואה ועדשים
#
# Process finished with exit code 0
#
# # """