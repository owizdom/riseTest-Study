import json
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
from datetime import datetime

# Load data
print("Loading data for block pattern visualizations...")
with open("blocks_data.json", "r") as f:
    blocks_data = json.load(f)

with open("transactions_data.json", "r") as f:
    transactions_data = json.load(f)

blocks_df = pd.DataFrame(blocks_data)
transactions_df = pd.DataFrame(transactions_data)

# Convert timestamps
blocks_df['datetime'] = pd.to_datetime(blocks_df['timestamp'], unit='s')
transactions_df['datetime'] = pd.to_datetime(transactions_df['timestamp'], unit='s')

# Sort by block number
blocks_df = blocks_df.sort_values('number')
transactions_df = transactions_df.sort_values('block_number')

print(f"Loaded {len(blocks_df)} blocks and {len(transactions_df)} transactions")

# Calculate additional metrics
blocks_df['gas_utilization'] = (blocks_df['gas_used'] / blocks_df['gas_limit']) * 100
blocks_df['gas_per_tx'] = blocks_df['gas_used'] / blocks_df['transaction_count']
blocks_df['block_interval'] = blocks_df['timestamp'].diff()

# Create comprehensive figure
fig = plt.figure(figsize=(20, 28))

# 1. Transactions Per Block Over Time
print("Creating chart 1: Transactions Per Block Over Time...")
ax1 = plt.subplot(6, 2, 1)
ax1.plot(blocks_df['number'], blocks_df['transaction_count'], marker='o', markersize=2, linewidth=0.5, color='#2E86AB', alpha=0.7)
ax1.axhline(y=blocks_df['transaction_count'].mean(), color='red', linestyle='--', linewidth=2, label=f'Average: {blocks_df["transaction_count"].mean():.0f}')
ax1.set_title('Transactions Per Block Over Time', fontsize=14, fontweight='bold')
ax1.set_xlabel('Block Number', fontsize=12)
ax1.set_ylabel('Number of Transactions', fontsize=12)
ax1.grid(True, alpha=0.3)
ax1.legend()

# 2. Gas Utilization Over Time
print("Creating chart 2: Gas Utilization Over Time...")
ax2 = plt.subplot(6, 2, 2)
ax2.plot(blocks_df['number'], blocks_df['gas_utilization'], marker='o', markersize=2, linewidth=0.5, color='#A23B72', alpha=0.7)
ax2.axhline(y=blocks_df['gas_utilization'].mean(), color='red', linestyle='--', linewidth=2, label=f'Average: {blocks_df["gas_utilization"].mean():.1f}%')
ax2.set_title('Gas Utilization Over Time', fontsize=14, fontweight='bold')
ax2.set_xlabel('Block Number', fontsize=12)
ax2.set_ylabel('Gas Utilization (%)', fontsize=12)
ax2.grid(True, alpha=0.3)
ax2.legend()

# 3. Gas Used Per Block
print("Creating chart 3: Gas Used Per Block...")
ax3 = plt.subplot(6, 2, 3)
ax3.plot(blocks_df['number'], blocks_df['gas_used'], marker='o', markersize=2, linewidth=0.5, color='#F18F01', alpha=0.7)
ax3.axhline(y=blocks_df['gas_used'].mean(), color='red', linestyle='--', linewidth=2, label=f'Average: {blocks_df["gas_used"].mean():,.0f}')
ax3.axhline(y=blocks_df['gas_limit'].iloc[0], color='orange', linestyle='--', linewidth=2, label=f'Gas Limit: {blocks_df["gas_limit"].iloc[0]:,}')
ax3.set_title('Gas Used Per Block', fontsize=14, fontweight='bold')
ax3.set_xlabel('Block Number', fontsize=12)
ax3.set_ylabel('Gas Used', fontsize=12)
ax3.grid(True, alpha=0.3)
ax3.legend()

# 4. Transaction Count Distribution (Histogram)
print("Creating chart 4: Transaction Count Distribution...")
ax4 = plt.subplot(6, 2, 4)
ax4.hist(blocks_df['transaction_count'], bins=50, color='#C73E1D', alpha=0.7, edgecolor='black')
ax4.axvline(x=blocks_df['transaction_count'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {blocks_df["transaction_count"].mean():.0f}')
ax4.axvline(x=blocks_df['transaction_count'].median(), color='blue', linestyle='--', linewidth=2, label=f'Median: {blocks_df["transaction_count"].median():.0f}')
ax4.set_title('Distribution of Transactions Per Block', fontsize=14, fontweight='bold')
ax4.set_xlabel('Number of Transactions', fontsize=12)
ax4.set_ylabel('Frequency (Number of Blocks)', fontsize=12)
ax4.grid(True, alpha=0.3, axis='y')
ax4.legend()

# 5. Gas Utilization Distribution
print("Creating chart 5: Gas Utilization Distribution...")
ax5 = plt.subplot(6, 2, 5)
ax5.hist(blocks_df['gas_utilization'], bins=50, color='#06A77D', alpha=0.7, edgecolor='black')
ax5.axvline(x=blocks_df['gas_utilization'].mean(), color='red', linestyle='--', linewidth=2, label=f'Mean: {blocks_df["gas_utilization"].mean():.1f}%')
ax5.set_title('Distribution of Gas Utilization', fontsize=14, fontweight='bold')
ax5.set_xlabel('Gas Utilization (%)', fontsize=12)
ax5.set_ylabel('Frequency (Number of Blocks)', fontsize=12)
ax5.grid(True, alpha=0.3, axis='y')
ax5.legend()

# 6. Gas Per Transaction Over Time
print("Creating chart 6: Gas Per Transaction Over Time...")
ax6 = plt.subplot(6, 2, 6)
ax6.plot(blocks_df['number'], blocks_df['gas_per_tx'], marker='o', markersize=2, linewidth=0.5, color='#6A4C93', alpha=0.7)
ax6.axhline(y=blocks_df['gas_per_tx'].mean(), color='red', linestyle='--', linewidth=2, label=f'Average: {blocks_df["gas_per_tx"].mean():,.0f}')
ax6.set_title('Gas Per Transaction Over Time', fontsize=14, fontweight='bold')
ax6.set_xlabel('Block Number', fontsize=12)
ax6.set_ylabel('Gas Per Transaction', fontsize=12)
ax6.grid(True, alpha=0.3)
ax6.legend()

# 7. Block Interval Analysis
print("Creating chart 7: Block Interval Analysis...")
ax7 = plt.subplot(6, 2, 7)
block_intervals = blocks_df['block_interval'].dropna()
ax7.plot(blocks_df['number'][1:], block_intervals, marker='o', markersize=2, linewidth=0.5, color='#FF6B6B', alpha=0.7)
ax7.axhline(y=block_intervals.mean(), color='red', linestyle='--', linewidth=2, label=f'Average: {block_intervals.mean():.2f}s')
ax7.set_title('Block Interval (Time Between Blocks)', fontsize=14, fontweight='bold')
ax7.set_xlabel('Block Number', fontsize=12)
ax7.set_ylabel('Interval (seconds)', fontsize=12)
ax7.grid(True, alpha=0.3)
ax7.legend()

# 8. Transactions Per Block vs Gas Utilization (Scatter)
print("Creating chart 8: Transactions vs Gas Utilization...")
ax8 = plt.subplot(6, 2, 8)
scatter = ax8.scatter(blocks_df['transaction_count'], blocks_df['gas_utilization'], 
                     c=blocks_df['gas_per_tx'], cmap='viridis', alpha=0.6, s=30)
ax8.set_title('Transactions Per Block vs Gas Utilization', fontsize=14, fontweight='bold')
ax8.set_xlabel('Number of Transactions', fontsize=12)
ax8.set_ylabel('Gas Utilization (%)', fontsize=12)
ax8.grid(True, alpha=0.3)
cbar = plt.colorbar(scatter, ax=ax8)
cbar.set_label('Gas Per Transaction', fontsize=10)

# 9. Cumulative Transactions Over Time
print("Creating chart 9: Cumulative Transactions...")
ax9 = plt.subplot(6, 2, 9)
cumulative_tx = blocks_df['transaction_count'].cumsum()
ax9.plot(blocks_df['datetime'], cumulative_tx, linewidth=2, color='#4ECDC4')
ax9.fill_between(blocks_df['datetime'], cumulative_tx, alpha=0.3, color='#4ECDC4')
ax9.set_title('Cumulative Transactions Over Time', fontsize=14, fontweight='bold')
ax9.set_xlabel('Time', fontsize=12)
ax9.set_ylabel('Cumulative Transactions', fontsize=12)
ax9.grid(True, alpha=0.3)
ax9.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
plt.setp(ax9.xaxis.get_majorticklabels(), rotation=45)

# 10. Transactions Per Minute
print("Creating chart 10: Transactions Per Minute...")
ax10 = plt.subplot(6, 2, 10)
blocks_df['minute'] = blocks_df['datetime'].dt.floor('min')
tx_per_minute = blocks_df.groupby('minute')['transaction_count'].sum()
ax10.bar(range(len(tx_per_minute)), tx_per_minute.values, color='#FFA07A', alpha=0.7, edgecolor='black')
ax10.set_title('Total Transactions Per Minute', fontsize=14, fontweight='bold')
ax10.set_xlabel('Minute', fontsize=12)
ax10.set_ylabel('Number of Transactions', fontsize=12)
ax10.grid(True, alpha=0.3, axis='y')

# 11. Block Activity Heatmap (Transactions vs Gas)
print("Creating chart 11: Block Activity Heatmap...")
ax11 = plt.subplot(6, 2, 11)
# Create 2D histogram
H, xedges, yedges = np.histogram2d(blocks_df['transaction_count'], 
                                    blocks_df['gas_utilization'], 
                                    bins=30)
im = ax11.imshow(H.T, origin='lower', aspect='auto', cmap='YlOrRd', 
                 extent=[xedges[0], xedges[-1], yedges[0], yedges[-1]])
ax11.set_title('Block Activity Heatmap (Tx Count vs Gas Utilization)', fontsize=14, fontweight='bold')
ax11.set_xlabel('Number of Transactions', fontsize=12)
ax11.set_ylabel('Gas Utilization (%)', fontsize=12)
cbar = plt.colorbar(im, ax=ax11)
cbar.set_label('Number of Blocks', fontsize=10)

# 12. Top Blocks by Transaction Count
print("Creating chart 12: Top Blocks by Transaction Count...")
ax12 = plt.subplot(6, 2, 12)
top_blocks = blocks_df.nlargest(20, 'transaction_count')
bars = ax12.barh(range(len(top_blocks)), top_blocks['transaction_count'].values, color='#E63946', alpha=0.7)
ax12.set_yticks(range(len(top_blocks)))
ax12.set_yticklabels([f"Block {int(n)}" for n in top_blocks['number'].values], fontsize=8)
ax12.set_title('Top 20 Blocks by Transaction Count', fontsize=14, fontweight='bold')
ax12.set_xlabel('Number of Transactions', fontsize=12)
ax12.grid(True, alpha=0.3, axis='x')
# Add value labels on bars
for i, (idx, row) in enumerate(top_blocks.iterrows()):
    ax12.text(row['transaction_count'], i, f" {int(row['transaction_count'])}", 
              va='center', fontsize=8)

plt.tight_layout()
plt.savefig('block_patterns_analysis.png', dpi=300, bbox_inches='tight')
print("\n✅ Block patterns visualization saved to 'block_patterns_analysis.png'")

# Create a second figure for time-series patterns
fig2, axes = plt.subplots(3, 1, figsize=(16, 12))

# Time series of transactions per block
print("Creating time-series chart 1: Transactions Over Time...")
axes[0].plot(blocks_df['datetime'], blocks_df['transaction_count'], 
             marker='o', markersize=3, linewidth=1, color='#2E86AB', alpha=0.7)
axes[0].axhline(y=blocks_df['transaction_count'].mean(), color='red', linestyle='--', 
                linewidth=2, label=f'Average: {blocks_df["transaction_count"].mean():.0f}')
axes[0].set_title('Transactions Per Block Over Time', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Time', fontsize=12)
axes[0].set_ylabel('Number of Transactions', fontsize=12)
axes[0].grid(True, alpha=0.3)
axes[0].legend()
axes[0].xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
plt.setp(axes[0].xaxis.get_majorticklabels(), rotation=45)

# Time series of gas utilization
print("Creating time-series chart 2: Gas Utilization Over Time...")
axes[1].plot(blocks_df['datetime'], blocks_df['gas_utilization'], 
             marker='o', markersize=3, linewidth=1, color='#A23B72', alpha=0.7)
axes[1].axhline(y=blocks_df['gas_utilization'].mean(), color='red', linestyle='--', 
                linewidth=2, label=f'Average: {blocks_df["gas_utilization"].mean():.1f}%')
axes[1].set_title('Gas Utilization Over Time', fontsize=14, fontweight='bold')
axes[1].set_xlabel('Time', fontsize=12)
axes[1].set_ylabel('Gas Utilization (%)', fontsize=12)
axes[1].grid(True, alpha=0.3)
axes[1].legend()
axes[1].xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
plt.setp(axes[1].xaxis.get_majorticklabels(), rotation=45)

# Time series of gas used
print("Creating time-series chart 3: Gas Used Over Time...")
axes[2].plot(blocks_df['datetime'], blocks_df['gas_used'], 
             marker='o', markersize=3, linewidth=1, color='#F18F01', alpha=0.7)
axes[2].axhline(y=blocks_df['gas_used'].mean(), color='red', linestyle='--', 
                linewidth=2, label=f'Average: {blocks_df["gas_used"].mean():,.0f}')
axes[2].axhline(y=blocks_df['gas_limit'].iloc[0], color='orange', linestyle='--', 
                linewidth=2, label=f'Gas Limit: {blocks_df["gas_limit"].iloc[0]:,}')
axes[2].set_title('Gas Used Per Block Over Time', fontsize=14, fontweight='bold')
axes[2].set_xlabel('Time', fontsize=12)
axes[2].set_ylabel('Gas Used', fontsize=12)
axes[2].grid(True, alpha=0.3)
axes[2].legend()
axes[2].xaxis.set_major_formatter(mdates.DateFormatter('%H:%M:%S'))
plt.setp(axes[2].xaxis.get_majorticklabels(), rotation=45)

plt.tight_layout()
plt.savefig('block_patterns_timeseries.png', dpi=300, bbox_inches='tight')
print("✅ Time-series block patterns saved to 'block_patterns_timeseries.png'")

# Create correlation matrix visualization
print("Creating correlation analysis...")
fig3, ax = plt.subplots(figsize=(10, 8))

# Calculate correlations
correlation_data = blocks_df[['transaction_count', 'gas_used', 'gas_utilization', 
                              'gas_per_tx', 'base_fee']].corr()

im = ax.imshow(correlation_data, cmap='coolwarm', aspect='auto', vmin=-1, vmax=1)
ax.set_xticks(range(len(correlation_data.columns)))
ax.set_yticks(range(len(correlation_data.columns)))
ax.set_xticklabels(correlation_data.columns, rotation=45, ha='right')
ax.set_yticklabels(correlation_data.columns)
ax.set_title('Block Metrics Correlation Matrix', fontsize=14, fontweight='bold')

# Add text annotations
for i in range(len(correlation_data.columns)):
    for j in range(len(correlation_data.columns)):
        text = ax.text(j, i, f'{correlation_data.iloc[i, j]:.2f}',
                      ha="center", va="center", color="black", fontweight='bold')

cbar = plt.colorbar(im, ax=ax)
cbar.set_label('Correlation Coefficient', fontsize=12)

plt.tight_layout()
plt.savefig('block_correlations.png', dpi=300, bbox_inches='tight')
print("✅ Correlation matrix saved to 'block_correlations.png'")

print("\n" + "="*80)
print("ALL BLOCK PATTERN VISUALIZATIONS COMPLETE!")
print("="*80)
print("📁 Files created:")
print("   - block_patterns_analysis.png (12 comprehensive charts)")
print("   - block_patterns_timeseries.png (3 time-series charts)")
print("   - block_correlations.png (correlation matrix)")


