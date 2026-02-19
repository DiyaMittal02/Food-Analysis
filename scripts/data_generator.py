import pandas as pd
import numpy as np
import os

def generate_synthetic_data(num_records=1000):
    locations = ['Indiranagar', 'Koramangala', 'Jayanagar', 'HSR Layout', 'Whitefield', 'Marathahalli', 'MG Road', 'JP Nagar']
    cuisines_list = ['North Indian', 'South Indian', 'Chinese', 'Fast Food', 'Beverages', 'Desserts', 'Italian', 'Biryani', 'Street Food']
    
    np.random.seed(42)
    
    data = {
        'name': [f'Restaurant_{i}' for i in range(num_records)],
        'location': np.random.choice(locations, num_records),
        'cuisines': [', '.join(np.random.choice(cuisines_list, np.random.randint(1, 4), replace=False)) for _ in range(num_records)],
        'rating': np.round(np.random.uniform(2.5, 4.9, num_records), 1),
        'votes': np.random.randint(10, 5000, num_records),
        'cost_for_two': np.random.choice([200, 300, 400, 500, 700, 1000, 1500, 2000, 2500], num_records),
        'delivery_time': np.random.randint(20, 60, num_records)
    }
    
    df = pd.DataFrame(data)
    
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    file_path = 'data/zomato_bangalore_synthetic.csv'
    df.to_csv(file_path, index=False)
    print(f"Synthetic dataset generated at {file_path}")
    return file_path

if __name__ == "__main__":
    generate_synthetic_data()
