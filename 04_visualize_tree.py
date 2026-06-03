import os
import psycopg2
from dotenv import load_dotenv
import networkx as nx
import matplotlib.pyplot as plt

def assign_positions(node, x_start, x_end, depth, pos, parent_child_map):
    """
    Recursively assigns positions to nodes for a perfect tree layout.
    """
    x = (x_start + x_end) / 2.0
    pos[node] = (x, -depth)
    
    children = parent_child_map.get(node, [])
    if not children:
        return
        
    width = (x_end - x_start) / len(children)
    for i, child in enumerate(children):
        child_start = x_start + i * width
        child_end = child_start + width
        assign_positions(child, child_start, child_end, depth + 1, pos, parent_child_map)

def main():
    load_dotenv()
    
    # Connection details
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    user = os.getenv("DB_USER", "postgres")
    password = os.getenv("DB_PASSWORD", "1234")
    db_name = "pg_hierarchy_db"
    
    print("Connecting to pg_hierarchy_db to fetch categories...")
    try:
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=db_name
        )
        cur = conn.cursor()
        
        # We fetch up to Level 3 nodes. 
        # To keep the visual representation clean, we will only plot a subset of Level 2:
        # the children of Electronics and Books.
        query = """
        SELECT name, path::text 
        FROM categories_ltree 
        WHERE nlevel(path) <= 3
          AND (
            path <@ 'root.electronics' 
            OR path <@ 'root.books' 
            OR path = 'root'
          );
        """
        cur.execute(query)
        rows = cur.fetchall()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error fetching data: {e}")
        return
        
    print(f"Fetched {len(rows)} nodes for visualization.")
    
    # Create the graph
    G = nx.DiGraph()
    labels = {}
    parent_child_map = {}
    
    # Parse paths and build relationships
    for full_name, path_str in rows:
        parts = path_str.split('.')
        node_id = path_str
        
        # Short label (only the actual category name)
        labels[node_id] = full_name.split(' > ')[-1]
        
        # Add node
        G.add_node(node_id)
        
        # Add parent-child edge if not root
        if len(parts) > 1:
            parent_id = ".".join(parts[:-1])
            G.add_edge(parent_id, node_id)
            parent_child_map.setdefault(parent_id, []).append(node_id)
            
    # Settle coordinate positions
    pos = {}
    print("Calculating tree layout coordinates...")
    assign_positions('root', 0.0, 100.0, 0, pos, parent_child_map)
    
    # Check if all nodes got a position, fallback for any isolated nodes
    for node in G.nodes():
        if node not in pos:
            pos[node] = (50.0, -1.0)
            
    # Set up matplotlib figure
    plt.figure(figsize=(16, 10))
    plt.title("E-Commerce Category Hierarchy (PostgreSQL ltree Visualization)", fontsize=16, fontweight='bold', pad=20)
    
    # Define node colors based on their depth levels
    node_colors = []
    for node in G.nodes():
        depth = len(node.split('.')) - 1
        if depth == 0:
            node_colors.append('#2E4057')  # Dark gray/blue for root
        elif depth == 1:
            node_colors.append('#048A81')  # Teal for Level 1
        elif depth == 2:
            node_colors.append('#06D6A0')  # Mint green for Level 2
        else:
            node_colors.append('#FFD166')  # Soft yellow for Level 3
            
    # Draw edges
    nx.draw_networkx_edges(
        G, pos, 
        edge_color='#BDC3C7', 
        arrows=True, 
        arrowstyle='-|>', 
        arrowsize=15, 
        width=1.5
    )
    
    # Draw nodes
    nx.draw_networkx_nodes(
        G, pos, 
        node_size=1200, 
        node_color=node_colors, 
        edgecolors='#2C3E50',
        linewidths=1.5
    )
    
    # Draw labels with small vertical offset to be placed below the nodes
    label_pos = {k: (v[0], v[1] - 0.15) for k, v in pos.items()}
    nx.draw_networkx_labels(
        G, label_pos, 
        labels=labels, 
        font_size=10, 
        font_weight='bold', 
        font_family='sans-serif'
    )
    
    # Styling and saving
    plt.axis('off')
    plt.tight_layout()
    output_img = "category_tree.png"
    plt.savefig(output_img, dpi=300, bbox_inches='tight')
    print(f"Beautiful tree visualization saved to: {os.path.abspath(output_img)}")
    plt.close()

if __name__ == "__main__":
    main()
