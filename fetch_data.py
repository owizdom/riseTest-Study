import requests
import json
from datetime import datetime
import time

# Alchemy API endpoint
API_URL = "https://rise-testnet.g.alchemy.com/v2/AFjoSzKjqv6Eq53OsF2xe"

def make_rpc_request(method, params=None, max_retries=3):
    """Make a JSON-RPC request to the Alchemy API with retry logic"""
    payload = {
        "jsonrpc": "2.0",
        "method": method,
        "params": params or [],
        "id": 1
    }
    
    for attempt in range(max_retries):
        try:
            response = requests.post(API_URL, json=payload, headers={"Content-Type": "application/json"}, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 503 and attempt < max_retries - 1:
                wait_time = (attempt + 1) * 2  # Exponential backoff: 2s, 4s, 6s
                print(f"   Service unavailable (503), retrying in {wait_time} seconds... (attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
                continue
            print(f"Error making request: {e}")
            return None
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 2
                print(f"   Error occurred, retrying in {wait_time} seconds... (attempt {attempt + 1}/{max_retries})")
                time.sleep(wait_time)
                continue
            print(f"Error making request: {e}")
            return None
    
    return None

def hex_to_int(hex_string):
    """Convert hex string to integer"""
    if hex_string is None:
        return 0
    if isinstance(hex_string, str):
        return int(hex_string, 16)
    return hex_string

def fetch_latest_block_number():
    """Get the latest block number"""
    result = make_rpc_request("eth_blockNumber")
    if result and "result" in result:
        return hex_to_int(result["result"])
    return None

def fetch_block(block_number, full_transactions=True):
    """Fetch a specific block"""
    block_hex = hex(block_number) if isinstance(block_number, int) else block_number
    result = make_rpc_request("eth_getBlockByNumber", [block_hex, full_transactions])
    if result and "result" in result:
        return result["result"]
    return None

def fetch_transaction(tx_hash):
    """Fetch a specific transaction"""
    result = make_rpc_request("eth_getTransactionByHash", [tx_hash])
    if result and "result" in result:
        return result["result"]
    return None

def fetch_transaction_receipt(tx_hash):
    """Fetch transaction receipt"""
    result = make_rpc_request("eth_getTransactionReceipt", [tx_hash])
    if result and "result" in result:
        return result["result"]
    return None

def find_block_by_timestamp(target_timestamp, latest_block_num, tolerance=60):
    """Binary search to find block number closest to target timestamp"""
    print(f"   Finding block from target timestamp: {target_timestamp}...")
    
    low = 0
    high = latest_block_num
    best_block = None
    best_diff = float('inf')
    
    # Binary search
    while low <= high:
        mid = (low + high) // 2
        block = fetch_block(mid, full_transactions=False)
        
        if not block:
            # If block doesn't exist, try lower
            high = mid - 1
            continue
        
        block_timestamp = hex_to_int(block.get("timestamp"))
        diff = abs(block_timestamp - target_timestamp)
        
        if diff < best_diff:
            best_diff = diff
            best_block = mid
        
        if block_timestamp < target_timestamp:
            low = mid + 1
        else:
            high = mid - 1
        
        # If we're close enough, stop
        if diff <= tolerance:
            break
        
        time.sleep(0.01)  # Small delay
    
    return best_block

def main():
    print("Monitoring Rise Testnet for 10 minutes...")
    print("=" * 50)
    
    # Small delay before starting
    time.sleep(1)
    
    # Get starting block
    print("1. Getting starting block...")
    start_block = fetch_latest_block_number()
    if not start_block:
        print("   Failed to get starting block")
        return
    
    start_block_data = fetch_block(start_block, full_transactions=False)
    if not start_block_data:
        print("   Failed to get starting block data")
        return
    
    start_timestamp = hex_to_int(start_block_data.get("timestamp"))
    start_datetime = datetime.fromtimestamp(start_timestamp)
    print(f"   Starting block: {start_block}")
    print(f"   Start time: {start_datetime}")
    
    # Monitoring duration: 10 minutes = 600 seconds
    monitoring_duration = 10 * 60  # 10 minutes in seconds
    end_time = time.time() + monitoring_duration
    
    print(f"\n2. Monitoring blockchain for {monitoring_duration // 60} minutes...")
    print(f"   Will collect all blocks and transactions until {datetime.fromtimestamp(end_time)}")
    print(f"   Progress updates will be shown every minute in the terminal")
    print(f"   Press Ctrl+C to stop early\n")
    print("Starting monitoring...\n", flush=True)
    
    blocks_data = []
    transactions_data = []
    addresses_set = set()
    total_value = 0
    processed_blocks = set()  # Track which blocks we've already processed
    last_known_block = start_block
    
    start_time = time.time()
    last_progress_time = start_time
    
    try:
        while time.time() < end_time:
            # Check for new blocks
            current_latest = fetch_latest_block_number()
            if not current_latest:
                time.sleep(2)
                continue
            
            # Process any new blocks we haven't seen
            for block_num in range(last_known_block + 1, current_latest + 1):
                if block_num in processed_blocks:
                    continue
                
                block = fetch_block(block_num, full_transactions=True)
                if block:
                    block_info = {
                        "number": hex_to_int(block.get("number")),
                        "timestamp": hex_to_int(block.get("timestamp")),
                        "transaction_count": len(block.get("transactions", [])),
                        "gas_used": hex_to_int(block.get("gasUsed")),
                        "gas_limit": hex_to_int(block.get("gasLimit")),
                        "base_fee": hex_to_int(block.get("baseFeePerGas")) if block.get("baseFeePerGas") else None,
                    }
                    blocks_data.append(block_info)
                    processed_blocks.add(block_num)
                    
                    # Process transactions
                    for tx in block.get("transactions", []):
                        tx_value = hex_to_int(tx.get("value", "0x0"))
                        total_value += tx_value
                        
                        from_addr = (tx.get("from") or "").lower()
                        to_addr = (tx.get("to") or "").lower()
                        
                        if from_addr:
                            addresses_set.add(from_addr)
                        if to_addr:
                            addresses_set.add(to_addr)
                        
                        tx_info = {
                            "hash": tx.get("hash"),
                            "block_number": block_info["number"],
                            "timestamp": block_info["timestamp"],
                            "from": from_addr,
                            "to": to_addr,
                            "value": tx_value,
                            "gas": hex_to_int(tx.get("gas", "0x0")),
                            "gas_price": hex_to_int(tx.get("gasPrice", "0x0")),
                            "nonce": hex_to_int(tx.get("nonce", "0x0")),
                        }
                        transactions_data.append(tx_info)
            
            last_known_block = current_latest
            
            # Progress updates every minute (60 seconds) - displayed in terminal
            current_time = time.time()
            if current_time - last_progress_time >= 60:
                elapsed = current_time - start_time
                remaining = end_time - current_time
                progress_pct = (elapsed / monitoring_duration) * 100
                minutes_elapsed = int(elapsed // 60)
                minutes_remaining = int(remaining // 60)
                
                # Calculate rates
                blocks_per_min = len(blocks_data) / (elapsed / 60) if elapsed > 0 else 0
                tx_per_min = len(transactions_data) / (elapsed / 60) if elapsed > 0 else 0
                value_eth = total_value / 1e18
                
                # Print to terminal with flush to ensure immediate display
                print(f"\n{'='*70}", flush=True)
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Minute {minutes_elapsed} Update:", flush=True)
                print(f"  Progress: {progress_pct:.1f}% | Elapsed: {minutes_elapsed}m | Remaining: {minutes_remaining}m", flush=True)
                print(f"  📊 Data Collected:", flush=True)
                print(f"     • Blocks: {len(blocks_data):,} ({blocks_per_min:.1f} blocks/min)", flush=True)
                print(f"     • Transactions: {len(transactions_data):,} ({tx_per_min:.1f} tx/min)", flush=True)
                print(f"     • Unique Addresses: {len(addresses_set):,}", flush=True)
                print(f"     • Total Value: {value_eth:.6f} ETH", flush=True)
                print(f"  Latest Block: {last_known_block}", flush=True)
                print(f"{'='*70}\n", flush=True)
                last_progress_time = current_time
            
            # Small delay before checking again
            time.sleep(2)  # Check for new blocks every 2 seconds
            
    except KeyboardInterrupt:
        print("\n\n   Monitoring stopped by user")
    
    # Final update
    final_latest = fetch_latest_block_number()
    if final_latest:
        last_known_block = final_latest
    
    # Save data to files
    print("\n3. Saving collected data...")
    
    # Sort blocks by number
    blocks_data.sort(key=lambda x: x["number"])
    
    # Save blocks data
    with open("blocks_data.json", "w") as f:
        json.dump(blocks_data, f, indent=2)
    print(f"   Saved {len(blocks_data)} blocks to blocks_data.json")
    
    # Save transactions data
    with open("transactions_data.json", "w") as f:
        json.dump(transactions_data, f, indent=2)
    print(f"   Saved {len(transactions_data)} transactions to transactions_data.json")
    
    # Save summary
    # Get first and last block timestamps
    first_block_timestamp = blocks_data[0]["timestamp"] if blocks_data else start_timestamp
    last_block_timestamp = blocks_data[-1]["timestamp"] if blocks_data else start_timestamp
    actual_duration = time.time() - start_time
    
    summary = {
        "monitoring_duration_seconds": actual_duration,
        "monitoring_duration_minutes": actual_duration / 60,
        "start_block": start_block,
        "end_block": last_known_block,
        "first_block": blocks_data[0]["number"] if blocks_data else start_block,
        "last_block": blocks_data[-1]["number"] if blocks_data else start_block,
        "blocks_collected": len(blocks_data),
        "total_transactions": len(transactions_data),
        "unique_addresses": len(addresses_set),
        "total_value_transferred_wei": total_value,
        "total_value_transferred_eth": total_value / 1e18,
        "start_timestamp": start_timestamp,
        "first_block_timestamp": first_block_timestamp,
        "last_block_timestamp": last_block_timestamp,
        "time_span_seconds": (last_block_timestamp - first_block_timestamp) if (first_block_timestamp and last_block_timestamp) else None,
        "collection_timestamp": datetime.now().isoformat()
    }
    
    with open("summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(f"   Saved summary to summary.json")
    
    # Print summary
    print("\n" + "=" * 50)
    print("DATA SUMMARY")
    print("=" * 50)
    print(f"Monitoring Duration: {actual_duration/60:.2f} minutes ({actual_duration:.0f} seconds)")
    print(f"Start Block: {start_block}")
    print(f"End Block: {last_known_block}")
    print(f"Blocks Collected: {len(blocks_data)}")
    print(f"Total Transactions: {len(transactions_data)}")
    print(f"Unique Addresses: {len(addresses_set)}")
    print(f"Total Value Transferred: {total_value / 1e18:.6f} ETH")
    if first_block_timestamp and last_block_timestamp:
        time_span = last_block_timestamp - first_block_timestamp
        minutes = time_span / 60
        print(f"Blockchain Time Span: {minutes:.2f} minutes ({time_span:.0f} seconds)")
    print("=" * 50)
    
    # Save unique addresses
    with open("unique_addresses.json", "w") as f:
        json.dump(list(addresses_set), f, indent=2)
    print(f"\nSaved {len(addresses_set)} unique addresses to unique_addresses.json")

if __name__ == "__main__":
    main()

