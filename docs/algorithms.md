# CareerGraph Algorithms

## Overview

CareerGraph uses graph algorithms to model and analyze career progressions. This document explains the core algorithms used in the system.

## 1. Graph Construction

### Data Model

The career graph is modeled as a **Directed Weighted Graph** `G = (V, E, W)`:

- **V (Vertices/Nodes)**: Job positions
- **E (Edges)**: Career transitions (directed from source to target)
- **W (Weights)**: Transition difficulty scores

### Weight Calculation

Edge weights are calculated to represent transition difficulty. Lower weights indicate easier/more common transitions.

```python
def calculate_weight(probability: float, years: int) -> float:
    """
    Calculate edge weight based on transition probability and duration.
    
    Parameters:
    - probability: Success rate of transition (0.0 to 1.0)
    - years: Typical number of years for transition
    
    Returns:
    - weight: Lower = easier transition
    
    Formula:
    weight = (1 / probability) * (1 + years * 0.1)
    """
    return (1 / probability) * (1 + years * 0.1)
```

**Rationale:**
- Higher probability → lower weight (preferred path)
- More years → higher weight (penalize long transitions)
- The 0.1 factor balances time vs. probability importance

### Example Weights

| Transition | Probability | Years | Weight |
|------------|-------------|-------|--------|
| Jr Dev → Dev | 0.85 | 2 | 1.41 |
| Dev → Sr Dev | 0.75 | 3 | 1.73 |
| Dev → DevOps | 0.50 | 2 | 2.40 |
| Sr Dev → Mgr | 0.50 | 3 | 2.60 |

## 2. Shortest Path Finding (Dijkstra's Algorithm)

### Algorithm Overview

We use **Dijkstra's algorithm** to find the optimal career path from a source job to a target job.

```
Dijkstra(G, source, target):
    1. Initialize distances: d[v] = ∞ for all v, d[source] = 0
    2. Create priority queue Q with (0, source)
    3. While Q not empty:
        a. Extract min-distance vertex u
        b. If u == target: return path
        c. For each neighbor v of u:
           - new_dist = d[u] + weight(u, v)
           - If new_dist < d[v]:
             - d[v] = new_dist
             - Add (new_dist, v) to Q
    4. Return no path found
```

### Implementation (NetworkX)

```python
def find_shortest_path(self, source: str, target: str) -> Optional[Dict]:
    """
    Find optimal career path using Dijkstra's algorithm.
    
    Time Complexity: O((V + E) log V)
    Space Complexity: O(V)
    """
    try:
        # NetworkX implementation of Dijkstra's
        path = nx.dijkstra_path(
            self.graph, 
            source, 
            target, 
            weight='weight'
        )
        
        path_length = nx.dijkstra_path_length(
            self.graph, 
            source, 
            target, 
            weight='weight'
        )
        
        return self._build_path_response(path, path_length)
        
    except nx.NetworkXNoPath:
        return None
```

### Time Complexity Analysis

| Operation | Complexity |
|-----------|------------|
| Dijkstra's | O((V + E) log V) |
| Path construction | O(path_length) |
| Overall | O((V + E) log V) |

With V ≈ 40 jobs and E ≈ 60 transitions: < 1ms execution time

## 3. K-Shortest Paths (Yen's Algorithm)

For finding alternative career paths, we use **Yen's K-Shortest Paths algorithm**.

### Algorithm Overview

```
Yen_K_Shortest(G, source, target, K):
    1. Find shortest path A[0] using Dijkstra
    2. For k = 1 to K-1:
        a. For i = 0 to len(A[k-1]) - 2:
           - Spur node = A[k-1][i]
           - Root path = A[k-1][0:i]
           - Remove edges used in previous paths at spur node
           - Find shortest path from spur to target
           - Restore removed edges
           - Add root + spur path to candidates
        b. Select shortest candidate as A[k]
    3. Return A[0:K]
```

### Implementation

```python
def find_k_shortest_paths(
    self,
    source: str,
    target: str,
    k: int = 3
) -> List[Dict]:
    """
    Find k shortest career paths using Yen's algorithm.
    
    Time Complexity: O(K * V * (V + E) log V)
    """
    paths_generator = nx.shortest_simple_paths(
        self.graph, 
        source, 
        target, 
        weight='weight'
    )
    
    paths = []
    for i, path in enumerate(paths_generator):
        if i >= k:
            break
        weight = self._calculate_path_weight(path)
        paths.append(self._build_path_response(path, weight))
    
    return paths
```

## 4. Skill Gap Analysis

### Algorithm

The skill gap algorithm identifies missing skills for each career transition:

```python
def analyze_gap(current_skills: Set[str], target_skills: Set[str]) -> Dict:
    """
    Analyze skill gap between current state and target.
    
    Time Complexity: O(|current_skills| + |target_skills|)
    """
    # Normalize for case-insensitive comparison
    current_normalized = {s.lower() for s in current_skills}
    target_normalized = {s.lower() for s in target_skills}
    
    # Set operations
    matching = current_normalized & target_normalized
    missing = target_normalized - current_normalized
    
    # Calculate match percentage
    match_percent = len(matching) / len(target_normalized) * 100
    
    return {
        'matching': matching,
        'missing': missing,
        'match_percentage': match_percent
    }
```

### Cumulative Path Analysis

For analyzing an entire career path:

```python
def analyze_path_gaps(path: List[str], initial_skills: Set[str]) -> Dict:
    """
    Analyze skill gaps for entire career path.
    
    Assumption: User acquires required skills at each transition.
    """
    cumulative_skills = set(initial_skills)
    gaps = []
    
    for i in range(1, len(path)):
        transition = get_edge(path[i-1], path[i])
        required = set(transition['required_skills'])
        
        # Calculate gap
        gap = required - cumulative_skills
        gaps.append({
            'step': i,
            'from': path[i-1],
            'to': path[i],
            'missing_skills': gap
        })
        
        # Update cumulative skills
        cumulative_skills |= required
    
    return gaps
```

## 5. Learning Path Optimization

### Algorithm

Orders skills for optimal learning sequence:

```python
def optimize_learning_path(skills: List[Skill]) -> List[Skill]:
    """
    Order skills by:
    1. Category (fundamentals first)
    2. Difficulty (easier first within category)
    
    Time Complexity: O(n log n)
    """
    category_order = {
        'Tools': 0,
        'Programming': 1,
        'Frontend': 2,
        'Backend': 3,
        'Data': 4,
        'DevOps': 5,
        'Cloud': 6,
        # ...
    }
    
    return sorted(
        skills,
        key=lambda s: (
            category_order.get(s.category, 99),
            s.difficulty
        )
    )
```

## 6. Graph Reachability Analysis

### Forward Reachability

Find all jobs reachable from a source within N steps:

```python
def get_reachable(source: str, max_steps: int) -> Dict[int, List[str]]:
    """
    BFS-based reachability analysis.
    
    Time Complexity: O(V + E)
    """
    reachable = {}
    
    for step in range(1, max_steps + 1):
        distances = nx.single_source_shortest_path_length(
            graph, 
            source, 
            cutoff=step
        )
        
        reachable[step] = [
            job_id for job_id, dist in distances.items()
            if dist == step
        ]
    
    return reachable
```

### Backward Reachability

Find all jobs that can reach a target:

```python
def get_sources_to(target: str, max_steps: int) -> Dict[int, List[str]]:
    """
    Reverse BFS on reversed graph.
    
    Time Complexity: O(V + E)
    """
    reverse_graph = graph.reverse()
    return get_reachable_on_graph(reverse_graph, target, max_steps)
```

## 7. Graph Visualization Data

### Force-Directed Graph Format

For react-force-graph visualization:

```python
def get_visualization_data() -> Dict:
    """
    Format graph data for D3 force simulation.
    """
    return {
        'nodes': [
            {
                'id': node_id,
                'title': data['title'],
                'level': data['level'],
                'department': data['department'],
                # Used for force positioning
                'fx': None,  # Fixed x (optional)
                'fy': None,  # Fixed y (optional)
            }
            for node_id, data in graph.nodes(data=True)
        ],
        'links': [
            {
                'source': source,
                'target': target,
                'weight': data['weight'],
                # Controls link force
                'strength': 1 / data['weight']
            }
            for source, target, data in graph.edges(data=True)
        ]
    }
```

## Performance Considerations

### Current Scale
- ~40 job nodes
- ~60 transition edges
- All operations < 10ms

### Scaling Guidelines

| Jobs | Edges | Dijkstra | K-Shortest (K=3) |
|------|-------|----------|------------------|
| 100 | 200 | ~1ms | ~10ms |
| 1,000 | 5,000 | ~10ms | ~100ms |
| 10,000 | 50,000 | ~100ms | ~1s |

### Optimization Strategies

1. **Graph Caching**: Pre-compute and cache common paths
2. **Pruning**: Limit search to relevant departments
3. **Approximate**: Use A* with heuristics for large graphs
4. **Precomputation**: Cache all-pairs shortest paths if graph is static

## References

1. Dijkstra, E.W. (1959). "A note on two problems in connexion with graphs"
2. Yen, J.Y. (1971). "Finding the K Shortest Loopless Paths in a Network"
3. NetworkX Documentation: https://networkx.org/documentation/


