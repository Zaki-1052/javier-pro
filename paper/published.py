# analysis/utils/published.py — the paper's numbers, in one place
"""Numbers as they appear in the submitted manuscript.

fire_stats.py checks its computed values against these and prints the deltas.
If a computed number stops matching, something changed that shouldn't have.
"""

# Analysis configuration behind the published numbers
BURN_THRESHOLD = 0.55      # burn-probability cutoff (Table 2)
MIN_CLUSTER_SIZE = 12      # cells; clusters smaller than this are noise (Table 2)
EVAL_STEP = 60             # alarm-time snapshot for the route analysis (Fig. 4)
N_ROUTE_SOURCES = 40       # evacuation origins (Fig. 4)
ROUTE_SEED = 20260718      # rng seed for origin placement
DEGRADED_RATIO = 1.2       # a route counts as degraded past 1.2x its t=0 cost (Fig. 5)

# Table 2 — burn-scar cluster statistics
N_CLUSTERS = 2
LARGEST_CLUSTER_CELLS = 1996
MEAN_CLUSTER_CELLS = 1450.0
FINAL_BURNED_FRACTION = 0.3367241753472222

# Fig. 4 — evacuation routes at the alarm step
MEAN_ROUTE_COST = 121.6394733892677
MAX_ROUTE_COST = 285.7994903228537
MEAN_ROUTE_LENGTH = 30.9

# Fig. 5 — route cost over the fire's lifetime
MEAN_ROUTE_COST_OVER_TIME = 122.21677688478586
ROUTE_DEGRADED_FRACTION = 0.075

# Tolerance for comparing computed values against the above
RTOL = 1e-6
