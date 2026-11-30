import streamlit as st
import networkx as nx
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

st.set_page_config(page_title="Network Analysis", page_icon="🕸️", layout="wide")
st.title("🕸️ College Friendship Network")
st.write(
    "Explore the friendships in a college class using network visualization, "
    "centrality measures, and community detection."
)

# The supplied list contains 16 friendships (not 10).
edges = [
    ("Alice", "Bob"), ("Alice", "Charlie"), ("Bob", "Charlie"),
    ("Charlie", "Diana"), ("Diana", "Eve"), ("Bob", "Diana"),
    ("Frank", "Eve"), ("Eve", "Ian"), ("Diana", "Ian"),
    ("Ian", "Grace"), ("Grace", "Hannah"), ("Hannah", "Jack"),
    ("Grace", "Jack"), ("Charlie", "Frank"), ("Alice", "Eve"),
    ("Bob", "Jack"),
]

G = nx.Graph()
G.add_edges_from(edges)

# Calculate network measures.
degree = dict(G.degree())
betweenness = nx.betweenness_centrality(G)
closeness = nx.closeness_centrality(G)
eigenvector = nx.eigenvector_centrality(G, max_iter=1000)

# Detect communities and assign consistent colors.
communities = sorted(
    nx.community.greedy_modularity_communities(G),
    key=lambda group: sorted(group)[0]
)
community_of = {
    person: number
    for number, group in enumerate(communities, start=1)
    for person in group
}
palette = {1: "#4C78A8", 2: "#F58518", 3: "#54A24B"}

results = pd.DataFrame({
    "Person": list(G.nodes()),
    "Degree": [degree[p] for p in G.nodes()],
    "Betweenness": [betweenness[p] for p in G.nodes()],
    "Closeness": [closeness[p] for p in G.nodes()],
    "Eigenvector": [eigenvector[p] for p in G.nodes()],
    "Community": [community_of[p] for p in G.nodes()],
})

influential = max(eigenvector, key=eigenvector.get)
bridge = max(betweenness, key=betweenness.get)
most_connected = [p for p, value in degree.items() if value == max(degree.values())]

# Summary cards.
st.caption(f"Undirected graph · {G.number_of_nodes()} people · {G.number_of_edges()} friendships")
if G.number_of_edges() != 10:
    st.info("The assignment says 10 connections, but the provided list contains 16. All 16 are included here.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("People", G.number_of_nodes())
c2.metric("Friendships", G.number_of_edges())
c3.metric("Most connected", ", ".join(most_connected))
c4.metric("Highest eigenvector", influential)

st.markdown(
    f"**Key finding:** {influential} has the highest eigenvector centrality "
    f"({eigenvector[influential]:.3f}), while {bridge} has the highest "
    f"betweenness centrality ({betweenness[bridge]:.3f})."
)

# Controls.
with st.sidebar:
    st.header("Network controls")
    layout = st.selectbox("Layout", ["Force-directed", "Circular"])
    size_by = st.selectbox(
        "Size nodes by", ["Degree", "Betweenness", "Closeness", "Eigenvector"]
    )
    show_labels = st.checkbox("Show names", value=True)

# Draw the friendship network.
pos = nx.spring_layout(G, seed=42) if layout == "Force-directed" else nx.circular_layout(G)
values = results.set_index("Person")[size_by].to_dict()
low, high = min(values.values()), max(values.values())
node_sizes = {
    p: 650 if high == low else 600 + 1500 * (values[p] - low) / (high - low)
    for p in G.nodes()
}

fig, ax = plt.subplots(figsize=(10, 7))
nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#A0A0A0", width=1.5, alpha=0.8)

# Draw each detected community in its own color.
for number, group in enumerate(communities, start=1):
    members = [p for p in group if p != influential]
    if members:
        nx.draw_networkx_nodes(
            G, pos, nodelist=members, node_color=palette[number],
            node_size=[node_sizes[p] for p in members], edgecolors="white",
            linewidths=1.5, ax=ax
        )

# Highlight the most influential person with a gold star.
nx.draw_networkx_nodes(
    G, pos, nodelist=[influential], node_color="#F2CF5B", node_shape="*",
    node_size=[node_sizes[influential] * 1.35], edgecolors="#333333",
    linewidths=1.5, ax=ax
)
if show_labels:
    nx.draw_networkx_labels(G, pos, ax=ax, font_size=10, font_weight="bold")

legend_items = [
    Line2D([0], [0], marker="o", color="w", label=f"Community {i}",
           markerfacecolor=palette[i], markeredgecolor="white", markersize=11)
    for i in range(1, len(communities) + 1)
]
legend_items.append(
    Line2D([0], [0], marker="*", color="w", label=f"Most influential: {influential}",
           markerfacecolor="#F2CF5B", markeredgecolor="#333333", markersize=14)
)
ax.legend(handles=legend_items, loc="best", frameon=False)
ax.set_title("Friendship Network", fontsize=15, pad=15)
ax.axis("off")
fig.tight_layout()
st.pyplot(fig)
plt.close(fig)

# Centrality table and selectable ranking chart.
st.subheader("Centrality measures")
st.write("Degree counts direct friendships. Betweenness measures bridge positions. "
         "Closeness measures distance to everyone else. Eigenvector centrality "
         "rewards connections to other well-connected people.")

display = results.copy()
for column in ["Betweenness", "Closeness", "Eigenvector"]:
    display[column] = display[column].round(3)
st.dataframe(display.sort_values("Person"), hide_index=True, use_container_width=True)

ranking_by = st.selectbox(
    "Rank individuals by", ["Degree", "Betweenness", "Closeness", "Eigenvector"],
    key="ranking_by"
)
ranked = results.sort_values(ranking_by, ascending=True)
bar_colors = [
    "#F2CF5B" if p == influential else palette[community_of[p]]
    for p in ranked["Person"]
]
bar_fig, bar_ax = plt.subplots(figsize=(9, 4.5))
bar_ax.barh(ranked["Person"], ranked[ranking_by], color=bar_colors)
bar_ax.set_xlabel(ranking_by)
bar_ax.set_title(f"People ranked by {ranking_by}")
bar_ax.spines[["top", "right", "left"]].set_visible(False)
bar_ax.grid(axis="x", alpha=0.2)
bar_ax.set_axisbelow(True)
bar_fig.tight_layout()
st.pyplot(bar_fig)
plt.close(bar_fig)

# Community summaries.
st.subheader("Detected friendship communities")
cols = st.columns(len(communities))
for number, (column, group) in enumerate(zip(cols, communities), start=1):
    with column:
        st.markdown(f"**Community {number}**")
        st.write(", ".join(sorted(group)))
        st.caption(f"{len(group)} people")

with st.expander("What the results mean"):
    st.markdown(
        f"- **Most direct connections:** {', '.join(most_connected)} "
        f"({max(degree.values())} friendships each).\n"
        f"- **Strongest bridge:** {bridge} (betweenness = {betweenness[bridge]:.3f}).\n"
        f"- **Most influential by eigenvector centrality:** {influential} "
        f"(score = {eigenvector[influential]:.3f})."
    )
    st.caption(
        "Eigenvector centrality is used as a proxy for influence. The dataset "
        "does not include actual information-sharing behavior."
    )

st.caption("Tools: NetworkX · Matplotlib · Streamlit")
