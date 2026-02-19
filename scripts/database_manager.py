import sqlite3
import pandas as pd
import os

class DatabaseManager:
    def __init__(self, db_path='data/food_analysis.db'):
        self.db_path = db_path
        
    def setup_database(self, csv_path):
        print(f"Starting database setup with {csv_path}...")
        # Read the CSV (using low_memory=False for large files)
        df = pd.read_csv(csv_path)
        
        # 1. Clean Column Names
        df.columns = df.columns.str.lower().str.replace(' ', '_').str.replace('(', '').str.replace(')', '')
        
        # 2. Select and Clean Core Columns
        # Column names in original: name, location, rate, votes, cuisines, approx_cost(for_two_people)
        cols = ['name', 'location', 'rate', 'votes', 'cuisines', 'approx_costfor_two_people']
        df = df[cols].copy()
        df.rename(columns={'approx_costfor_two_people': 'cost_for_two', 'rate': 'rating'}, inplace=True)
        
        # 3. Clean 'rating' (e.g., '4.1/5' -> 4.1, 'NEW' -> NaN)
        def clean_rating(value):
            if pd.isna(value) or value == 'NEW' or value == '-':
                return None
            try:
                return float(str(value).split('/')[0].strip())
            except:
                return None
        
        df['rating'] = df['rating'].apply(clean_rating)
        
        # 4. Clean 'cost_for_two' (e.g., '1,200' -> 1200)
        df['cost_for_two'] = df['cost_for_two'].astype(str).str.replace(',', '').apply(lambda x: float(x) if x != 'nan' else None)
        
        # 5. Drop rows with missing critical values
        df.dropna(subset=['name', 'cuisines', 'rating'], inplace=True)
        
        # 6. Normalize Cuisines (Split and Explode)
        df['cuisine_list'] = df['cuisines'].str.split(',')
        df_exploded = df.explode('cuisine_list')
        df_exploded['cuisine'] = df_exploded['cuisine_list'].str.strip()
        
        # Final selection for the 'restaurants' table
        final_df = df_exploded[['name', 'location', 'cuisine', 'rating', 'votes', 'cost_for_two']]
        
        # 7. Connect to SQLite and Save
        conn = sqlite3.connect(self.db_path)
        
        # Save cleaned data
        final_df.to_sql('restaurants', conn, if_exists='replace', index=False)
        
        # Optional: Save a distinct version for the raw table (for recommendation engine)
        df.drop(columns=['cuisine_list']).to_sql('restaurants_unique', conn, if_exists='replace', index=False)
        
        conn.commit()
        conn.close()
        print(f"Database setup complete at {self.db_path}. Loaded {len(final_df)} cuisine-mapped records.")

    def run_query(self, query):
        conn = sqlite3.connect(self.db_path)
        result = pd.read_sql_query(query, conn)
        conn.close()
        return result

    def get_top_rated_cuisines(self):
        query = """
        SELECT cuisine, AVG(rating) as avg_rating, COUNT(*) as restaurants
        FROM restaurants 
        GROUP BY cuisine 
        ORDER BY avg_rating DESC
        LIMIT 10;
        """
        return self.run_query(query)

    def get_price_vs_rating(self):
        query = """
        SELECT cost_for_two, AVG(rating) as avg_rating
        FROM restaurants 
        GROUP BY cost_for_two
        ORDER BY cost_for_two;
        """
        return self.run_query(query)

if __name__ == "__main__":
    db_mgr = DatabaseManager()
    db_mgr.setup_database('data/zomato_bangalore_synthetic.csv')
    print("Top Rated Cuisines:\n", db_mgr.get_top_rated_cuisines())
