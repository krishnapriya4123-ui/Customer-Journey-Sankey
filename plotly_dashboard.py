import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

print("Loading processed CSV files...")
links = pd.read_csv('sankey_links.csv')
dropoffs = pd.read_csv('dropoff_summary.csv')
times = pd.read_csv('time_to_conversion.csv')

# 1. Prepare Nodes & Indices for Sankey Diagram
all_nodes = list(pd.unique(links[['source', 'target']].values.ravel('K')))
node_to_idx = {node: idx for idx, node in enumerate(all_nodes)}

source_indices = links['source'].map(node_to_idx).tolist()
target_indices = links['target'].map(node_to_idx).tolist()
values = links['value'].tolist()

# Color palette for nodes (distinct colors for start, middle, success, drop-off)
node_colors = []
for node in all_nodes:
    if node == 'Approved / Adopted':
        node_colors.append('#2ecc71')  # Green
    elif node == 'Drop-off':
        node_colors.append('#e74c3c')  # Red
    elif node in ['Mobile App', 'Website', 'Ad Campaign', 'Branch Walk-in']:
        node_colors.append('#3498db')  # Blue
    else:
        node_colors.append('#f39c12')  # Orange

# Link colors (semi-transparent)
link_colors = []
for target in links['target']:
    if target == 'Approved / Adopted':
        link_colors.append('rgba(46, 204, 113, 0.35)')
    elif target == 'Drop-off':
        link_colors.append('rgba(231, 76, 60, 0.30)')
    else:
        link_colors.append('rgba(52, 152, 219, 0.25)')

# 2. Build Multi-Chart Dashboard using Plotly Subplots
fig = make_subplots(
    rows=2, cols=2,
    specs=[
        [{"type": "sankey", "colspan": 2}, None],
        [{"type": "bar"}, {"type": "histogram"}]
    ],
    subplot_titles=(
        "Customer Journey Sankey (100,000 Customers | 249,915 Transitions)",
        "Drop-off Rate (%) by Channel",
        "Time-to-Conversion Distribution (Hours)"
    ),
    row_heights=[0.6, 0.4],
    vertical_spacing=0.14
)

# Row 1: Sankey Diagram
fig.add_trace(
    go.Sankey(
        arrangement="snap",
        node=dict(
            pad=18,
            thickness=22,
            line=dict(color="black", width=0.5),
            label=all_nodes,
            color=node_colors,
            hovertemplate='%{label}<br>Total Flow: %{value:,}<extra></extra>'
        ),
        link=dict(
            source=source_indices,
            target=target_indices,
            value=values,
            color=link_colors,
            hovertemplate='%{source.label} → %{target.label}<br>Customers: %{value:,}<extra></extra>'
        )
    ),
    row=1, col=1
)

# Row 2, Col 1: Drop-off Rate Bar Chart
fig.add_trace(
    go.Bar(
        x=dropoffs['channel'],
        y=dropoffs['drop_off_rate_pct'],
        text=dropoffs['drop_off_rate_pct'].apply(lambda x: f"{x:.1f}%"),
        textposition='auto',
        marker_color='#e74c3c',
        name='Drop-off %',
        hovertemplate='<b>%{x}</b><br>Drop-off Rate: %{y:.2f}%<br>Dropped Count: %{customdata:,}<extra></extra>',
        customdata=dropoffs['dropped_count']
    ),
    row=2, col=1
)

# Row 2, Col 2: Time-to-Conversion Histogram (capped at 100 hrs for clean view)
filtered_times = times[times['duration_hours'] <= 100]
fig.add_trace(
    go.Histogram(
        x=filtered_times['duration_hours'],
        nbinsx=40,
        marker_color='#2ecc71',
        name='Hours to Convert',
        hovertemplate='Hours: %{x}<br>Customers: %{y:,}<extra></extra>'
    ),
    row=2, col=2
)

# Layout Polish
fig.update_layout(
    title_text="<b>Banking Customer Journey Analytics Dashboard</b>",
    title_x=0.5,
    font=dict(family="Segoe UI, Arial", size=12),
    height=900,
    showlegend=False,
    template="plotly_white"
)

fig.update_xaxes(title_text="Channel", row=2, col=1)
fig.update_yaxes(title_text="Drop-off Rate (%)", row=2, col=1)
fig.update_xaxes(title_text="Hours (0 - 100h)", row=2, col=2)
fig.update_yaxes(title_text="Converted Customers", row=2, col=2)

# Save as Interactive HTML
output_html = 'customer_journey_plotly.html'
fig.write_html(output_html)
print(f"\n✅ SUCCESS! Plotly Dashboard saved as: {output_html}")
print("Open that HTML file in Chrome/Edge to interact with the charts!")
