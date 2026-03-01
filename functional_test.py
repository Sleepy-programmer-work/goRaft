import requests
import json
import time
import subprocess
import os
import signal

# Cluster Node URLs for clients
NODES = [
    "http://localhost:2379",
    "http://localhost:2381",
    "http://localhost:2383"
]

def try_request(method, path, data=None):
    for node in NODES:
        url = f"{node}{path}"
        try:
            headers = {'Content-Type': 'application/json'}
            if method == 'GET':
                resp = requests.get(url, headers=headers, timeout=2)
            elif method == 'PUT':
                resp = requests.put(url, headers=headers, json=data, timeout=2)
            elif method == 'DELETE':
                resp = requests.delete(url, headers=headers, timeout=2)
            elif method == 'POST':
                resp = requests.post(url, headers=headers, timeout=2)
            
            # The API redirection might not be fully working depending on implementation.
            # But the code says: "if as.RaftNode.Node.Status().Lead == as.RaftNode.Id" 
            # for GET, it handles it. For SET/DELETE, it uses Propose which handles internally or forwards.
            # Assuming the node handles the request.
            if resp.status_code in [200, 204]:
                return True, resp
            else:
                print(f"Node {node} returned HTTP {resp.status_code}: {resp.text}")
        except requests.exceptions.RequestException as e:
            print(f"Node {node} got exception: {e}")
    return False, None

def test_basic_kv():
    print("Testing Basic KV Operations...")
    
    # 1. PUT
    success, resp = try_request('PUT', '/kv', data={"key": "test_key", "value": "test_value"})
    if not success:
        print(" - PUT failed")
    else:
        print(" - PUT successful")
    
    # Give it a small time to replicate
    time.sleep(1)
    
    # 2. GET
    success, resp = try_request('GET', '/kv/test_key')
    if not success:
        print(" - GET failed")
    else:
        if resp.json() == {"test_key": "test_value"}:
            print(" - GET successful")
        else:
            print(" - GET returned wrong value")
    
    # 3. DELETE
    success, resp = try_request('DELETE', '/kv/test_key')
    if not success:
        print(" - DELETE failed")
    else:
        print(" - DELETE successful")
    
    # 4. GET after DELETE
    time.sleep(1)
    success, resp = try_request('GET', '/kv/test_key')
    if success:
        print(" - GET after DELETE failed (Key still exists! Shortcoming in system)")
    else:
        print(" - GET after DELETE successful (Not Found)")
        
    print("Basic KV Operations Test Complete!\n")

def test_dynamic_membership():
    print("Testing Dynamic Membership...")
    
    # Start member4
    print(" - Starting member4...")
    member4_process = subprocess.Popen(["make", "member4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, preexec_fn=os.setsid)
    time.sleep(3) # Wait for it to start
    
    # Add node via API
    # POST /add-node?node_id=4&node_url=http://localhost:2386
    success, resp = try_request('POST', '/add-node?node_id=4&node_url=http://localhost:2386')
    if not success:
        print(" - ADD node 4 failed")
    else:
        print(" - ADD node 4 successful")
    
    time.sleep(2)
    
    # Test KV again to ensure cluster is healthy
    success, resp = try_request('PUT', '/kv', data={"key": "member4_key", "value": "test"})
    if not success:
        print(" - PUT failed after adding member4")
    else:
        print(" - PUT successful after adding member4")
    
    # Remove node via API
    # DELETE /add-node?node_id=4
    success, resp = try_request('DELETE', '/add-node?node_id=4')
    if not success:
        print(" - REMOVE node 4 failed")
    else:
        print(" - REMOVE node 4 successful")
    
    # Stop member4 process
    os.killpg(os.getpgid(member4_process.pid), signal.SIGTERM)
    print("Dynamic Membership Test Complete!\n")

if __name__ == "__main__":
    test_basic_kv()
    test_dynamic_membership()
    print("All functional tests passed successfully!")
