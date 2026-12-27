import pandas as pd
import json

print("Reading bank_customer_journeys_lakhs.csv for cycle-free D3.js Sankey...")
df = pd.read_csv('bank_customer_journeys_lakhs.csv')
df['timestamp'] = pd.to_datetime(df['timestamp'])
df = df.sort_values(by=['customer_id', 'step_order', 'timestamp']).reset_index(drop=True)

# Add step number to avoid cycles (D3-sankey requires a DAG / no loops)
df['node_label'] = df.apply(
    lambda r: r['channel'] if r['channel'] in ['Approved / Adopted', 'Drop-off']
    else f"S{r['step_order']}: {r['channel']}",
    axis=1
)

df['next_node'] = df.groupby('customer_id')['node_label'].shift(-1)
transitions = df.dropna(subset=['next_node']).copy()

# Group and keep top flows so chart stays clean and readable
links = (
    transitions.groupby(['node_label', 'next_node'])
    .size()
    .reset_index(name='value')
)
links.columns = ['source', 'target', 'value']
links = links[links['value'] >= 1000]  # Filter tiny noise links (<1000)

# Unique nodes and index mapping
nodes = list(pd.unique(links[['source', 'target']].values.ravel('K')))
node_to_idx = {node: idx for idx, node in enumerate(nodes)}

d3_data = {
    "nodes": [{"name": node} for node in nodes],
    "links": [
        {
            "source": int(node_to_idx[row['source']]),
            "target": int(node_to_idx[row['target']]),
            "value": int(row['value'])
        }
        for _, row in links.iterrows()
    ]
}

data_json = json.dumps(d3_data)

html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>D3.js Customer Journey Sankey</title>
  <script src="https://d3js.org/d3.v7.min.js"></script>
  <script src="https://unpkg.com/d3-sankey@0.12.3/dist/d3-sankey.min.js"></script>
  <style>
    body {{
      font-family: 'Segoe UI', Arial, sans-serif;
      background: #f8f9fa;
      margin: 0;
      padding: 20px;
      text-align: center;
    }}
    h2 {{ color: #2c3e50; margin-bottom: 6px; }}
    p {{ color: #7f8c8d; margin-top: 0; }}
    .chart-container {{
      background: #ffffff;
      border-radius: 10px;
      box-shadow: 0 4px 12px rgba(0,0,0,0.08);
      display: inline-block;
      padding: 20px;
      margin-top: 15px;
    }}
    .link {{
      fill: none;
      stroke-opacity: 0.35;
      transition: stroke-opacity 0.2s;
    }}
    .link:hover {{ stroke-opacity: 0.8; }}
    .tooltip {{
      position: absolute;
      background: rgba(44, 62, 80, 0.92);
      color: #fff;
      padding: 8px 12px;
      border-radius: 6px;
      font-size: 13px;
      pointer-events: none;
      opacity: 0;
      transition: opacity 0.15s;
    }}
  </style>
</head>
<body>
  <h2>Banking Customer Journey Sankey (D3.js)</h2>
  <p>100,000 Unique Customers &nbsp;|&nbsp; Step-by-Step Cycle-Free Flow &nbsp;|&nbsp; Hover for exact counts</p>
  <div class="chart-container">
    <svg id="sankey" width="1200" height="650"></svg>
  </div>
  <div class="tooltip" id="tooltip"></div>

  <script>
    const rawData = {data_json};

    const svg = d3.select("#sankey");
    const width = +svg.attr("width");
    const height = +svg.attr("height");
    const tooltip = d3.select("#tooltip");

    const sankey = d3.sankey()
      .nodeWidth(20)
      .nodePadding(14)
      .extent([[20, 20], [width - 20, height - 20]]);

    const {{ nodes, links }} = sankey({{
      nodes: rawData.nodes.map(d => Object.assign({{}}, d)),
      links: rawData.links.map(d => Object.assign({{}}, d))
    }});

    function getNodeColor(name) {{
      if (name === "Approved / Adopted") return "#2ecc71";
      if (name === "Drop-off") return "#e74c3c";
      if (name.startsWith("S1:")) return "#3498db";
      if (name.startsWith("S2:")) return "#9b59b6";
      return "#f39c12";
    }}

    // Draw links
    svg.append("g")
      .selectAll("path")
      .data(links)
      .join("path")
      .attr("class", "link")
      .attr("d", d3.sankeyLinkHorizontal())
      .attr("stroke", d => getNodeColor(d.target.name))
      .attr("stroke-width", d => Math.max(1.5, d.width))
      .on("mouseover", function(event, d) {{
        tooltip.style("opacity", 1)
          .html(`<b>${{d.source.name}} → ${{d.target.name}}</b><br>Customers: ${{d.value.toLocaleString()}}`);
      }})
      .on("mousemove", function(event) {{
        tooltip.style("left", (event.pageX + 12) + "px")
               .style("top", (event.pageY - 28) + "px");
      }})
      .on("mouseout", () => tooltip.style("opacity", 0));

    // Draw nodes
    const node = svg.append("g")
      .selectAll("g")
      .data(nodes)
      .join("g");

    node.append("rect")
      .attr("x", d => d.x0)
      .attr("y", d => d.y0)
      .attr("height", d => Math.max(2, d.y1 - d.y0))
      .attr("width", d => d.x1 - d.x0)
      .attr("fill", d => getNodeColor(d.name))
      .attr("stroke", "#2c3e50")
      .attr("stroke-width", 0.5)
      .on("mouseover", function(event, d) {{
        tooltip.style("opacity", 1)
          .html(`<b>${{d.name}}</b><br>Total Volume: ${{d.value.toLocaleString()}}`);
      }})
      .on("mousemove", function(event) {{
        tooltip.style("left", (event.pageX + 12) + "px")
               .style("top", (event.pageY - 28) + "px");
      }})
      .on("mouseout", () => tooltip.style("opacity", 0));

    // Node labels
    node.append("text")
      .attr("x", d => d.x0 < width / 2 ? d.x1 + 6 : d.x0 - 6)
      .attr("y", d => (d.y1 + d.y0) / 2)
      .attr("dy", "0.35em")
      .attr("text-anchor", d => d.x0 < width / 2 ? "start" : "end")
      .style("font-size", "11px")
      .style("font-weight", "600")
      .style("fill", "#2c3e50")
      .text(d => `${{d.name}} (${{d.value.toLocaleString()}})`);
  </script>
</body>
</html>
"""

with open('d3_sankey.html', 'w', encoding='utf-8') as f:
    f.write(html_template)

print(f"\n✅ SUCCESS! Cycle-free D3.js Sankey saved with {len(nodes)} nodes and {len(links)} links!")
print("Refresh d3_sankey.html in your browser!")
