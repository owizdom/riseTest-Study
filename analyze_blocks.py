import json
import pandas as pd
import numpy as np
from datetime import datetime
from collections import Counter

# Load data
print("=" * 100)
print("DEEP BLOCK ANALYSIS - RISE TESTNET")
print("=" * 100)
print("\nLoading data...")

with open("blocks_data.json", "r") as f:
    blocks_data = json.load(f)

with open("transactions_data.json", "r") as f:
    transactions_data = json.load(f)

with open("summary.json", "r") as f:
    summary = json.load(f)

blocks_df = pd.DataFrame(blocks_data)
transactions_df = pd.DataFrame(transactions_data)

# Convert timestamps
blocks_df['datetime'] = pd.to_datetime(blocks_df['timestamp'], unit='s')
transactions_df['datetime'] = pd.to_datetime(transactions_df['timestamp'], unit='s')

print(f"✓ Loaded {len(blocks_df)} blocks")
print(f"✓ Loaded {len(transactions_df)} transactions\n")

# 1. BLOCK STRUCTURE ANALYSIS
print("=" * 100)
print("1. BLOCK STRUCTURE & METADATA")
print("=" * 100)

print(f"\nBlock Range:")
print(f"  • First Block: {blocks_df['number'].min():,}")
print(f"  • Last Block: {blocks_df['number'].max():,}")
print(f"  • Total Blocks: {len(blocks_df):,}")
print(f"  • Block Gap: {blocks_df['number'].max() - blocks_df['number'].min():,} blocks")

print(f"\nBlock Timestamps:")
first_block_time = datetime.fromtimestamp(blocks_df['timestamp'].min())
last_block_time = datetime.fromtimestamp(blocks_df['timestamp'].max())
print(f"  • First Block Time: {first_block_time}")
print(f"  • Last Block Time: {last_block_time}")
time_span = blocks_df['timestamp'].max() - blocks_df['timestamp'].min()
print(f"  • Time Span: {time_span:.0f} seconds ({time_span/60:.2f} minutes)")

# Block intervals
blocks_sorted = blocks_df.sort_values('number')
block_intervals = blocks_sorted['timestamp'].diff().dropna()
avg_block_time = block_intervals.mean()
print(f"\nBlock Timing:")
print(f"  • Average Block Time: {avg_block_time:.2f} seconds")
print(f"  • Min Block Interval: {block_intervals.min():.2f} seconds")
print(f"  • Max Block Interval: {block_intervals.max():.2f} seconds")
print(f"  • Median Block Interval: {block_intervals.median():.2f} seconds")
print(f"  • Standard Deviation: {block_intervals.std():.2f} seconds")

# 2. GAS ANALYSIS
print("\n" + "=" * 100)
print("2. GAS USAGE ANALYSIS")
print("=" * 100)

gas_used = blocks_df['gas_used']
gas_limit = blocks_df['gas_limit'].iloc[0]
gas_utilization = (gas_used / gas_limit) * 100

print(f"\nGas Limits:")
print(f"  • Gas Limit: {gas_limit:,}")
print(f"  • Average Gas Used: {gas_used.mean():,.0f}")
print(f"  • Min Gas Used: {gas_used.min():,}")
print(f"  • Max Gas Used: {gas_used.max():,}")
print(f"  • Median Gas Used: {gas_used.median():,.0f}")
print(f"  • Standard Deviation: {gas_used.std():,.0f}")

print(f"\nGas Utilization:")
print(f"  • Average Utilization: {gas_utilization.mean():.2f}%")
print(f"  • Min Utilization: {gas_utilization.min():.2f}%")
print(f"  • Max Utilization: {gas_utilization.max():.2f}%")
print(f"  • Median Utilization: {gas_utilization.median():.2f}%")

# Gas efficiency
avg_gas_per_tx = gas_used / blocks_df['transaction_count']
print(f"\nGas Efficiency:")
print(f"  • Average Gas per Transaction: {avg_gas_per_tx.mean():,.0f}")
print(f"  • Min Gas per Transaction: {avg_gas_per_tx.min():,.0f}")
print(f"  • Max Gas per Transaction: {avg_gas_per_tx.max():,.0f}")

# 3. TRANSACTION DISTRIBUTION IN BLOCKS
print("\n" + "=" * 100)
print("3. TRANSACTION DISTRIBUTION ACROSS BLOCKS")
print("=" * 100)

tx_per_block = blocks_df['transaction_count']
print(f"\nTransaction Count per Block:")
print(f"  • Average: {tx_per_block.mean():.2f} transactions/block")
print(f"  • Min: {tx_per_block.min()} transactions")
print(f"  • Max: {tx_per_block.max()} transactions")
print(f"  • Median: {tx_per_block.median():.0f} transactions")
print(f"  • Standard Deviation: {tx_per_block.std():.2f}")

# Distribution bins
print(f"\nTransaction Count Distribution:")
bins = [0, 10, 50, 100, 200, 300, 400, 500, 600]
labels = ['0-10', '10-50', '50-100', '100-200', '200-300', '300-400', '400-500', '500+']
tx_distribution = pd.cut(tx_per_block, bins=bins, labels=labels, include_lowest=True)
dist_counts = tx_distribution.value_counts().sort_index()
for label, count in dist_counts.items():
    pct = (count / len(blocks_df)) * 100
    print(f"  • {label} tx: {count} blocks ({pct:.1f}%)")

# Verify with actual transaction data
tx_by_block = transactions_df.groupby('block_number').size()
print(f"\nVerification (from transaction data):")
print(f"  • Average: {tx_by_block.mean():.2f} transactions/block")
print(f"  • Min: {tx_by_block.min()} transactions")
print(f"  • Max: {tx_by_block.max()} transactions")

# 4. BLOCK FULLNESS ANALYSIS
print("\n" + "=" * 100)
print("4. BLOCK FULLNESS & UTILIZATION")
print("=" * 100)

# Categorize blocks by fullness
fullness_categories = pd.cut(gas_utilization, 
                             bins=[0, 10, 25, 50, 75, 90, 100], 
                             labels=['<10%', '10-25%', '25-50%', '50-75%', '75-90%', '90-100%'])
fullness_counts = fullness_categories.value_counts().sort_index()

print(f"\nBlocks by Gas Utilization:")
for category, count in fullness_counts.items():
    pct = (count / len(blocks_df)) * 100
    print(f"  • {category}: {count} blocks ({pct:.1f}%)")

# Empty or near-empty blocks
empty_blocks = (tx_per_block == 0).sum()
low_tx_blocks = (tx_per_block < 10).sum()
print(f"\nBlock Activity:")
print(f"  • Empty blocks (0 tx): {empty_blocks} ({empty_blocks/len(blocks_df)*100:.1f}%)")
print(f"  • Low activity blocks (<10 tx): {low_tx_blocks} ({low_tx_blocks/len(blocks_df)*100:.1f}%)")
print(f"  • High activity blocks (>200 tx): {(tx_per_block > 200).sum()} ({(tx_per_block > 200).sum()/len(blocks_df)*100:.1f}%)")

# 5. BASE FEE ANALYSIS
print("\n" + "=" * 100)
print("5. BASE FEE ANALYSIS")
print("=" * 100)

base_fees = blocks_df['base_fee'].dropna()
if len(base_fees) > 0:
    print(f"\nBase Fee per Gas:")
    print(f"  • Average: {base_fees.mean():.2f} wei")
    print(f"  • Min: {base_fees.min():.2f} wei")
    print(f"  • Max: {base_fees.max():.2f} wei")
    print(f"  • Median: {base_fees.median():.2f} wei")
    print(f"  • Unique values: {base_fees.nunique()}")
    print(f"  • Most common: {base_fees.mode().iloc[0] if len(base_fees.mode()) > 0 else 'N/A'} wei")
else:
    print("  • No base fee data available")

# 6. BLOCK PATTERNS & ANOMALIES
print("\n" + "=" * 100)
print("6. BLOCK PATTERNS & ANOMALIES")
print("=" * 100)

# Find blocks with unusual characteristics
print(f"\nUnusual Blocks:")

# Blocks with very high transaction count
high_tx_blocks = blocks_df[blocks_df['transaction_count'] > tx_per_block.quantile(0.95)]
print(f"  • Blocks with >95th percentile transactions ({tx_per_block.quantile(0.95):.0f}+ tx): {len(high_tx_blocks)}")
if len(high_tx_blocks) > 0:
    print(f"    Top 5 highest tx blocks:")
    for _, block in high_tx_blocks.nlargest(5, 'transaction_count').iterrows():
        print(f"      Block {block['number']}: {block['transaction_count']} transactions, {block['gas_used']:,} gas")

# Blocks with very low transaction count
low_tx_blocks_df = blocks_df[blocks_df['transaction_count'] < tx_per_block.quantile(0.05)]
print(f"  • Blocks with <5th percentile transactions ({tx_per_block.quantile(0.05):.0f}- tx): {len(low_tx_blocks_df)}")

# Blocks with high gas utilization
high_gas_blocks = blocks_df[gas_utilization > gas_utilization.quantile(0.95)]
print(f"  • Blocks with >95th percentile gas usage ({gas_utilization.quantile(0.95):.1f}%+): {len(high_gas_blocks)}")

# Blocks with low gas utilization
low_gas_blocks = blocks_df[gas_utilization < gas_utilization.quantile(0.05)]
print(f"  • Blocks with <5th percentile gas usage ({gas_utilization.quantile(0.05):.1f}%-): {len(low_gas_blocks)}")

# 7. TRANSACTION CONTENT IN BLOCKS
print("\n" + "=" * 100)
print("7. TRANSACTION CONTENT ANALYSIS PER BLOCK")
print("=" * 100)

# Merge block and transaction data
block_tx_analysis = transactions_df.groupby('block_number').agg({
    'value': ['sum', 'count', lambda x: (x == 0).sum()],
    'gas': 'sum',
    'gas_price': 'mean',
    'from': 'nunique',
    'to': 'nunique'
}).reset_index()

block_tx_analysis.columns = ['block_number', 'total_value', 'tx_count', 'zero_value_count', 
                              'total_gas', 'avg_gas_price', 'unique_senders', 'unique_receivers']

# Add block info
block_tx_analysis = block_tx_analysis.merge(
    blocks_df[['number', 'timestamp', 'gas_used', 'transaction_count']],
    left_on='block_number', right_on='number', how='left'
)

print(f"\nAverage per Block:")
print(f"  • Total Value: {block_tx_analysis['total_value'].sum() / 1e18 / len(block_tx_analysis):.6f} ETH")
print(f"  • Zero-Value Transactions: {block_tx_analysis['zero_value_count'].mean():.1f} per block")
print(f"  • Unique Senders: {block_tx_analysis['unique_senders'].mean():.1f} per block")
print(f"  • Unique Receivers: {block_tx_analysis['unique_receivers'].mean():.1f} per block")
print(f"  • Average Gas Price: {block_tx_analysis['avg_gas_price'].mean():.2f} wei")

# 8. BLOCK SEQUENCE ANALYSIS
print("\n" + "=" * 100)
print("8. BLOCK SEQUENCE & CONTINUITY")
print("=" * 100)

# Check for missing blocks
expected_blocks = set(range(blocks_df['number'].min(), blocks_df['number'].max() + 1))
actual_blocks = set(blocks_df['number'])
missing_blocks = expected_blocks - actual_blocks

print(f"\nBlock Continuity:")
print(f"  • Expected blocks: {len(expected_blocks)}")
print(f"  • Actual blocks: {len(actual_blocks)}")
print(f"  • Missing blocks: {len(missing_blocks)} ({len(missing_blocks)/len(expected_blocks)*100:.2f}%)")

if len(missing_blocks) > 0 and len(missing_blocks) <= 20:
    print(f"  • Missing block numbers: {sorted(list(missing_blocks))}")
elif len(missing_blocks) > 20:
    print(f"  • Missing block numbers (first 20): {sorted(list(missing_blocks))[:20]}")

# 9. TIME-BASED BLOCK ANALYSIS
print("\n" + "=" * 100)
print("9. TIME-BASED BLOCK PATTERNS")
print("=" * 100)

# Group by minute
blocks_df['minute'] = blocks_df['datetime'].dt.floor('min')
blocks_per_minute = blocks_df.groupby('minute').agg({
    'number': 'count',
    'transaction_count': 'sum',
    'gas_used': 'sum',
    'timestamp': ['min', 'max']
}).reset_index()

blocks_per_minute.columns = ['minute', 'block_count', 'total_tx', 'total_gas', 'min_timestamp', 'max_timestamp']

print(f"\nBlocks per Minute:")
print(f"  • Average blocks per minute: {blocks_per_minute['block_count'].mean():.2f}")
print(f"  • Min blocks in a minute: {blocks_per_minute['block_count'].min()}")
print(f"  • Max blocks in a minute: {blocks_per_minute['block_count'].max()}")

print(f"\nTransactions per Minute:")
print(f"  • Average transactions per minute: {blocks_per_minute['total_tx'].mean():.0f}")
print(f"  • Min transactions in a minute: {blocks_per_minute['total_tx'].min()}")
print(f"  • Max transactions in a minute: {blocks_per_minute['total_tx'].max()}")

# 10. SUMMARY STATISTICS TABLE
print("\n" + "=" * 100)
print("10. SUMMARY STATISTICS TABLE")
print("=" * 100)

print(f"\n┌{'─'*98}┐")
print(f"│{'METRIC':<50}│{'VALUE':<47}│")
print(f"├{'─'*98}┤")
print(f"│{'Total Blocks Analyzed':<50}│{len(blocks_df):>46,}│")
print(f"│{'Block Range':<50}│{blocks_df['number'].min():>46,} - {blocks_df['number'].max():>0,}│")
print(f"│{'Average Block Time':<50}│{avg_block_time:>45.2f} sec│")
print(f"│{'Total Transactions':<50}│{len(transactions_df):>46,}│")
print(f"│{'Average Tx per Block':<50}│{tx_per_block.mean():>45.2f}│")
print(f"│{'Average Gas Used':<50}│{gas_used.mean():>44,.0f}│")
print(f"│{'Average Gas Utilization':<50}│{gas_utilization.mean():>44.2f}%│")
print(f"│{'Average Base Fee':<50}│{base_fees.mean() if len(base_fees) > 0 else 0:>45.2f} wei│")
print(f"│{'Empty Blocks':<50}│{empty_blocks:>46,}│")
print(f"│{'High Activity Blocks (>200 tx)':<50}│{(tx_per_block > 200).sum():>46,}│")
print(f"└{'─'*98}┘")

print("\n" + "=" * 100)
print("ANALYSIS COMPLETE")
print("=" * 100)


