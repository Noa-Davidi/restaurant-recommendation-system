from MyRecommenderMetrics import MyRecommenderMetrics

class MyEvaluatedAlgorithm:

    def __init__(self, algorithm, name):
        """
        אתחול אלגוריתם ההערכה.
        """
        self.algorithm = algorithm
        self.name = name

    def evaluate(self, evaluation_data, n=10, verbose=True):
        """
        הערכת האלגוריתם.
        """
        metrics = {}

        # אימון האלגוריתם
        if (verbose):
            print("Training algorithm...")
        train_set = evaluation_data.get_train_set()
        self.algorithm.fit(train_set)

        # יצירת תחזיות
        if (verbose):
            print("Predicting ratings...")
        test_set = evaluation_data.get_test_set()
        predictions = self.algorithm.test(test_set)  # שימוש בקבוצת הבדיקה החדשה

        # חישוב מדדי דיוק
        if (verbose):
            print("Computing accuracy metrics...")
        metrics["RMSE"] = MyRecommenderMetrics.RMSE(predictions)
        metrics["MAE"] = MyRecommenderMetrics.MAE(predictions)

        # חישוב N ההמלצות המובילות
        if (verbose):
            print("Computing top N recommendations...")
        topN = MyRecommenderMetrics.GetTopN(predictions, n)

        # חישוב מדדי דירוג
        if (verbose):
            print("Computing ranking metrics...")
        metrics["HitRate"] = MyRecommenderMetrics.HitRate(topN, test_set)
        metrics["CumulativeHitRate"] = MyRecommenderMetrics.CumulativeHitRate(topN, test_set)
        metrics["AverageReciprocalHitRank"] = MyRecommenderMetrics.AverageReciprocalHitRank(topN, test_set)

        # חישוב מדדי כיסוי, גיוון וחידוש
        if (verbose):
            print("Computing coverage, diversity, and novelty metrics...")
        num_users = len(set([uid for uid, _, _ in train_set.all_ratings()]))
        metrics["UserCoverage"] = MyRecommenderMetrics.UserCoverage(topN, num_users)
        content_similarity = evaluation_data.get_content_similarity()
        menu_df = evaluation_data.get_menu_df()
        metrics["Diversity"] = MyRecommenderMetrics.Diversity(topN, content_similarity, menu_df)
        popularity_rankings = evaluation_data.get_popularity_rankings()
        metrics["Novelty"] = MyRecommenderMetrics.Novelty(topN, popularity_rankings)

        # הדפסת התוצאות
        print("Algorithm:", self.name)
        print("RMSE:", metrics["RMSE"])
        print("MAE:", metrics["MAE"])
        print("HitRate:", metrics["HitRate"])
        print("CumulativeHitRate:", metrics["CumulativeHitRate"])
        print("AverageReciprocalHitRank:", metrics["AverageReciprocalHitRank"])
        print("UserCoverage:", metrics["UserCoverage"])
        print("Diversity:", metrics["Diversity"])
        print("Novelty:", metrics["Novelty"])

        return metrics

    def get_name(self):
        """
        מחזירה את שם האלגוריתם.
        """
        return self.name

    def get_algorithm(self):
        """
        מחזירה את האלגוריתם.
        """
        return self.algorithm