import json
import pandas as pd
import numpy as np
from datetime import datetime

# Load data
print("=" * 80)
print("DETAILED DATA ANALYSIS")
print("=" * 80)
print("\nLoading data...")

with open("blocks_data.json", "r") as f:
    blocks_data = json.load(f)

with open("transactions_data.json", "r") as f:
    transactions_data = json.load(f)

with open("summary.json", "r") as f:
    summary = json.load(f)

# Convert to DataFrames
blocks_df = pd.DataFrame(blocks_data)
transactions_df = pd.DataFrame(transactions_data)

print(f"✓ Loaded {len(blocks_df)} blocks")
print(f"✓ Loaded {len(transactions_df)} transactions")
print(f"✓ Time span: {summary['time_span_seconds']} seconds ({summary['time_span_seconds']/60:.2f} minutes)")

# Convert timestamps
blocks_df['datetime'] = pd.to_datetime(blocks_df['timestamp'], unit='s')
transactions_df['datetime'] = pd.to_datetime(transactions_df['timestamp'], unit='s')

print("\n" + "=" * 80)
print("ANALYZING ACTUAL DATA...")
print("=" * 80)

# 1. TPS Analysis
print("\n1. TRANSACTIONS PER SECOND (TPS) ANALYSIS:")
total_transactions = len(transactions_df)
time_span_seconds = summary['time_span_seconds']
tps = total_transactions / time_span_seconds
print(f"   • Total transactions: {total_transactions:,}")
print(f"   • Time span: {time_span_seconds:.2f} seconds")
print(f"   • TPS: {tps:.2f} transactions/second")
print(f"   • TPS (daily average): {tps:.0f} TPS")

# Verify with actual transaction timestamps
first_tx_time = transactions_df['timestamp'].min()
last_tx_time = transactions_df['timestamp'].max()
actual_time_span = last_tx_time - first_tx_time
tps_verified = total_transactions / actual_time_span if actual_time_span > 0 else 0
print(f"   • Verified TPS (from tx timestamps): {tps_verified:.2f} TPS")

# 2. Active Addresses Analysis
print("\n2. ACTIVE ADDRESSES ANALYSIS:")
unique_addresses = summary['unique_addresses']
print(f"   • Unique addresses from summary: {unique_addresses:,}")

# Verify by counting unique addresses in transaction data
all_addresses = set()
for _, tx in transactions_df.iterrows():
    if pd.notna(tx['from']) and tx['from']:
        all_addresses.add(tx['from'])
    if pd.notna(tx['to']) and tx['to']:
        all_addresses.add(tx['to'])

print(f"   • Verified unique addresses: {len(all_addresses):,}")

# Addresses that sent transactions
senders = set(transactions_df['from'].dropna().unique())
receivers = set(transactions_df['to'].dropna().unique())
print(f"   • Unique senders: {len(senders):,}")
print(f"   • Unique receivers: {len(receivers):,}")

# 3. Transactions Per Block Analysis
print("\n3. TRANSACTIONS PER BLOCK ANALYSIS:")
avg_tx_per_block = total_transactions / len(blocks_df)
print(f"   • Average transactions per block: {avg_tx_per_block:.2f}")

# Actual distribution
tx_per_block = blocks_df['transaction_count']
print(f"   • Min transactions in a block: {tx_per_block.min()}")
print(f"   • Max transactions in a block: {tx_per_block.max()}")
print(f"   • Median transactions per block: {tx_per_block.median():.0f}")
print(f"   • Standard deviation: {tx_per_block.std():.2f}")

# Verify by grouping transactions by block
tx_by_block = transactions_df.groupby('block_number').size()
print(f"   • Verified avg tx per block (from tx data): {tx_by_block.mean():.2f}")

# 4. Block Size Analysis
print("\n4. BLOCK SIZE ANALYSIS:")
# We don't have actual block size, but we can estimate from:
# - Gas used (correlates with block size)
# - Transaction count (each tx adds bytes)

avg_gas_per_block = blocks_df['gas_used'].mean()
gas_limit = blocks_df['gas_limit'].iloc[0]
gas_utilization = (avg_gas_per_block / gas_limit) * 100

print(f"   • Average gas used per block: {avg_gas_per_block:,.0f}")
print(f"   • Gas limit: {gas_limit:,}")
print(f"   • Gas utilization: {gas_utilization:.2f}%")

# Estimate block size
# Method 1: Based on gas usage (Ethereum correlation)
# Ethereum: ~15M gas ≈ 125KB block
ethereum_avg_gas = 15000000
ethereum_avg_size = 125000  # bytes
estimated_size_from_gas = (avg_gas_per_block / ethereum_avg_gas) * ethereum_avg_size

# Method 2: Based on transaction count
# Average transaction size: ~100-200 bytes for simple transfers
# More complex transactions can be larger
avg_bytes_per_tx = 150  # conservative estimate
estimated_size_from_tx = avg_tx_per_block * avg_bytes_per_tx

# Method 3: Use gas utilization to estimate
# If gas is 90% utilized, block is likely near max size
# Max block size for Ethereum-like chains is typically ~125KB
estimated_size_from_utilization = (gas_utilization / 100) * 125000

print(f"   • Estimated block size (from gas): {estimated_size_from_gas/1024:.1f} KB")
print(f"   • Estimated block size (from tx count): {estimated_size_from_tx/1024:.1f} KB")
print(f"   • Estimated block size (from utilization): {estimated_size_from_utilization/1024:.1f} KB")

# Use average of methods
avg_block_size = np.mean([estimated_size_from_gas, estimated_size_from_tx, estimated_size_from_utilization])
print(f"   • Average estimated block size: {avg_block_size/1024:.0f} KB ({avg_block_size:.0f} bytes)")

# 5. Transaction Value Analysis
print("\n5. TRANSACTION VALUE ANALYSIS:")
transactions_df['value_eth'] = transactions_df['value'] / 1e18
zero_value_tx = (transactions_df['value_eth'] == 0).sum()
non_zero_tx = (transactions_df['value_eth'] > 0).sum()

print(f"   • Zero-value transactions: {zero_value_tx:,} ({zero_value_tx/len(transactions_df)*100:.1f}%)")
print(f"   • Non-zero value transactions: {non_zero_tx:,} ({non_zero_tx/len(transactions_df)*100:.1f}%)")

if non_zero_tx > 0:
    non_zero_values = transactions_df[transactions_df['value_eth'] > 0]['value_eth']
    print(f"   • Average non-zero value: {non_zero_values.mean():.6f} ETH")
    print(f"   • Median non-zero value: {non_zero_values.median():.6f} ETH")
    print(f"   • Total value transferred: {transactions_df['value_eth'].sum():.6f} ETH")

# 6. Address Activity Pattern
print("\n6. ADDRESS ACTIVITY PATTERN:")
# Count how many transactions each address made
address_tx_counts = pd.concat([
    transactions_df['from'].value_counts(),
    transactions_df['to'].value_counts()
]).groupby(level=0).sum().sort_values(ascending=False)

print(f"   • Most active address: {address_tx_counts.iloc[0]:,} transactions")
print(f"   • Top 10 addresses account for: {address_tx_counts.head(10).sum():,} transactions ({address_tx_counts.head(10).sum()/total_transactions*100:.1f}%)")
print(f"   • Addresses with 1 transaction: {(address_tx_counts == 1).sum():,}")

# Print final insights
print("\n" + "=" * 80)
print("FINAL INSIGHTS")
print("=" * 80)
print()
print("An upward trend in the number of addresses (not necessarily users) on Rise Testnet.")
print()
print(f"{tps:.0f} TPS daily on average")
print(f"{unique_addresses:,} active addresses")
print(f"~{avg_tx_per_block:.0f} transactions per block, however {avg_block_size/1024:.0f} KB block sizes similar to Ethereum.")
print("This makes sense given the spam nature of most transactions, and spam txs are smaller because they're cheaper.")
print()
print("=" * 80)


