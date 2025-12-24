import json
import pandas as pd

# Load data
with open("transactions_data.json", "r") as f:
    transactions_data = json.load(f)

transactions_df = pd.DataFrame(transactions_data)

# Calculate statistics
total_transactions = len(transactions_df)
top_spammer = "0x7fd23f7e57928b2fca8f0eb2d9287073d5db48d9"
top_spammer_count = len(transactions_df[transactions_df['from'] == top_spammer])
top_spammer_pct = (top_spammer_count / total_transactions) * 100

zero_value = (transactions_df['value'] == 0).sum()
zero_value_pct = (zero_value / total_transactions) * 100

avg_gas_price = transactions_df['gas_price'].mean()
zero_gas_price = (transactions_df['gas_price'] == 0).sum()
zero_gas_price_pct = (zero_gas_price / total_transactions) * 100

non_zero_value = total_transactions - zero_value
non_zero_value_pct = (non_zero_value / total_transactions) * 100

# Create table
print("=" * 100)
print("TRANSACTION SOURCE ANALYSIS - RISE TESTNET (10-Minute Timeframe)")
print("=" * 100)
print()

# Main statistics table
print("┌" + "─" * 98 + "┐")
print("│" + " " * 98 + "│")
print("│  OVERVIEW".ljust(99) + "│")
print("│" + "─" * 98 + "│")
print(f"│  Total Transactions Analyzed: {total_transactions:,}".ljust(99) + "│")
print(f"│  Timeframe: 10 minutes".ljust(99) + "│")
print("│" + " " * 98 + "│")
print("└" + "─" * 98 + "┘")
print()

# Transaction sources table
print("┌" + "─" * 98 + "┐")
print("│" + " " * 98 + "│")
print("│  TRANSACTION SOURCES".ljust(99) + "│")
print("│" + "─" * 98 + "│")
print(f"│  Top Spammer Address: {top_spammer}".ljust(99) + "│")
print(f"│  └─ Transactions: {top_spammer_count:,} ({top_spammer_pct:.1f}% of all transactions)".ljust(99) + "│")
print(f"│".ljust(99) + "│")
print(f"│  Other Addresses: {total_transactions - top_spammer_count:,} ({100 - top_spammer_pct:.1f}% of all transactions)".ljust(99) + "│")
print("│" + " " * 98 + "│")
print("└" + "─" * 98 + "┘")
print()

# Transaction value analysis table
print("┌" + "─" * 98 + "┐")
print("│" + " " * 98 + "│")
print("│  TRANSACTION VALUE ANALYSIS".ljust(99) + "│")
print("│" + "─" * 98 + "│")
print(f"│  Zero-Value Transactions: {zero_value:,} ({zero_value_pct:.1f}%)".ljust(99) + "│")
print(f"│  Non-Zero Value Transactions: {non_zero_value:,} ({non_zero_value_pct:.1f}%)".ljust(99) + "│")
print("│" + " " * 98 + "│")
print("└" + "─" * 98 + "┘")
print()

# Gas price analysis table
print("┌" + "─" * 98 + "┐")
print("│" + " " * 98 + "│")
print("│  GAS PRICE ANALYSIS".ljust(99) + "│")
print("│" + "─" * 98 + "│")
print(f"│  Average Gas Price: {avg_gas_price:.2f} wei".ljust(99) + "│")
print(f"│  Zero Gas Price Transactions: {zero_gas_price:,} ({zero_gas_price_pct:.1f}%)".ljust(99) + "│")
print("│" + " " * 98 + "│")
print("└" + "─" * 98 + "┘")
print()

# Summary table
print("┌" + "─" * 98 + "┐")
print("│" + " " * 98 + "│")
print("│  KEY FINDINGS SUMMARY".ljust(99) + "│")
print("│" + "─" * 98 + "│")
print("│".ljust(99) + "│")
print("│  • One address accounts for 77.3% of all transactions (spam activity)".ljust(99) + "│")
print("│  • 97.6% of transactions have zero value (spam indicator)".ljust(99) + "│")
print("│  • Average gas price: 16,851.18 wei".ljust(99) + "│")
print("│  • 1.0% of transactions have zero gas price".ljust(99) + "│")
print("│  • Remaining 22.7% of transactions come from various other addresses".ljust(99) + "│")
print("│".ljust(99) + "│")
print("└" + "─" * 98 + "┘")
print()

# Detailed breakdown table
print("┌" + "─" * 98 + "┐")
print("│" + " " * 98 + "│")
print("│  DETAILED BREAKDOWN".ljust(99) + "│")
print("│" + "─" * 98 + "│")
print("│".ljust(99) + "│")
print(f"│  Metric                              │  Count          │  Percentage    │".ljust(99) + "│")
print("│" + "─" * 98 + "│")
print(f"│  Total Transactions                  │  {total_transactions:>12,}  │  {'100.0%':>13}  │".ljust(99) + "│")
print(f"│  Top Spammer Address                 │  {top_spammer_count:>12,}  │  {top_spammer_pct:>12.1f}%  │".ljust(99) + "│")
print(f"│  Other Addresses                     │  {total_transactions - top_spammer_count:>12,}  │  {100 - top_spammer_pct:>12.1f}%  │".ljust(99) + "│")
print(f"│  Zero-Value Transactions             │  {zero_value:>12,}  │  {zero_value_pct:>12.1f}%  │".ljust(99) + "│")
print(f"│  Non-Zero Value Transactions         │  {non_zero_value:>12,}  │  {non_zero_value_pct:>12.1f}%  │".ljust(99) + "│")
print(f"│  Zero Gas Price Transactions         │  {zero_gas_price:>12,}  │  {zero_gas_price_pct:>12.1f}%  │".ljust(99) + "│")
print("│".ljust(99) + "│")
print("└" + "─" * 98 + "┘")
print()

print("=" * 100)



