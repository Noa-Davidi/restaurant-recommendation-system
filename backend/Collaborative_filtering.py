# File: Collaborative_filtering.py

# ייבוא ספריות נדרשות
import pandas as pd  # ספרייה לעבודה עם טבלאות נתונים (DataFrames)
from sklearn.feature_extraction.text import TfidfVectorizer  # ליצירת וקטורי TF-IDF מתוך טקסט
from sklearn.metrics.pairwise import linear_kernel  # לחישוב דמיון קוסינוס (או לינארי) בין וקטורים
from surprise import Dataset, Reader, SVD, KNNBasic  # ספרייה למערכות המלצה, כולל מודלי SVD ו-KNN
from surprise.model_selection import train_test_split  # לפיצול נתונים לסט אימון ובדיקה
from sklearn.preprocessing import MinMaxScaler  # לנרמול נתונים מספריים לטווח מסוים

from data import DataLoader  # ייבוא המחלקה DataLoader מקובץ data.py (להנחה שהיא קיימת)

class RecommendationModel:
    # פונקציית אתחול (קונסטרקטור) של המחלקה
    def __init__(self, menu_path, orders_path, customers_path):
        # יצירת מופע של DataLoader לטעינת הנתונים מהקבצים שצוינו
        self.data_loader = DataLoader(menu_path, orders_path, customers_path)
        # אתחול משתני המחלקה שיחזיקו את הנתונים כ-DataFrames
        self.menu_df = None
        self.orders_df = None
        self.customers_df = None
        # משתנה שיחזיק את מטריצת הדמיון מבוססת התוכן
        self.content_similarity = None
        # משתנים שיחזיקו את מודלי הסינון השיתופי (SVD ו-KNN) לאחר אימון
        self.svd_model = None
        self.knn_model = None

    # פונקציה לטעינת הנתונים
    def load_data(self):
        # קריאה לפונקציות הטעינה ב-DataLoader והשמת הנתונים במשתני המחלקה
        self.orders_df = self.data_loader.load_orders_data()
        self.menu_df = self.data_loader.load_menu_data()
        self.customers_df = self.data_loader.load_customers_data()

    # פונקציה לעיבוד מקדים של הנתונים
    def preprocess_data(self):
        # הסרת שורות כפולות ב-menu_df על בסיס שם המנה
        self.menu_df = self.menu_df.drop_duplicates(subset='Name_of_the_dish')
        # יצירת עמודת 'Content' חדשה המשלבת את כל המידע על המנה לשדה טקסט אחד
        self.menu_df['Content'] = self.menu_df.apply(lambda row: ' '.join(row.dropna().astype(str)), axis=1)

    # פונקציה לבניית מודל המלצות מבוסס תוכן (Content-Based)
    def build_content_based_model(self):
        # יצירת מופע של TfidfVectorizer
        tfidf_vectorizer = TfidfVectorizer()
        # התאמת ה-Vectorizer והמרת עמודת 'Content' למטריצת TF-IDF
        content_matrix = tfidf_vectorizer.fit_transform(self.menu_df['Content'])
        # חישוב מטריצת דמיון קוסינוס בין כל המנות על בסיס וקטורי ה-TF-IDF שלהן
        self.content_similarity = linear_kernel(content_matrix, content_matrix)

    # פונקציה לבניית מודל סינון שיתופי מסוג SVD (Singular Value Decomposition)
    def build_svd_model(self):
        # הגדרת אובייקט Reader עבור ספריית Surprise, המציין את סקאלת הדירוג
        reader = Reader(rating_scale=(1, 5))
        # קיבוץ נתוני ההזמנות לפי מייל המשתמש ושם המנה, וספירת תדירות ההזמנה ('rating')
        user_dish_freq = self.orders_df.groupby(['mail', 'Name_of_the_dish']).size().reset_index(name='rating')
        # מיזוג נתוני התדירות עם עלות המנה מתוך menu_df
        user_dish_freq = user_dish_freq.merge(self.menu_df[['Name_of_the_dish', 'Cost']], on='Name_of_the_dish', how='left')
        # יצירת מופע של MinMaxScaler לנרמול נתונים
        scaler = MinMaxScaler()
        # נרמול עמודות 'rating' ו-'Cost' לטווח שבין 0 ל-1
        user_dish_freq[['normalized_rating', 'normalized_cost']] = scaler.fit_transform(user_dish_freq[['rating', 'Cost']])
        # הגדרת משקלים לשילוב הדירוג והעלות המנורמלים
        weight_rating = 0.5
        weight_cost = 0.5
        # חישוב הדירוג המשולב כסכום משוקלל של הדירוג והעלות המנורמלים
        user_dish_freq['combined_rating'] = (
            weight_rating * user_dish_freq['normalized_rating'] +
            weight_cost * user_dish_freq['normalized_cost']
        )
        # יצירת אובייקט Dataset עבור ספריית Surprise מתוך ה-DataFrame המכיל את הדירוג המשולב
        data = Dataset.load_from_df(user_dish_freq[['mail', 'Name_of_the_dish', 'combined_rating']], reader)
        # פיצול הנתונים לסט אימון (trainset) וסט בדיקה (testset), כאן test_size=0.25 מציין ש-25% ישמשו לבדיקה (אך סט הבדיקה לא נשמר במשתנה)
        trainset, _ = train_test_split(data, test_size=0.25)
        # יצירת מופע של מודל SVD
        self.svd_model = SVD()
        # אימון מודל ה-SVD על סט האימון
        self.svd_model.fit(trainset)

    # פונקציה לבניית מודל סינון שיתופי מסוג KNNBasic (K-Nearest Neighbors)
    # מקבלת פרמטרים האם המודל מבוסס משתמשים (user_based) ומספר השכנים (k)
    def build_knn_model(self, user_based=True, k=20):
        # הגדרת אובייקט Reader עבור ספריית Surprise
        reader = Reader(rating_scale=(1, 5))
        # חישוב תדירות הזמנה ומיזוג עם עלות המנה (כמו ב-build_svd_model)
        user_dish_freq = self.orders_df.groupby(['mail', 'Name_of_the_dish']).size().reset_index(name='rating')
        user_dish_freq = user_dish_freq.merge(self.menu_df[['Name_of_the_dish', 'Cost']], on='Name_of_the_dish', how='left')
        # נרמול הנתונים (כמו ב-build_svd_model)
        scaler = MinMaxScaler()
        user_dish_freq[['normalized_rating', 'normalized_cost']] = scaler.fit_transform(user_dish_freq[['rating', 'Cost']])
        # חישוב הדירוג המשולב (כמו ב-build_svd_model)
        weight_rating = 0.5
        weight_cost = 0.5
        user_dish_freq['combined_rating'] = (
            weight_rating * user_dish_freq['normalized_rating'] +
            weight_cost * user_dish_freq['normalized_cost']
        )
        # יצירת אובייקט Dataset עבור ספריית Surprise
        data = Dataset.load_from_df(user_dish_freq[['mail', 'Name_of_the_dish', 'combined_rating']], reader)
        # פיצול הנתונים לסט אימון
        trainset, _ = train_test_split(data, test_size=0.25)
        # הגדרת אפשרויות למודל הדמיון ב-KNN (סוג הדמיון, האם מבוסס משתמשים, מספר השכנים)
        sim_options = {'name': 'msd', 'user_based': user_based, 'k': k}
        # יצירת מופע של מודל KNNBasic עם האפשרויות שנקבעו
        self.knn_model = KNNBasic(sim_options=sim_options)
        # אימון מודל ה-KNN על סט האימון
        self.knn_model.fit(trainset)

    # פונקציה ליצירת המלצות
    # מקבלת שם מנה (עבור המלצות מבוססות תוכן), מייל משתמש (עבור סינון שיתופי), מספר המלצות רצוי (top_n), ושיטת הסינון השיתופי ('svd' או 'knn')
    def recommend(self, dish_name=None, email=None, top_n=3, method='svd'):
        # רשימה שתחזיק את ההמלצות שייווצרו
        recommendations = []

        # בלוק להמלצות מבוססות תוכן (אם סופק שם מנה ואין מייל משתמש)
        if dish_name and not email:
            # מציאת האינדקס של המנה המבוקשת ב-menu_df
            # יש לוודא שהמנה קיימת לפני גישה לאינדקס [0]
            if dish_name in self.menu_df['Name_of_the_dish'].values:
                dish_idx = self.menu_df[self.menu_df['Name_of_the_dish'] == dish_name].index[0]
                # קבלת ציוני הדמיון בין המנה המבוקשת לכל שאר המנות
                similarity_scores = list(enumerate(self.content_similarity[dish_idx]))
                # מיון המנות לפי ציוני הדמיון בסדר יורד
                similarity_scores = sorted(similarity_scores, key=lambda x: x[1], reverse=True)
                # שליפת שמות המנות הדומות ביותר (למעט המנה עצמה, ולפי top_n)
                # מתחילים מאינדקס 1 כדי לדלג על המנה עצמה
                recommendations = [self.menu_df.iloc[i[0]]['Name_of_the_dish'] for i in similarity_scores[1:top_n+1]]
            else:
                print(f"המנה '{dish_name}' לא נמצאה בתפריט.")


        # בלוק להמלצות סינון שיתופי (אם סופק מייל משתמש)
        if email:
            user_recommendations = []
            # בדיקה האם המודל הרצוי (SVD או KNN) קיים ומאומן
            if method == 'svd' and self.svd_model:
                # מעבר על כל המנות בתפריט
                for dish in self.menu_df['Name_of_the_dish']:
                    # חיזוי הדירוג המשולב של המשתמש עבור המנה הנוכחית באמצעות מודל SVD
                    pred = self.svd_model.predict(email, dish)
                    # הוספת שם המנה והדירוג החזוי לרשימה זמנית
                    user_recommendations.append((dish, pred.est))
            elif method == 'knn' and self.knn_model:
                 # מעבר על כל המנות בתפריט
                for dish in self.menu_df['Name_of_the_dish']:
                    # חיזוי הדירוג המשולב של המשתמש עבור המנה הנוכחית באמצעות מודל KNN
                    pred = self.knn_model.predict(email, dish)
                    # הוספת שם המנה והדירוג החזוי לרשימה זמנית
                    user_recommendations.append((dish, pred.est))

            # אם נוצרו המלצות למשתמש
            if user_recommendations:
                # מיון המנות לפי הדירוג החזוי בסדר יורד
                user_recommendations = sorted(user_recommendations, key=lambda x: x[1], reverse=True)
                # שליפת שמות המנות עם הדירוגים החזויים הגבוהים ביותר (לפי top_n)
                recommendations = [rec[0] for rec in user_recommendations[:top_n]]
            else:
                 print(f"לא ניתן ליצור המלצות סינון שיתופי עבור המייל '{email}' בשיטת '{method}'. ייתכן שהמודל לא אומן או שהמייל לא קיים בנתוני האימון.")


        # החזרת רשימת ההמלצות
        return recommendations
    
    def get_all_recommendations(self, email, top_n=3):
        """
            מחזירה dict עם שלוש רשימות המלצה:
            - 'svd': המלצות לפי SVD
            - 'knn': המלצות לפי KNNBasic
            - 'content': המלצות מבוססות תוכן (לפי מנה אחרונה של המשתמש)
        """
        recs = {
            "כניראה תאהב גם": self.recommend(email=email, top_n=top_n, method='svd'),
            "מנות דומות למה שאהבת": self.recommend(email=email, top_n=top_n, method='knn'),
            "אנשים דומים לך אהבו גם": []
        }
        # המלצה מבוססת תוכן לפי המנה האחרונה של המשתמש (אם קיימת)
        if email in self.orders_df['mail'].values:
            user_orders = self.orders_df[self.orders_df['mail'] == email]
            if not user_orders.empty:
                last_dish = user_orders.sort_values(by='orderDate', ascending=False)['Name_of_the_dish'].iloc[0]
                recs["אנשים דומים לך אהבו גם"] = self.recommend(dish_name=last_dish, top_n=top_n)
        return recs


# בלוק הרצה לדוגמה (יתבצע רק כאשר הקובץ מורץ ישירות)
if __name__ == "__main__":
    # יצירת מופע של המחלקה RecommendationModel עם נתיבי הקבצים
    model = RecommendationModel("menu.csv", "order2.csv", "tmp2.csv")
    # טעינת הנתונים
    model.load_data()
    # עיבוד מקדים של הנתונים
    model.preprocess_data()
    # בניית מודל מבוסס תוכן
    model.build_content_based_model()
    # בניית מודל SVD
    model.build_svd_model()
    # בניית מודל KNN (כאן מבוסס משתמשים עם 20 שכנים)
    model.build_knn_model(user_based=True, k=20)  # אפשר גם user_based=False ל-item-based

    # הדפסת המלצות לדוגמה עבור משתמש ספציפי בשיטת SVD
    print('SVD Recommendations:', model.recommend(email='user10130@example.com', top_n=3, method='svd'))
    # הדפסת המלצות לדוגמה עבור משתמש ספציפי בשיטת KNNBasic
    print('KNNBasic Recommendations:', model.recommend(email='user10130@example.com', top_n=5, method='knn'))
    # הדפסת המלצות לדוגמה עבור מנה ספציפית בשיטה מבוססת תוכן
    print('Content-Based Recommendations:', model.recommend(dish_name="EGGS בנדיקט", top_n=5))
