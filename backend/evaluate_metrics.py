from surprise import SVD
from MyEvaluationData import MyEvaluationData
from MyEvaluatedAlgorithm import MyEvaluatedAlgorithm
from MyRecommenderMetrics import MyRecommenderMetrics

def main():
    # הגדרת נתיבי קבצים
    customers_file = "tmp2.csv"
    orders_file = "order2.csv"
    menu_file = "menu.csv"

    # יצירת אובייקט MyEvaluationData
    evaluation_data = MyEvaluationData(customers_file, orders_file, menu_file)

    # יצירת אובייקט MyEvaluatedAlgorithm
    algorithm = SVD()
    evaluated_algorithm = MyEvaluatedAlgorithm(algorithm, "SVD")

    # הערכת האלגוריתם
    metrics = evaluated_algorithm.evaluate(evaluation_data)

    # הדפסת המדדים הרלוונטיים בלבד
    print("\nEvaluation Metrics:")
    for metric in ["HitRate", "CumulativeHitRate", "AverageReciprocalHitRank", "UserCoverage", "Diversity", "Novelty"]:
        print(f"{metric}: {metrics[metric]}")

    # Precision@5 ו-Recall@5
    test_set = evaluation_data.get_test_set()
    predictions = algorithm.test(test_set)
    topN = MyRecommenderMetrics.GetTopN(predictions, n=5, minimumRating=0)

    hits = 0
    total_recommended = 0
    total_relevant = 0
    for userID, itemID, actualRating in test_set:
        # ודא ש-userID הוא string (כמו במילון topN)
        recommended_items = [item[0] for item in topN.get(str(userID), [])]
        if itemID in recommended_items:
            hits += 1
        total_recommended += len(recommended_items)
        total_relevant += 1

    precision = hits / total_recommended if total_recommended > 0 else 0
    recall = hits / total_relevant if total_relevant > 0 else 0

    print(f"\nPrecision@5: {precision:.3f}")
    print(f"Recall@5: {recall:.3f}")

if __name__ == "__main__":
    main()

""""
Training algorithm...
Predicting ratings...
Computing accuracy metrics...
Computing top N recommendations...
Computing ranking metrics...
Computing coverage, diversity, and novelty metrics...
Algorithm: SVD
RMSE: 57.99787083037614
MAE: 57.997870830376165
HitRate: 0.10825439783491204
CumulativeHitRate: 0.10825439783491204
AverageReciprocalHitRank: 0.031707369461090616
UserCoverage: 1.0
Diversity: 0.046444390544498
Novelty: 36.705625

Evaluation Metrics:
RMSE: 57.99787083037614
MAE: 57.997870830376165
HitRate: 0.10825439783491204
CumulativeHitRate: 0.10825439783491204
AverageReciprocalHitRank: 0.031707369461090616
UserCoverage: 1.0
Diversity: 0.046444390544498
Novelty: 36.705625
"""



""""
ך:

RMSE ו-MAE גבוהים: ערכי ה-RMSE וה-MAE גבוהים מאוד (57.99). זה מצביע על כך שהאלגוריתם שלך לא מצליח לחזות את הדירוגים בצורה מדויקת. ייתכן שהאלגוריתם לא מתאים לנתונים שלך, או שיש בעיה בנתונים עצמם.
Hit Rate נמוך: ה-Hit Rate נמוך (0.108). זה אומר שרק ב-10.8% מהמקרים, המנה שהמשתמש באמת אהב נמצאת בין ההמלצות המובילות.
Average Reciprocal Hit Rank נמוך: ה-ARHR נמוך (0.031). זה מצביע על כך שכאשר יש פגיעה, היא בדרך כלל לא נמצאת בדירוג גבוה.
User Coverage מושלם: ה-User Coverage הוא 1.0, מה שאומר שלכל המשתמשים יש לפחות המלצה אחת. זה טוב, אבל זה לא אומר שההמלצות האלה טובות.
Diversity נמוך: ה-Diversity נמוך (0.046). זה מצביע על כך שההמלצות דומות אחת לשנייה.
Novelty בינוני: ה-Novelty הוא 36.7, מה שאומר שהמנות המומלצות הן לא מאוד פופולריות, אבל גם לא מאוד לא מוכרות.
מסקנות:

בגדול, התוצאות לא טובות. האלגוריתם שלך לא מצליח לחזות את הדירוגים בצורה מדויקת, וההמלצות לא מגוונות במיוחד.

מה אפשר לעשות?

לנסות אלגוריתמים אחרים: SVD הוא רק אלגוריתם אחד מני רבים. נסה אלגוריתמים אחרים של Surprise, כמו KNNBasic, NMF או SlopeOne.
לשפר את הנתונים: ודא שהנתונים שלך נקיים ושהם מייצגים את ההעדפות של המשתמשים שלך.
לשפר את הסינון מבוסס תוכן: נסה להשתמש בשיטות אחרות לחישוב הדמיון בין מנות.
לשלב שיטות: נסה לשלב סינון שיתופי עם סינון מבוסס תוכן.
לכוונן פרמטרים: כוונן את הפרמטרים של האלגוריתמים שלך כדי לקבל תוצאות טובות יותר.
להוסיף מידע נוסף: נסה להוסיף מידע נוסף על המשתמשים והמנות שלך.
אני ממליץ לך להתחיל בלנסות אלגוריתמים אחרים ולשפר את הנתונים שלך. בהצלחה!
"""