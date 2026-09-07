import pandas as pd
from surprise import Dataset, Reader
from surprise.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

class MyEvaluationData:

    def __init__(self, customers_file, orders_file, menu_file, test_size=0.25, random_state=42):
        """
        אתחול נתוני ההערכה.
        """
        self.customers_file = customers_file
        self.orders_file = orders_file
        self.menu_file = menu_file
        self.test_size = test_size
        self.random_state = random_state
        self.data = None
        self.popularity_rankings = None
        self.content_similarity = None
        self.train_set = None
        self.test_set = None
        self.menu_df = None
        self.load_and_prepare_data()

    def load_and_prepare_data(self):
        """
        טעינת הנתונים והכנתם להערכה.
        """
        # טעינת הנתונים
        customers_df = pd.read_csv(self.customers_file)
        orders_df = pd.read_csv(self.orders_file)
        self.menu_df = pd.read_csv(self.menu_file)

        # המרת עמודת id ל-str בשני ה-DataFrame כדי למנוע שגיאת טיפוס במיזוג
        customers_df['id'] = customers_df['id'].astype(str)
        orders_df['id'] = orders_df['id'].astype(str)

        # מיזוג הנתונים (אם יש צורך)
        merged_df = pd.merge(orders_df, customers_df, on='id')

        # הגדרת Reader של Surprise
        reader = Reader(rating_scale=(1, 5))  # התאם את סולם הדירוג לנתונים שלך

        # יצירת Dataset של Surprise
        self.data = Dataset.load_from_df(merged_df[['id', 'Name_of_the_dish', 'Cost']], reader)  # התאם את שמות העמודות לנתונים שלך

        # חישוב דירוג הפופולריות של המנות
        self.popularity_rankings = orders_df['Name_of_the_dish'].value_counts().rank(ascending=False).to_dict()

        # חישוב מטריצת הדמיון בין מנות (סינון מבוסס תוכן)
        self.content_similarity = self.calculate_content_similarity()

        # יצירת קבוצות אימון ובדיקה אמיתיות (באמצעות Surprise)
        trainset, testset = train_test_split(self.data, test_size=self.test_size, random_state=self.random_state)
        self.train_set = trainset
        self.test_set = testset

    def calculate_content_similarity(self):
        """
        חישוב מטריצת הדמיון בין מנות באמצעות סינון מבוסס תוכן.
        """
        # יצירת וקטורי TF-IDF עבור תיאורי המנות
        tfidf_vectorizer = TfidfVectorizer()
        tfidf_matrix = tfidf_vectorizer.fit_transform(self.menu_df['Dish_details'])

        # חישוב מטריצת הדמיון הקווית
        content_similarity = linear_kernel(tfidf_matrix, tfidf_matrix)
        return content_similarity

    def get_data(self):
        """
        מחזירה את הנתונים.
        """
        return self.data

    def get_popularity_rankings(self):
        """
        מחזירה את דירוג הפופולריות של המנות.
        """
        return self.popularity_rankings

    def get_content_similarity(self):
        """
        מחזירה את מטריצת הדמיון בין מנות.
        """
        return self.content_similarity

    def get_train_set(self):
        """
        מחזירה את קבוצת האימון.
        """
        return self.train_set

    def get_test_set(self):
        """
        מחזירה את קבוצת הבדיקה.
        """
        return self.test_set
    
    def get_menu_df(self):
        """
        מחזירה את DataFrame של התפריט.
        """
        return self.menu_df