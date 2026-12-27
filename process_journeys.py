import pandas as pd

print("Loading 3.5 Lakh+ rows dataset...")
df = pd.read_csv('bank_customer_journeys_lakhs.csv')
df['timestamp'] = pd.to_datetime(df['timestamp'])

# 1. Sort by customer and step order (Sessionization)
df = df.sort_values(by=['customer_id', 'step_order', 'timestamp']).reset_index(drop=True)

# 2. Create Source -> Target transitions within each customer journey
df['next_channel'] = df.groupby('customer_id')['channel'].shift(-1)

# Filter valid transitions (where next_channel exists)
transitions = df.dropna(subset=['next_channel']).copy()

# 3. Compute Path Frequencies (For Sankey Diagram)
sankey_links = (
    transitions.groupby(['channel', 'next_channel'])
    .size()
    .reset_index(name='count')
)
sankey_links.columns = ['source', 'target', 'value']
sankey_links = sankey_links.sort_values(by='value', ascending=False)
sankey_links.to_csv('sankey_links.csv', index=False)

# 4. Drop-off Analysis (Where are we losing the most customers?)
channel_totals = df.groupby('channel').size().reset_index(name='total_visits')
dropoffs = (
    transitions[transitions['next_channel'] == 'Drop-off']
    .groupby('channel')
    .size()
    .reset_index(name='dropped_count')
)

dropoff_summary = pd.merge(channel_totals, dropoffs, on='channel', how='left')
dropoff_summary['dropped_count'] = dropoff_summary['dropped_count'].fillna(0).astype(int)
dropoff_summary['drop_off_rate_pct'] = (
    (dropoff_summary['dropped_count'] / dropoff_summary['total_visits']) * 100
).round(2)

# Exclude terminal nodes for clean ranking
dropoff_summary = dropoff_summary[
    ~dropoff_summary['channel'].isin(['Drop-off', 'Approved / Adopted'])
].sort_values(by='drop_off_rate_pct', ascending=False)

dropoff_summary.to_csv('dropoff_summary.csv', index=False)

# 5. Time-to-Conversion Distribution (in Hours)
journey_times = df.groupby('customer_id').agg(
    start_time=('timestamp', 'min'),
    end_time=('timestamp', 'max'),
    final_step=('channel', 'last'),
    product=('product_interest', 'first'),
    city=('city', 'first')
).reset_index()

journey_times['duration_hours'] = (
    (journey_times['end_time'] - journey_times['start_time']).dt.total_seconds() / 3600
).round(2)

converted = journey_times[journey_times['final_step'] == 'Approved / Adopted'].copy()
converted[['customer_id', 'product', 'city', 'duration_hours']].to_csv(
    'time_to_conversion.csv', index=False
)

# Print Key Insights
print("\n✅ SUCCESS! Processing Complete!")
print("-" * 50)
print(f"Total Transitions Found: {len(transitions):,}")
print(f"Unique Sankey Links (Paths): {len(sankey_links)}")
print(f"Total Converted Customers: {len(converted):,} ({(len(converted)/100000)*100:.2f}%)")
print(f"Avg Time to Conversion: {converted['duration_hours'].mean():.2f} hours")
print("-" * 50)

print("\n🔴 BIGGEST DROP-OFF CHANNELS (Top 5):")
print(dropoff_summary[['channel', 'total_visits', 'dropped_count', 'drop_off_rate_pct']].head().to_string(index=False))

print("\nSaved files:")
print("1. sankey_links.csv")
print("2. dropoff_summary.csv")
print("3. time_to_conversion.csv")
