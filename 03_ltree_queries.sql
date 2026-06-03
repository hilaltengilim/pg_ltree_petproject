-- ========================================================
-- STEP 3: Advanced Modeling (pg_ltree Extension)
-- Course: Advanced Database Systems
-- Project: pg_ltree Hierarchical Database Project
-- ========================================================

-- Ensure we are running on pg_hierarchy_db.
-- This script contains queries using the pg_ltree extension and indexing.

\echo '--------------------------------------------------------'
\echo 'Query 1: Find all descendants of "Electronics > Computers" (path: root.electronics.computers)'
\echo '--------------------------------------------------------'
-- Using the <@ (is descendant) operator.
-- We run EXPLAIN ANALYZE before creating the GiST index.
EXPLAIN ANALYZE
SELECT id, name, path, nlevel(path) - 1 as depth
FROM categories_ltree
WHERE path <@ 'root.electronics.computers'
ORDER BY path;


\echo '--------------------------------------------------------'
\echo 'Query 2: Find all ancestors (Breadcrumbs) of a deep leaf category'
\echo '--------------------------------------------------------'
-- Using the @> (is ancestor) operator.
-- The query finds all nodes whose path is an ancestor of the target leaf path.
-- Ordering by path automatically sorts them from root to leaf!
EXPLAIN ANALYZE
SELECT id, name, path, nlevel(path) - 1 as level
FROM categories_ltree
WHERE path @> 'root.electronics.computers.laptops.laptops_leaf_1'
ORDER BY path;


\echo '--------------------------------------------------------'
\echo 'Query 3: Calculate depth levels of all nodes in the tree'
\echo '--------------------------------------------------------'
-- Using the nlevel() function which returns the number of labels in the ltree path.
EXPLAIN ANALYZE
SELECT nlevel(path) - 1 as depth, COUNT(*) as node_count
FROM categories_ltree
GROUP BY depth
ORDER BY depth;


\echo '--------------------------------------------------------'
\echo 'Query 4: Advanced LQuery pattern matching (Find any node containing "laptops")'
\echo '--------------------------------------------------------'
-- Using the ~ operator and lquery syntax.
-- '*.laptops.*' matches any path containing the label "laptops" at any position.
EXPLAIN ANALYZE
SELECT id, name, path
FROM categories_ltree
WHERE path ~ '*.laptops.*'
ORDER BY path;


\echo '--------------------------------------------------------'
\echo 'Query 5: Advanced LQuery (Find direct children of Electronics)'
\echo '--------------------------------------------------------'
-- 'root.electronics.*{1}' matches root.electronics followed by exactly 1 label.
EXPLAIN ANALYZE
SELECT id, name, path
FROM categories_ltree
WHERE path ~ 'root.electronics.*{1}'
ORDER BY path;


\echo '--------------------------------------------------------'
\echo 'Optimizing: Creating GiST Index on path column'
\echo '--------------------------------------------------------'
-- We create a GiST (Generalized Search Tree) index which is designed for ltree searches.
CREATE INDEX IF NOT EXISTS idx_categories_ltree_path_gist ON categories_ltree USING gist(path);

-- Analyze to update query planner statistics
ANALYZE categories_ltree;


\echo '--------------------------------------------------------'
\echo 'Query 6: Descendant Search (Re-run WITH GiST INDEX)'
\echo '--------------------------------------------------------'
-- Re-run query 1. The planner should now perform an Index Scan instead of a Seq Scan.
EXPLAIN ANALYZE
SELECT id, name, path, nlevel(path) - 1 as depth
FROM categories_ltree
WHERE path <@ 'root.electronics.computers'
ORDER BY path;


\echo '--------------------------------------------------------'
\echo 'Query 7: LQuery Search (Re-run WITH GiST INDEX)'
\echo '--------------------------------------------------------'
-- Re-run query 4. The GiST index should speed up this pattern match as well.
EXPLAIN ANALYZE
SELECT id, name, path
FROM categories_ltree
WHERE path ~ '*.laptops.*'
ORDER BY path;
