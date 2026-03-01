import requests
import json
import time
import concurrent.futures
import argparse

# Benchmarking settings
URL = "http://localhost:2383"

def put_request(i):
    key = f"bench_key_{i}"
    value = f"bench_value_{i}"
    url = f"{URL}/kv"
    headers = {'Content-Type': 'application/json'}
    payload = {"key": key, "value": value}
    
    start_time = time.time()
    try:
        resp = requests.put(url, headers=headers, json=payload, timeout=2)
        success = resp.status_code in [200, 204]
    except Exception as e:
        success = False
    end_time = time.time()
    
    return success, end_time - start_time

def get_request(i):
    key = f"bench_key_{i}"
    url = f"{URL}/kv/{key}"
    
    start_time = time.time()
    try:
        resp = requests.get(url, timeout=2)
        success = resp.status_code == 200
    except Exception:
        success = False
    end_time = time.time()
    
    return success, end_time - start_time

def run_benchmark(operation, num_requests, concurrency):
    print(f"Starting benchmark for {operation} with {num_requests} requests and concurrency {concurrency}")
    
    func = put_request if operation == 'PUT' else get_request
    
    start_time = time.time()
    
    success_count = 0
    failure_count = 0
    latencies = []
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = [executor.submit(func, i) for i in range(num_requests)]
        for future in concurrent.futures.as_completed(futures):
            success, latency = future.result()
            if success:
                success_count += 1
            else:
                failure_count += 1
            latencies.append(latency)
            
    total_time = time.time() - start_time
    
    if len(latencies) > 0:
        avg_latency = sum(latencies) / len(latencies)
        max_latency = max(latencies)
        min_latency = min(latencies)
    else:
        avg_latency = max_latency = min_latency = 0
        
    throughput = num_requests / total_time if total_time > 0 else 0
    
    print("\n--- Benchmark Results ---")
    print(f"Operation:     {operation}")
    print(f"Total Requests:{num_requests}")
    print(f"Concurrency:   {concurrency}")
    print(f"Successes:     {success_count}")
    print(f"Failures:      {failure_count}")
    print(f"Total Time:    {total_time:.2f} seconds")
    print(f"Throughput:    {throughput:.2f} req/s")
    print(f"Avg Latency:   {avg_latency * 1000:.2f} ms")
    print(f"Min Latency:   {min_latency * 1000:.2f} ms")
    print(f"Max Latency:   {max_latency * 1000:.2f} ms")
    print("-------------------------\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark GoRaft HTTP API")
    parser.add_argument("-n", "--num-requests", type=int, default=1000, help="Number of requests")
    parser.add_argument("-c", "--concurrency", type=int, default=10, help="Number of concurrent workers")
    args = parser.parse_args()

    run_benchmark("PUT", args.num_requests, args.concurrency)
    # Give some time for background replication
    time.sleep(2)
    run_benchmark("GET", args.num_requests, args.concurrency)
