import itertools
from collections import defaultdict
from surprise import accuracy

class MyRecommenderMetrics:

    def MAE(predictions):
        """
        חישוב שגיאת ממוצעת מוחלטת (MAE).
        """
        return accuracy.mae(predictions, verbose=False)

    def RMSE(predictions):
        """
        חישוב שורש ממוצע ריבועי השגיאות (RMSE).
        """
        return accuracy.rmse(predictions, verbose=False)

    def GetTopN(predictions, n=10, minimumRating=4.0):
        """
        מחזירה את N ההמלצות המובילות עבור כל משתמש.
        """
        topN = defaultdict(list)
        for userID, itemID, actualRating, estimatedRating, _ in predictions:
            if (estimatedRating >= minimumRating):
                topN[int(userID)].append((itemID, estimatedRating))  # itemID הוא שם המנה

        for userID, ratings in topN.items():
            ratings.sort(key=lambda x: x[1], reverse=True)
            topN[int(userID)] = ratings[:n]

        return topN

    def HitRate(topNPredicted, testSet):
        """
        חישוב אחוז הפגיעה (Hit Rate).
        """
        hits = 0
        total = 0

        for userID, itemID, actualRating in testSet:
            if itemID in [item[0] for item in topNPredicted[userID]]:
                hits += 1
            total += 1

        return hits / total if total > 0 else 0

    def CumulativeHitRate(topNPredicted, testSet, ratingCutoff=0):
        """
        חישוב אחוז הפגיעה המצטבר (Cumulative Hit Rate).
        """
        hits = 0
        total = 0

        for userID, itemID, actualRating in testSet:
            if actualRating >= ratingCutoff and itemID in [item[0] for item in topNPredicted[userID]]:
                hits += 1
            total += 1

        return hits / total if total > 0 else 0

    def AverageReciprocalHitRank(topNPredicted, testSet):
        """
        חישוב דירוג הפגיעה ההדדי הממוצע (ARHR).
        """
        sum_reciprocal_rank = 0
        for userID, itemID, actualRating in testSet:
            rank = 0
            for i, (recommended_item, _) in enumerate(topNPredicted[userID]):
                if recommended_item == itemID:
                    rank = i + 1
                    break
            if rank > 0:
                sum_reciprocal_rank += 1 / rank

        return sum_reciprocal_rank / len(testSet) if len(testSet) > 0 else 0

    def UserCoverage(topNPredicted, numUsers, ratingThreshold=0):
        """
        חישוב כיסוי משתמשים (User Coverage).
        """
        covered_users = sum(1 for userID in topNPredicted if any(rating >= ratingThreshold for _, rating in topNPredicted[userID]))
        return covered_users / numUsers if numUsers > 0 else 0

    def Diversity(topNPredicted, content_similarity, menu_df):
        """
        חישוב גיוון (Diversity).
        """
        total_diversity = 0
        num_users = len(topNPredicted)

        for user_id, user_recs in topNPredicted.items():
            if len(user_recs) < 2:
                continue  # צריך לפחות 2 המלצות כדי לחשב גיוון

            user_diversity = 0
            num_pairs = 0
            for i in range(len(user_recs)):
                for j in range(i + 1, len(user_recs)):
                    dish1 = user_recs[i][0]  # שם המנה
                    dish2 = user_recs[j][0]  # שם המנה

                    # מציאת האינדקסים של המנות ב-menu_df
                    try:
                        idx1 = menu_df[menu_df['Name_of_the_dish'] == dish1].index[0]
                        idx2 = menu_df[menu_df['Name_of_the_dish'] == dish2].index[0]
                    except IndexError:
                        continue  # מנה לא נמצאה בתפריט

                    # שימוש במטריצת הדמיון כדי לחשב את הדמיון בין המנות
                    similarity = content_similarity[idx1][idx2]
                    user_diversity += similarity
                    num_pairs += 1

            if num_pairs > 0:
                user_diversity /= num_pairs
                total_diversity += user_diversity

        if num_users > 0:
            average_diversity = total_diversity / num_users
        else:
            average_diversity = 0

        return average_diversity

    def Novelty(topNPredicted, popularityRankings):
        total_novelty = 0.0
        total_users = 0
        for userID in topNPredicted.keys():
            user_recs = topNPredicted[userID]
            if not user_recs or len(user_recs) == 0:
                continue  # דלג על משתמשים בלי המלצות
            user_novelty = 0.0
            for (itemID, _) in user_recs:
                rank = popularityRankings.get(itemID, 0)
                user_novelty += rank
            user_novelty /= len(user_recs)
            total_novelty += user_novelty
            total_users += 1
        if total_users == 0:
            return 0.0
        return total_novelty / total_users