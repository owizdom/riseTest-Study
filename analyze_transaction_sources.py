import json
import pandas as pd
from collections import Counter

# Load data
print("Loading transaction data...")
with open("transactions_data.json", "r") as f:
    transactions_data = json.load(f)

transactions_df = pd.DataFrame(transactions_data)

print(f"Loaded {len(transactions_df):,} transactions\n")
print("=" * 80)
print("TRANSACTION SOURCE ANALYSIS")
print("=" * 80)

# 1. Top Sending Addresses
print("\n1. TOP 20 ADDRESSES BY NUMBER OF TRANSACTIONS SENT:")
sender_counts = transactions_df['from'].value_counts()
print(f"   Total unique senders: {len(sender_counts):,}")
print("\n   Top 20 Senders:")
for i, (address, count) in enumerate(sender_counts.head(20).items(), 1):
    percentage = (count / len(transactions_df)) * 100
    print(f"   {i:2d}. {address}")
    print(f"       Transactions: {count:,} ({percentage:.2f}% of all transactions)")

# 2. Top Receiving Addresses
print("\n\n2. TOP 20 ADDRESSES BY NUMBER OF TRANSACTIONS RECEIVED:")
receiver_counts = transactions_df['to'].value_counts()
print(f"   Total unique receivers: {len(receiver_counts):,}")
print("\n   Top 20 Receivers:")
for i, (address, count) in enumerate(receiver_counts.head(20).items(), 1):
    percentage = (count / len(transactions_df)) * 100
    print(f"   {i:2d}. {address}")
    print(f"       Transactions: {count:,} ({percentage:.2f}% of all transactions)")

# 3. Most Active Addresses (both sending and receiving)
print("\n\n3. TOP 20 MOST ACTIVE ADDRESSES (Sending + Receiving):")
all_address_activity = pd.concat([
    transactions_df['from'].value_counts(),
    transactions_df['to'].value_counts()
]).groupby(level=0).sum().sort_values(ascending=False)

print("\n   Top 20 Most Active:")
for i, (address, count) in enumerate(all_address_activity.head(20).items(), 1):
    sent = sender_counts.get(address, 0)
    received = receiver_counts.get(address, 0)
    percentage = (count / len(transactions_df)) * 100
    print(f"   {i:2d}. {address}")
    print(f"       Total activity: {count:,} ({percentage:.2f}% of all transactions)")
    print(f"       Sent: {sent:,} | Received: {received:,}")

# 4. Transaction Patterns
print("\n\n4. TRANSACTION PATTERNS:")
print(f"   • Total transactions: {len(transactions_df):,}")

# Zero-value transactions
zero_value = (transactions_df['value'] == 0).sum()
print(f"   • Zero-value transactions: {zero_value:,} ({zero_value/len(transactions_df)*100:.2f}%)")

# Self-transactions (from == to)
self_txs = transactions_df[transactions_df['from'] == transactions_df['to']]
print(f"   • Self-transactions (from == to): {len(self_txs):,} ({len(self_txs)/len(transactions_df)*100:.2f}%)")

# Most common transaction pairs
print("\n\n5. TOP 20 MOST COMMON TRANSACTION PAIRS (From -> To):")
tx_pairs = transactions_df.groupby(['from', 'to']).size().sort_values(ascending=False)
print("\n   Top 20 Pairs:")
for i, ((from_addr, to_addr), count) in enumerate(tx_pairs.head(20).items(), 1):
    percentage = (count / len(transactions_df)) * 100
    print(f"   {i:2d}. {from_addr[:20]}... -> {to_addr[:20]}...")
    print(f"       Count: {count:,} ({percentage:.2f}%)")

# 6. Contract addresses (common patterns)
print("\n\n6. POTENTIAL CONTRACT/SPECIAL ADDRESSES:")
# Check for common contract patterns
common_contracts = {
    '0xdeaddeaddeaddeaddeaddeaddeaddeaddead0001': 'L1 System Address',
    '0x4200000000000000000000000000000000000015': 'L2 System Address',
    '0x0000000000000000000000000000000000000000': 'Zero Address',
}

print("\n   Known System Addresses:")
for addr, name in common_contracts.items():
    if addr.lower() in transactions_df['from'].str.lower().values or addr.lower() in transactions_df['to'].str.lower().values:
        from_count = len(transactions_df[transactions_df['from'].str.lower() == addr.lower()])
        to_count = len(transactions_df[transactions_df['to'].str.lower() == addr.lower()])
        print(f"   • {name} ({addr})")
        print(f"     Sent: {from_count:,} | Received: {to_count:,}")

# 7. Gas price analysis
print("\n\n7. GAS PRICE ANALYSIS:")
gas_prices = transactions_df['gas_price']
print(f"   • Average gas price: {gas_prices.mean():.2f} wei")
print(f"   • Median gas price: {gas_prices.median():.2f} wei")
print(f"   • Min gas price: {gas_prices.min():.2f} wei")
print(f"   • Max gas price: {gas_prices.max():.2f} wei")
zero_gas_price = (gas_prices == 0).sum()
print(f"   • Zero gas price transactions: {zero_gas_price:,} ({zero_gas_price/len(transactions_df)*100:.2f}%)")

# 8. Summary of spam indicators
print("\n\n" + "=" * 80)
print("SPAM INDICATORS SUMMARY")
print("=" * 80)

top_sender = sender_counts.index[0]
top_sender_count = sender_counts.iloc[0]
top_sender_pct = (top_sender_count / len(transactions_df)) * 100

print(f"\n• Single address ({top_sender}) accounts for {top_sender_pct:.1f}% of all transactions")
print(f"• {zero_value/len(transactions_df)*100:.1f}% of transactions have zero value")
print(f"• {zero_gas_price/len(transactions_df)*100:.1f}% of transactions have zero gas price")

# Check if top addresses are interacting with each other
print("\n• Top sender interactions:")
top_sender_txs = transactions_df[transactions_df['from'] == top_sender]
top_receivers = top_sender_txs['to'].value_counts().head(5)
print(f"  Top sender sends to {len(top_sender_txs['to'].unique())} unique addresses")
print(f"  Top 5 receivers from top sender:")
for addr, count in top_receivers.items():
    print(f"    - {addr}: {count:,} transactions")

print("\n" + "=" * 80)



