import pandas as pd
from newCustKNN import newCust
from Collaborative_filtering import RecommendationModel
from collections import Counter

class ExistingCustomer:
    """
    מחלקה עבור לקוח קיים/חדש במערכת, המשלבת המלצות שונות:
    - SVD (Collaborative Filtering): כנראה שתאהב
    - Content-Based: דומה למנה אחרונה
    - שילוב KNN דמוגרפי ו-KNNBasic: לקוחות דומים
    """

    def __init__(self, customers_path, orders_path, menu_path):
        # טעינת נתונים
        self.customers_df = pd.read_csv(customers_path)
        self.orders_df = pd.read_csv(orders_path)
        self.menu_df = pd.read_csv(menu_path)
        # אתחול מודלים
        self.recommendation_model = RecommendationModel(menu_path, orders_path, customers_path)
        self.recommendation_model.load_data()
        self.recommendation_model.preprocess_data()
        self.recommendation_model.build_content_based_model()
        self.recommendation_model.build_svd_model()
        self.recommendation_model.build_knn_model(user_based=True, k=7)
        self.new_customer_model = newCust(self.customers_df, self.orders_df)

    def get_combined_knn_recommendations(self, customer_email, top_n=3):
        """
        מחזירה רשימת המלצות משולבת של KNN דמוגרפי (תכונות) ו-KNNBasic (הזמנות בפועל).
        מנות שמופיעות בשתי השיטות יקבלו עדיפות.
        """
        # KNN דמוגרפי (מבוסס תכונות)
        similar_customers = self.new_customer_model.find_similar_customers(customer_email, n_neighbors=7)
        # לוקחים את המנות שהוזמנו על ידי הלקוחות הדומים
        knn_demo = self.new_customer_model.get_most_frequent_dishes(similar_customers, top_n=top_n*2)

        # KNNBasic (מבוסס דפוסי הזמנות)
        knn_basic = self.recommendation_model.recommend(email=customer_email, top_n=top_n*2, method='knn')

        # שילוב: ניקוד לפי הופעה, סדר לפי ניקוד (מנות שמופיעות בשתי הרשימות יקבלו ניקוד גבוה יותר)
        all_recs = knn_demo + knn_basic
        # ספירת המנות והחזרת המנות הנפוצות ביותר
        counts = Counter(all_recs)
        # מסננים את המנות לפי מספר ההופעות ומחזירים את המנות הנפוצות ביותר
        sorted_recs = [dish for dish, _ in counts.most_common()][:top_n]
        # מחזיר רשימה של המנות
        return sorted_recs

    def get_recommendations(self, customer_email, top_n=3, is_new_customer=False):
        """
        מחזירה dict עם שלוש רשימות המלצה:
        - 'כנראה שתאהב': המלצות SVD (Collaborative Filtering)
        - 'דומה למנה אחרונה': המלצות Content-Based לפי המנה האחרונה
        - 'לקוחות דומים': שילוב KNN דמוגרפי ו-KNNBasic
        אין כפילויות בין הקטגוריות.
        """
        used_dishes = set()
    
        # SVD (Collaborative Filtering) - סינון מנות שהוזמנו
        svd_recs_raw = self.recommendation_model.recommend(email=customer_email, top_n=top_n*5, method='svd')
        user_orders = set(self.orders_df[self.orders_df['mail'].str.strip().str.lower() == customer_email.strip().lower()]['Name_of_the_dish'])
        svd_recs = [dish for dish in svd_recs_raw if dish not in user_orders][:top_n]
        used_dishes.update(svd_recs)
    
        # Content-Based לפי מנה אחרונה
        content_recs = []
        if customer_email in self.orders_df['mail'].values:
            user_orders_df = self.orders_df[self.orders_df['mail'] == customer_email]
            if not user_orders_df.empty:
                last_dish = user_orders_df.sort_values(by='orderDate', ascending=False)['Name_of_the_dish'].iloc[0]
                content_recs = self.recommendation_model.recommend(dish_name=last_dish, top_n=top_n + len(used_dishes))
                content_recs = [dish for dish in content_recs if dish not in used_dishes][:top_n]
                used_dishes.update(content_recs)
    
        # שילוב KNN דמוגרפי ו-KNNBasic
        combined_knn = self.get_combined_knn_recommendations(customer_email, top_n=top_n + len(used_dishes))
        combined_knn = [dish for dish in combined_knn if dish not in used_dishes][:top_n]
    
        return {
            "כנראה שתאהב": svd_recs,
            "דומה למנה אחרונה": content_recs,
            "לקוחות דומים": combined_knn
        }