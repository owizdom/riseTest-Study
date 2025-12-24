import json
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
import numpy as np
from collections import defaultdict

# Load data
print("Loading data...")
with open("blocks_data.json", "r") as f:
    blocks_data = json.load(f)

with open("transactions_data.json", "r") as f:
    transactions_data = json.load(f)

with open("summary.json", "r") as f:
    summary = json.load(f)

print(f"Loaded {len(blocks_data)} blocks and {len(transactions_data)} transactions")

# Convert to DataFrames
blocks_df = pd.DataFrame(blocks_data)
transactions_df = pd.DataFrame(transactions_data)

# Convert timestamps to datetime
blocks_df['datetime'] = pd.to_datetime(blocks_df['timestamp'], unit='s')
transactions_df['datetime'] = pd.to_datetime(transactions_df['timestamp'], unit='s')

# Sort by timestamp
blocks_df = blocks_df.sort_values('timestamp')
transactions_df = transactions_df.sort_values('timestamp')

# Create figure with multiple subplots
fig = plt.figure(figsize=(20, 24))

# 1. Cumulative Unique Addresses Over Time (Upward Trend)
print("Creating chart 1: Cumulative Unique Addresses...")
ax1 = plt.subplot(4, 2, 1)

# Calculate cumulative unique addresses over time
addresses_seen = set()
cumulative_addresses = []
timestamps = []

for _, tx in transactions_df.iterrows():
    if tx['from']:
        addresses_seen.add(tx['from'])
    if tx['to']:
        addresses_seen.add(tx['to'])
    cumulative_addresses.append(len(addresses_seen))
    timestamps.append(tx['datetime'])

ax1.plot(timestamps, cumulative_addresses, linewidth=2, color='#2E86AB')
ax1.fill_between(timestamps, cumulative_addresses, alpha=0.3, color='#2E86AB')
ax1.set_title('Cumulative Unique Addresses Over Time', fontsize=14, fontweight='bold')
ax1.set_xlabel('Time', fontsize=12)
ax1.set_ylabel('Number of Unique Addresses', fontsize=12)
ax1.grid(True, alpha=0.3)
ax1.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)

# 2. Number of Transactions Over Time
print("Creating chart 2: Transactions Over Time...")
ax2 = plt.subplot(4, 2, 2)

# Group transactions by minute
tx_by_minute = transactions_df.groupby(transactions_df['datetime'].dt.floor('min')).size()
ax2.plot(tx_by_minute.index, tx_by_minute.values, marker='o', markersize=3, linewidth=1.5, color='#A23B72')
ax2.set_title('Number of Transactions Per Minute', fontsize=14, fontweight='bold')
ax2.set_xlabel('Time', fontsize=12)
ax2.set_ylabel('Number of Transactions', fontsize=12)
ax2.grid(True, alpha=0.3)
ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45)

# 3. Active Addresses Per Time Period
print("Creating chart 3: Active Addresses Per Minute...")
ax3 = plt.subplot(4, 2, 3)

# Calculate active addresses per minute
active_addresses_per_min = transactions_df.groupby(transactions_df['datetime'].dt.floor('min')).apply(
    lambda x: len(set(x['from'].dropna().tolist() + x['to'].dropna().tolist()))
)

ax3.bar(range(len(active_addresses_per_min)), active_addresses_per_min.values, color='#F18F01', alpha=0.7)
ax3.set_title('Active Addresses Per Minute', fontsize=14, fontweight='bold')
ax3.set_xlabel('Minute', fontsize=12)
ax3.set_ylabel('Number of Active Addresses', fontsize=12)
ax3.grid(True, alpha=0.3, axis='y')

# 4. Money Sent (Value Transferred) Over Time
print("Creating chart 4: Value Transferred Over Time...")
ax4 = plt.subplot(4, 2, 4)

# Convert value from wei to ETH and group by minute
transactions_df['value_eth'] = transactions_df['value'] / 1e18
value_by_minute = transactions_df.groupby(transactions_df['datetime'].dt.floor('min'))['value_eth'].sum()

ax4.plot(value_by_minute.index, value_by_minute.values, marker='o', markersize=4, linewidth=2, color='#C73E1D')
ax4.fill_between(value_by_minute.index, value_by_minute.values, alpha=0.3, color='#C73E1D')
ax4.set_title('Total Value Transferred Per Minute (ETH)', fontsize=14, fontweight='bold')
ax4.set_xlabel('Time', fontsize=12)
ax4.set_ylabel('Value (ETH)', fontsize=12)
ax4.grid(True, alpha=0.3)
ax4.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
plt.setp(ax4.xaxis.get_majorticklabels(), rotation=45)

# 5. Transactions Per Block
print("Creating chart 5: Transactions Per Block...")
ax5 = plt.subplot(4, 2, 5)

tx_per_block = transactions_df.groupby('block_number').size()
ax5.plot(tx_per_block.index, tx_per_block.values, marker='.', markersize=2, linewidth=1, color='#6A4C93', alpha=0.7)
ax5.set_title('Number of Transactions Per Block', fontsize=14, fontweight='bold')
ax5.set_xlabel('Block Number', fontsize=12)
ax5.set_ylabel('Number of Transactions', fontsize=12)
ax5.grid(True, alpha=0.3)

# 6. Gas Usage Over Time
print("Creating chart 6: Gas Usage Over Time...")
ax6 = plt.subplot(4, 2, 6)

gas_by_minute = blocks_df.groupby(blocks_df['datetime'].dt.floor('min'))['gas_used'].sum()
ax6.plot(gas_by_minute.index, gas_by_minute.values, marker='o', markersize=3, linewidth=1.5, color='#06A77D')
ax6.set_title('Total Gas Used Per Minute', fontsize=14, fontweight='bold')
ax6.set_xlabel('Time', fontsize=12)
ax6.set_ylabel('Gas Used', fontsize=12)
ax6.grid(True, alpha=0.3)
ax6.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
plt.setp(ax6.xaxis.get_majorticklabels(), rotation=45)

# 7. New Addresses Per Minute (First Appearance)
print("Creating chart 7: New Addresses Per Minute...")
ax7 = plt.subplot(4, 2, 7)

addresses_seen = set()
new_addresses_per_min = defaultdict(int)
current_minute = None

for _, tx in transactions_df.iterrows():
    minute = tx['datetime'].floor('min')
    if minute != current_minute:
        current_minute = minute
    
    if tx['from'] and tx['from'] not in addresses_seen:
        addresses_seen.add(tx['from'])
        new_addresses_per_min[current_minute] += 1
    if tx['to'] and tx['to'] not in addresses_seen:
        addresses_seen.add(tx['to'])
        new_addresses_per_min[current_minute] += 1

new_addr_df = pd.DataFrame(list(new_addresses_per_min.items()), columns=['datetime', 'new_addresses'])
new_addr_df['datetime'] = pd.to_datetime(new_addr_df['datetime'])
new_addr_df = new_addr_df.sort_values('datetime')

ax7.bar(range(len(new_addr_df)), new_addr_df['new_addresses'].values, color='#FF6B6B', alpha=0.7)
ax7.set_title('New Addresses (First Appearance) Per Minute', fontsize=14, fontweight='bold')
ax7.set_xlabel('Minute', fontsize=12)
ax7.set_ylabel('Number of New Addresses', fontsize=12)
ax7.grid(True, alpha=0.3, axis='y')

# 8. Transaction Value Distribution
print("Creating chart 8: Transaction Value Distribution...")
ax8 = plt.subplot(4, 2, 8)

# Filter out zero-value transactions for better visualization
non_zero_values = transactions_df[transactions_df['value_eth'] > 0]['value_eth']
if len(non_zero_values) > 0:
    ax8.hist(non_zero_values, bins=50, color='#4ECDC4', alpha=0.7, edgecolor='black')
    ax8.set_yscale('log')
    ax8.set_title('Transaction Value Distribution (Non-Zero)', fontsize=14, fontweight='bold')
    ax8.set_xlabel('Value (ETH)', fontsize=12)
    ax8.set_ylabel('Frequency (Log Scale)', fontsize=12)
    ax8.grid(True, alpha=0.3, axis='y')
else:
    ax8.text(0.5, 0.5, 'No non-zero value transactions', ha='center', va='center', transform=ax8.transAxes)
    ax8.set_title('Transaction Value Distribution', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('blockchain_charts.png', dpi=300, bbox_inches='tight')
print("\n✅ All charts saved to 'blockchain_charts.png'")

# Create a separate detailed chart for cumulative addresses (the main requested chart)
fig2, ax = plt.subplots(figsize=(14, 8))

# Recalculate for smoother line
addresses_seen = set()
cumulative_addresses = []
timestamps = []

# Sample every 100th transaction for smoother visualization if dataset is large
step = max(1, len(transactions_df) // 10000)

for idx, (_, tx) in enumerate(transactions_df.iterrows()):
    if idx % step == 0 or idx == len(transactions_df) - 1:
        if tx['from']:
            addresses_seen.add(tx['from'])
        if tx['to']:
            addresses_seen.add(tx['to'])
        cumulative_addresses.append(len(addresses_seen))
        timestamps.append(tx['datetime'])

ax.plot(timestamps, cumulative_addresses, linewidth=3, color='#2E86AB', label='Cumulative Unique Addresses')
ax.fill_between(timestamps, cumulative_addresses, alpha=0.3, color='#2E86AB')

# Add trend line
if len(cumulative_addresses) > 1:
    z = np.polyfit(range(len(cumulative_addresses)), cumulative_addresses, 1)
    p = np.poly1d(z)
    ax.plot(timestamps, p(range(len(cumulative_addresses))), "--", linewidth=2, color='#FF6B6B', alpha=0.7, label='Trend Line')

ax.set_title('Upward Trend: Cumulative Unique Addresses Over Time', fontsize=16, fontweight='bold', pad=20)
ax.set_xlabel('Time', fontsize=14, fontweight='bold')
ax.set_ylabel('Number of Unique Addresses', fontsize=14, fontweight='bold')
ax.grid(True, alpha=0.3, linestyle='--')
ax.legend(fontsize=12)
ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)

# Add statistics text
final_count = cumulative_addresses[-1] if cumulative_addresses else 0
initial_count = cumulative_addresses[0] if cumulative_addresses else 0
growth = final_count - initial_count
growth_pct = (growth / initial_count * 100) if initial_count > 0 else 0

stats_text = f'Total Unique Addresses: {final_count:,}\n'
stats_text += f'Growth: +{growth:,} addresses\n'
stats_text += f'Growth Rate: {growth_pct:.1f}%'

ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, fontsize=11,
        verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

plt.tight_layout()
plt.savefig('addresses_trend_chart.png', dpi=300, bbox_inches='tight')
print("✅ Detailed addresses trend chart saved to 'addresses_trend_chart.png'")

print("\n" + "="*70)
print("Chart Generation Complete!")
print("="*70)
print(f"📊 Generated 8 charts showing:")
print(f"   1. Cumulative Unique Addresses (Upward Trend)")
print(f"   2. Number of Transactions Over Time")
print(f"   3. Active Addresses Per Minute")
print(f"   4. Value Transferred Over Time")
print(f"   5. Transactions Per Block")
print(f"   6. Gas Usage Over Time")
print(f"   7. New Addresses Per Minute")
print(f"   8. Transaction Value Distribution")
print(f"\n📁 Files created:")
print(f"   - blockchain_charts.png (all 8 charts)")
print(f"   - addresses_trend_chart.png (detailed addresses trend)")

