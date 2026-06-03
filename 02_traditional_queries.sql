-- ========================================================
-- STEP 2: Traditional Modeling (Adjacency List & Recursive CTE)
-- Course: Advanced Database Systems
-- Project: pg_ltree Hierarchical Database Project
-- ========================================================

-- Ensure we are running on pg_hierarchy_db.
-- This script contains queries using traditional SQL and recursive CTEs.

\echo '--------------------------------------------------------'
\echo 'Query 1: Find all descendants of "Electronics > Computers"'
\echo '--------------------------------------------------------'
-- Find ID for "Electronics > Computers" first.
-- In our dataset, Electronics is a Level 1, Computers is a Level 2.
-- We use a recursive CTE to traverse down the tree from "Electronics > Computers".
EXPLAIN ANALYZE
WITH RECURSIVE category_tree AS (
    -- Anchor member: Start from the target category
    SELECT id, name, parent_id, 1 as depth
    FROM categories_traditional
    WHERE name = 'Electronics > Computers'
    
    UNION ALL
    
    -- Recursive member: Find children of the categories found in the previous step
    SELECT c.id, c.name, c.parent_id, t.depth + 1
    FROM categories_traditional c
    JOIN category_tree t ON c.parent_id = t.id
)
SELECT id, name, depth 
FROM category_tree
ORDER BY depth, name;


\echo '--------------------------------------------------------'
\echo 'Query 2: Find all ancestors (Breadcrumbs) of a deep leaf category'
\echo '--------------------------------------------------------'
-- We choose "Electronics > Computers > Laptops > Laptops Leaf 1" (or similar leaf).
-- We use a recursive CTE to traverse up the tree to the root (parent_id is null).
EXPLAIN ANALYZE
WITH RECURSIVE breadcrumbs AS (
    -- Anchor member: Start from the leaf category
    SELECT id, name, parent_id, 1 as level
    FROM categories_traditional
    WHERE name LIKE '%Laptops > Laptops Leaf 1%'
    
    UNION ALL
    
    -- Recursive member: Find the parent of the current category
    SELECT c.id, c.name, c.parent_id, b.level + 1
    FROM categories_traditional c
    JOIN breadcrumbs b ON b.parent_id = c.id
)
SELECT id, name, level
FROM breadcrumbs
ORDER BY level DESC;


\echo '--------------------------------------------------------'
\echo 'Query 3: Calculate depth levels of all nodes in the tree'
\echo '--------------------------------------------------------'
-- We calculate depth levels by traversing from the root node (parent_id IS NULL).
EXPLAIN ANALYZE
WITH RECURSIVE node_depths AS (
    -- Anchor member: Start from the root category (where parent_id is NULL)
    SELECT id, name, parent_id, 0 as depth
    FROM categories_traditional
    WHERE parent_id IS NULL
    
    UNION ALL
    
    -- Recursive member: Add 1 to the parent depth for each child
    SELECT c.id, c.name, c.parent_id, d.depth + 1
    FROM categories_traditional c
    JOIN node_depths d ON c.parent_id = d.id
)
SELECT COUNT(*) as total_nodes, MAX(depth) as max_depth
FROM node_depths;
