
import networkx as nx
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch

# 1. Create the friendship network
edges = [
    ("Alice", "Bob"),
    ("Alice", "Charlie"),
    ("Bob", "Charlie"),
    ("Charlie", "Diana"),
    ("Diana", "Eve"),
    ("Bob", "Diana"),
    ("Frank", "Eve"),
    ("Eve", "Ian"),
    ("Diana", "Ian"),
    ("Ian", "Grace"),
    ("Grace", "Hannah"),
    ("Hannah", "Jack"),
    ("Grace", "Jack"),
    ("Charlie", "Frank"),
    ("Alice", "Eve"),
    ("Bob", "Jack")
]

G = nx.Graph()
G.add_edges_from(edges)

print("Number of nodes:", G.number_of_nodes())
print("Number of edges:", G.number_of_edges())


# 2. Calculate centrality measures
degree = dict(G.degree())
betweenness = nx.betweenness_centrality(G)
closeness = nx.closeness_centrality(G)
eigenvector = nx.eigenvector_centrality(G, max_iter=1000)


# 3. Detect communities
communities = nx.community.greedy_modularity_communities(G)

node_to_comm = {}

for i, community in enumerate(communities):
    for node in community:
        node_to_comm[node] = i + 1

# Display communities
print("\nCommunities:")

for i, community in enumerate(communities, 1):
    print(f"Community {i}: {sorted(community)}")


# 4. Display centrality results
results = pd.DataFrame({
    "Degree": degree,
    "Betweenness": betweenness,
    "Closeness": closeness,
    "Eigenvector": eigenvector,
    "Community": {
        node: node_to_comm[node] for node in G.nodes()
    }
})

print("\nCentrality Measures:")
print(results.round(3))


# Identify the most influential person
influential = max(eigenvector, key=eigenvector.get)

print("\nMost influential person:", influential)
print("Eigenvector centrality:", round(eigenvector[influential], 3))

# Identify the strongest bridge
bridge = max(betweenness, key=betweenness.get)

print("Strongest network bridge:", bridge)


# 5. Visualize the network
pos = nx.spring_layout(G, seed=42)

# Assign different colors to communities
palette = ["tab:blue", "tab:orange", "tab:green"]

community_colors = [
    palette[node_to_comm[n] - 1] for n in G.nodes()
]

# Highlight the most influential person
node_colors = [
    "gold" if n == influential else community_colors[i]
    for i, n in enumerate(G.nodes())
]

plt.figure(figsize=(11, 8))

nx.draw(
    G,
    pos,
    with_labels=True,
    node_size=1800,
    node_color=node_colors,
    edge_color="gray",
    font_size=10,
    font_weight="bold",
    width=1.5,
    edgecolors="black"
)

# Add legend
legend_handles = [
    Patch(facecolor=palette[i],
          edgecolor="black",
          label=f"Community {i+1}")
    for i in range(len(communities))
]

legend_handles.append(
    Patch(facecolor="gold",
          edgecolor="black",
          label=f"Most influential: {influential}")
)

plt.legend(handles=legend_handles, loc="best")

plt.title("College Class Friendship Network")
plt.axis("off")
plt.tight_layout()
plt.show()
