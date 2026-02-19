import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics.pairwise import cosine_similarity
import sqlite3

class FoodRecommender:
    def __init__(self, db_path='data/food_analysis.db'):
        self.db_path = db_path

    def get_data(self):
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT name, location, rating, votes, cost_for_two FROM restaurants_unique", conn)
        np.random.seed(42)
        df['sentiment_score'] = (df['rating'] / 5.0) * 0.7 + (np.random.rand(len(df)) * 0.3)
        conn.close()
        df['cost_for_two'] = df['cost_for_two'].fillna(df['cost_for_two'].median())
        df['rating'] = df['rating'].fillna(df['rating'].mean())
        df['votes'] = df['votes'].fillna(0)
        return df

    def get_data_with_cuisine(self):
        """Returns data with the primary cuisine column for ML models."""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT name, location, rating, votes, cost_for_two, cuisines FROM restaurants_unique", conn)
        conn.close()
        df['cost_for_two'] = df['cost_for_two'].fillna(df['cost_for_two'].median())
        df['rating'] = df['rating'].fillna(df['rating'].mean())
        df['votes'] = df['votes'].fillna(0)
        # Extract primary cuisine (first one listed)
        df['primary_cuisine'] = df['cuisines'].fillna('Unknown').apply(lambda x: str(x).split(',')[0].strip())
        return df

    def get_market_opportunity(self):
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT location, cuisine, rating FROM restaurants", conn)
        conn.close()
        popular_cuisines = df['cuisine'].value_counts().head(5).index.tolist()
        locations = df['location'].unique()
        opportunities = []
        for loc in locations:
            loc_data = df[df['location'] == loc]
            for cuisine in popular_cuisines:
                cuisine_in_loc = loc_data[loc_data['cuisine'] == cuisine]
                if cuisine_in_loc.empty:
                    opportunities.append({'location': loc, 'cuisine': cuisine, 'reason': 'Cuisine Missing'})
                elif cuisine_in_loc['rating'].mean() < 3.5:
                    opportunities.append({'location': loc, 'cuisine': cuisine, 'reason': 'Low Quality Competition'})
        if not opportunities:
            return pd.DataFrame(columns=['location', 'cuisine', 'reason'])
        return pd.DataFrame(opportunities)

    def get_area_stats(self):
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT location, rating, votes FROM restaurants_unique", conn)
        conn.close()
        area_stats = df.groupby('location').agg({
            'rating': 'mean', 'votes': 'sum', 'location': 'count'
        }).rename(columns={'location': 'restaurant_count'}).reset_index()
        area_stats['quality_score'] = (area_stats['rating'] * 0.7) + (np.log1p(area_stats['votes']) * 0.05)
        return area_stats.sort_values('quality_score', ascending=False)

    def recommend_high_rating_low_cost(self, top_n=10):
        df = self.get_data()
        df['norm_rating'] = (df['rating'] - df['rating'].min()) / (df['rating'].max() - df['rating'].min())
        df['norm_cost'] = 1 - (df['cost_for_two'] - df['cost_for_two'].min()) / (df['cost_for_two'].max() - df['cost_for_two'].min())
        df['recommendation_score'] = (df['norm_rating'] * 0.6) + (df['norm_cost'] * 0.4)
        return df.sort_values('recommendation_score', ascending=False).head(top_n)

    def apply_clustering(self):
        df = self.get_data()
        X = df[['rating', 'cost_for_two', 'votes']]
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
        df['cluster'] = kmeans.fit_predict(X_scaled)
        cluster_map = {}
        cluster_stats = df.groupby('cluster')['rating'].mean().sort_values()
        names = ['Budget Options', 'Standard Choice', 'Premium Experience']
        for i, cluster_id in enumerate(cluster_stats.index):
            cluster_map[cluster_id] = names[i]
        df['segment'] = df['cluster'].map(cluster_map)
        return df

    # ───────────────────────────────────────────────
    #  NEW FEATURE 1: PRICE PREDICTOR (Random Forest)
    # ───────────────────────────────────────────────
    def train_price_model(self):
        """Train a RandomForest to predict cost_for_two from location, cuisine, rating, votes."""
        df = self.get_data_with_cuisine()
        df = df.dropna(subset=['cost_for_two', 'rating', 'primary_cuisine', 'location'])

        le_cuisine = LabelEncoder()
        le_location = LabelEncoder()
        df['cuisine_enc'] = le_cuisine.fit_transform(df['primary_cuisine'])
        df['location_enc'] = le_location.fit_transform(df['location'])

        features = df[['cuisine_enc', 'location_enc', 'rating', 'votes']]
        target = df['cost_for_two']

        model = RandomForestRegressor(n_estimators=100, random_state=42, max_depth=12, n_jobs=-1)
        model.fit(features, target)

        # Store for later predictions
        return model, le_cuisine, le_location, features.columns.tolist()

    def predict_price(self, model, le_cuisine, le_location, cuisine, location, rating, votes):
        """Predict the ideal price for a restaurant."""
        try:
            c_enc = le_cuisine.transform([cuisine])[0]
        except ValueError:
            c_enc = 0  # fallback for unknown cuisine
        try:
            l_enc = le_location.transform([location])[0]
        except ValueError:
            l_enc = 0
        X = np.array([[c_enc, l_enc, rating, votes]])
        return model.predict(X)[0]

    # ───────────────────────────────────────────────
    #  NEW FEATURE 2: SIMILAR RESTAURANT FINDER
    # ───────────────────────────────────────────────
    def find_similar(self, restaurant_name, top_n=6):
        """Uses cosine similarity on numerical features to find similar restaurants."""
        df = self.get_data_with_cuisine()
        le_c = LabelEncoder()
        le_l = LabelEncoder()
        df['c_enc'] = le_c.fit_transform(df['primary_cuisine'])
        df['l_enc'] = le_l.fit_transform(df['location'])

        feature_cols = ['c_enc', 'l_enc', 'rating', 'votes', 'cost_for_two']
        scaler = StandardScaler()
        X = scaler.fit_transform(df[feature_cols])

        # Find the target restaurant
        matches = df[df['name'].str.lower().str.contains(restaurant_name.lower(), na=False)]
        if matches.empty:
            return pd.DataFrame()

        idx = matches.index[0]
        sim_scores = cosine_similarity(X[idx:idx+1], X)[0]
        df['similarity'] = sim_scores

        # Exclude the restaurant itself
        results = df[df.index != idx].sort_values('similarity', ascending=False).head(top_n)
        results['similarity_pct'] = (results['similarity'] * 100).round(1)
        return results[['name', 'location', 'primary_cuisine', 'rating', 'cost_for_two', 'votes', 'similarity_pct']]

    # ───────────────────────────────────────────────
    #  NEW FEATURE 3: COMPETITOR ANALYSIS
    # ───────────────────────────────────────────────
    def get_competitors(self, restaurant_name):
        """Find all competitors (same area + overlapping cuisines)."""
        df = self.get_data_with_cuisine()
        matches = df[df['name'].str.lower().str.contains(restaurant_name.lower(), na=False)]
        if matches.empty:
            return pd.DataFrame(), {}

        target = matches.iloc[0]
        target_info = {
            'name': target['name'],
            'location': target['location'],
            'cuisine': target['primary_cuisine'],
            'rating': target['rating'],
            'cost': target['cost_for_two'],
            'votes': target['votes'],
        }

        # Competitors = same location + same primary cuisine (excluding itself)
        competitors = df[
            (df['location'] == target['location']) &
            (df['primary_cuisine'] == target['primary_cuisine']) &
            (df['name'] != target['name'])
        ].copy()

        if not competitors.empty:
            competitors['price_diff'] = competitors['cost_for_two'] - target['cost_for_two']
            competitors['rating_diff'] = competitors['rating'] - target['rating']
            competitors = competitors.sort_values('rating', ascending=False)

        return competitors[['name', 'rating', 'cost_for_two', 'votes', 'price_diff', 'rating_diff']], target_info

if __name__ == "__main__":
    recommender = FoodRecommender()
    print("Top Recommendations:\n", recommender.recommend_high_rating_low_cost().head())
