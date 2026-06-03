import os
import re
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from psycopg2.extras import execute_values
from dotenv import load_dotenv

def sanitize_for_ltree(name):
    """
    Sanitizes a category name so it is valid for pg_ltree:
    - Only alphanumeric characters and underscores
    - No consecutive underscores
    - Lowercase
    """
    # Replace special characters and spaces with underscores
    sanitized = re.sub(r'[^a-zA-Z0-9_]', '_', name)
    # Remove consecutive underscores
    sanitized = re.sub(r'_+', '_', sanitized)
    # Strip leading/trailing underscores and lowercase
    return sanitized.strip('_').lower()

def generate_hierarchy():
    """
    Generates a structured category list of ~2500 categories.
    Each item is a dict: {'id': int, 'name': str, 'parent_id': int or None, 'path_str': str}
    """
    categories = []
    current_id = 1
    
    # Root Category
    categories.append({
        'id': current_id,
        'name': 'All Products',
        'parent_id': None,
        'path_str': 'root'
    })
    
    # Core Level 1 categories
    level_1 = [
        ("Electronics", "electronics"),
        ("Clothing & Apparel", "clothing"),
        ("Home & Kitchen", "home_kitchen"),
        ("Books & Literature", "books"),
        ("Sports & Outdoors", "sports")
    ]
    
    l1_nodes = []
    for name, path_part in level_1:
        current_id += 1
        node = {
            'id': current_id,
            'name': name,
            'parent_id': 1,
            'path_str': f"root.{path_part}"
        }
        categories.append(node)
        l1_nodes.append(node)
        
    # Level 2 subcategories (8 per level 1)
    l2_nodes = []
    l2_types = {
        "electronics": ["Computers", "Smartphones", "Audio", "Cameras", "Televisions", "Wearables", "Gaming", "Accessories"],
        "clothing": ["Mens Wear", "Womens Wear", "Kids Clothing", "Footwear", "Accessories", "Activewear", "Outerwear", "Sleepwear"],
        "home_kitchen": ["Furniture", "Cookware", "Bedding", "Home Decor", "Gardening", "Appliances", "Lighting", "Storage"],
        "books": ["Fiction", "Non-Fiction", "Biographies", "Science & Tech", "Childrens Books", "History", "Self-Help", "Poetry"],
        "sports": ["Fitness & Gym", "Outdoor Recreation", "Team Sports", "Water Sports", "Winter Sports", "Athletic Shoes", "Cycling", "Camping Gear"]
    }
    
    for l1 in l1_nodes:
        l1_path = l1['path_str']
        l1_part = l1_path.split('.')[-1]
        for name in l2_types.get(l1_part, []):
            current_id += 1
            sanitized = sanitize_for_ltree(name)
            node = {
                'id': current_id,
                'name': f"{l1['name']} > {name}",
                'parent_id': l1['id'],
                'path_str': f"{l1_path}.{sanitized}"
            }
            categories.append(node)
            l2_nodes.append(node)
            
    # Level 3 subcategories (6 per level 2)
    # E.g., for Computers -> Laptops, Desktops, Components, Networking, Monitors, Storage
    l3_nodes = []
    for l2 in l2_nodes:
        l2_path = l2['path_str']
        l2_name = l2['name'].split(' > ')[-1]
        
        # Determine 6 specific subcategories depending on the general area
        sub_names = [f"{l2_name} SubGroup {i}" for i in range(1, 7)]
        
        # Override with realistic names for key subcategories to make the demo look great
        if "Computers" in l2['name']:
            sub_names = ["Laptops", "Desktops", "Computer Components", "Monitors & Displays", "Printers & Accessories", "Software"]
        elif "Smartphones" in l2['name']:
            sub_names = ["iOS Devices", "Android Phones", "Refurbished Phones", "Cases & Protection", "Chargers & Cables", "Smart Tags"]
        elif "Fiction" in l2['name']:
            sub_names = ["Sci-Fi", "Fantasy", "Mystery & Thriller", "Romance", "Historical Fiction", "Classics"]
            
        for name in sub_names:
            current_id += 1
            sanitized = sanitize_for_ltree(name)
            node = {
                'id': current_id,
                'name': f"{l2['name']} > {name}",
                'parent_id': l2['id'],
                'path_str': f"{l2_path}.{sanitized}"
            }
            categories.append(node)
            l3_nodes.append(node)
            
    # Level 4 leaf categories (5 per level 3) - generates large volume for performance testing
    for l3 in l3_nodes:
        l3_path = l3['path_str']
        l3_name = l3['name'].split(' > ')[-1]
        
        for i in range(1, 6):
            current_id += 1
            name = f"{l3_name} Leaf {i}"
            sanitized = sanitize_for_ltree(name)
            node = {
                'id': current_id,
                'name': f"{l3['name']} > {name}",
                'parent_id': l3['id'],
                'path_str': f"{l3_path}.{sanitized}"
            }
            categories.append(node)
            
    return categories

def main():
    load_dotenv()
    
    # Connection details
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    user = os.getenv("DB_USER", "postgres")
    password = os.getenv("DB_PASSWORD", "1234")
    db_name = "pg_hierarchy_db"
    
    print("Connecting to default PostgreSQL instance...")
    conn = psycopg2.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database="postgres"
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    
    # Create the database pg_hierarchy_db
    cur.execute(f"SELECT 1 FROM pg_database WHERE datname='{db_name}'")
    if cur.fetchone():
        print(f"Database '{db_name}' already exists. Recreating...")
        cur.execute(f"DROP DATABASE {db_name}")
    print(f"Creating database '{db_name}'...")
    cur.execute(f"CREATE DATABASE {db_name}")
        
    cur.close()
    conn.close()
    
    # Connect to the target database
    print(f"Connecting to database '{db_name}'...")
    conn = psycopg2.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=db_name
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cur = conn.cursor()
    
    # Enable ltree extension
    print("Enabling pg_ltree extension...")
    cur.execute("CREATE EXTENSION IF NOT EXISTS ltree;")
    
    # Drop existing tables
    print("Creating tables...")
    cur.execute("DROP TABLE IF EXISTS categories_traditional CASCADE;")
    cur.execute("DROP TABLE IF EXISTS categories_ltree CASCADE;")
    
    # Traditional Adjacency List table
    cur.execute("""
    CREATE TABLE categories_traditional (
        id INT PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        parent_id INT REFERENCES categories_traditional(id) ON DELETE CASCADE
    );
    """)
    
    # pg_ltree table
    cur.execute("""
    CREATE TABLE categories_ltree (
        id INT PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        path ltree NOT NULL
    );
    """)
    
    # Generate data
    print("Generating category tree...")
    data = generate_hierarchy()
    print(f"Generated {len(data)} nodes.")
    
    # Prepare batch inserts
    traditional_insert = []
    ltree_insert = []
    
    for cat in data:
        traditional_insert.append((cat['id'], cat['name'], cat['parent_id']))
        ltree_insert.append((cat['id'], cat['name'], cat['path_str']))
        
    # Bulk insert traditional
    print("Inserting data into categories_traditional...")
    execute_values(
        cur, 
        "INSERT INTO categories_traditional (id, name, parent_id) VALUES %s", 
        traditional_insert
    )
    
    # Bulk insert ltree
    print("Inserting data into categories_ltree...")
    execute_values(
        cur, 
        "INSERT INTO categories_ltree (id, name, path) VALUES %s", 
        ltree_insert
    )
    
    # Create indexes
    print("Creating index on categories_traditional (parent_id)...")
    cur.execute("CREATE INDEX idx_traditional_parent ON categories_traditional(parent_id);")
    
    # Note: We will create the GiST index inside the SQL script for demonstration, 
    # but creating a standard B-Tree index on ltree is also possible.
    print("Database setup and data generation completed successfully!")
    cur.close()
    conn.close()

if __name__ == "__main__":
    main()
