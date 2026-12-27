import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# Consistent results kosam seed
np.random.seed(42)

# Real-time scale: 1 Lakh unique customers -> ~3.5 - 4 Lakh event rows
NUM_CUSTOMERS = 100000
START_DATE = datetime(2026, 1, 1)

print(f"Generating LARGE real-time scale dataset for {NUM_CUSTOMERS:,} customers...")

# Channels & realistic transition rules
start_channels = ['Mobile App', 'Website', 'Ad Campaign', 'Branch Walk-in']
start_weights = [0.40, 0.30, 0.20, 0.10]

transitions = {
    'Mobile App': (['Account Page', 'KYC Upload', 'Drop-off'], [0.55, 0.25, 0.20]),
    'Website': (['Account Page', 'Call Center', 'Branch Visit', 'Drop-off'], [0.45, 0.20, 0.10, 0.25]),
    'Ad Campaign': (['Website', 'Mobile App', 'Drop-off'], [0.45, 0.35, 0.20]),
    'Branch Walk-in': (['KYC Upload', 'Account Page', 'Drop-off'], [0.50, 0.35, 0.15]),
    'Account Page': (['KYC Upload', 'Call Center', 'Drop-off'], [0.50, 0.20, 0.30]),
    'Call Center': (['KYC Upload', 'Branch Visit', 'Drop-off'], [0.40, 0.30, 0.30]),
    'Branch Visit': (['KYC Upload', 'Approved / Adopted', 'Drop-off'], [0.45, 0.35, 0.20]),
    'KYC Upload': (['Approved / Adopted', 'Branch Visit', 'Drop-off'], [0.55, 0.15, 0.30])
}

products = np.array(['Savings Account', 'Credit Card', 'Personal Loan', 'Fixed Deposit'])
cities = np.array(['Hyderabad', 'Vijayawada', 'Visakhapatnam', 'Bengaluru', 'Chennai', 'Mumbai'])

# Fast NumPy arrays to pre-generate attributes
cust_products = np.random.choice(products, size=NUM_CUSTOMERS)
cust_cities = np.random.choice(cities, size=NUM_CUSTOMERS)
start_offsets_days = np.random.randint(0, 300, size=NUM_CUSTOMERS)
start_offsets_hours = np.random.randint(8, 22, size=NUM_CUSTOMERS)
start_offsets_mins = np.random.randint(0, 60, size=NUM_CUSTOMERS)
initial_steps = np.random.choice(start_channels, size=NUM_CUSTOMERS, p=start_weights)

# Faster list collection (tuples instead of dicts)
records = []

for i in range(NUM_CUSTOMERS):
    cust_id = f"CUST_{i+1:06d}"
    prod = cust_products[i]
    city = cust_cities[i]
    
    curr_time = START_DATE + timedelta(
        days=int(start_offsets_days[i]),
        hours=int(start_offsets_hours[i]),
        minutes=int(start_offsets_mins[i])
    )
    
    curr_step = initial_steps[i]
    step_num = 1
    
    while step_num <= 6:
        records.append((
            cust_id,
            curr_time.strftime('%Y-%m-%d %H:%M:%S'),
            curr_step,
            prod,
            city,
            step_num
        ))
        
        if curr_step == 'Approved / Adopted' or curr_step == 'Drop-off':
            break
            
        next_options, probs = transitions[curr_step]
        next_step = np.random.choice(next_options, p=probs)
        
        # Realistic time gap
        if next_step == 'Branch Visit':
            gap_mins = np.random.randint(240, 4320) # 4 hrs to 3 days
        elif next_step == 'Drop-off':
            gap_mins = np.random.randint(5, 60)
        else:
            gap_mins = np.random.randint(10, 180)
            
        curr_time += timedelta(minutes=int(gap_mins))
        curr_step = next_step
        step_num += 1
        
    # Progress indicator every 25,000 customers
    if (i + 1) % 25000 == 0:
        print(f"Processed {i + 1:,} / {NUM_CUSTOMERS:,} customers...")

# Create DataFrame once at the end
print("\nBuilding DataFrame and saving to CSV...")
df = pd.DataFrame(records, columns=[
    'customer_id', 'timestamp', 'channel', 'product_interest', 'city', 'step_order'
])

output_file = 'bank_customer_journeys_lakhs.csv'
df.to_csv(output_file, index=False)

print("\n✅ SUCCESS! Large Dataset Created!")
print(f"Total Rows (Events): {len(df):,}")
print(f"Total Unique Customers: {df['customer_id'].nunique():,}")
print(f"Saved as: {output_file}")
