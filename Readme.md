# goRaft - Distributed Key-Value Store

goRaft is a practical implementation of the Raft consensus algorithm in Go, featuring a distributed Key-Value store over an HTTP API. At its core, it leverages the production-ready `go.etcd.io/raft/v3` library (the same consensus engine used by etcd) for reliable state replication. It supports clustering, dynamic membership, and leader election.

## Features Supported
- **Key-Value HTTP API**: `PUT`, `GET`, and `DELETE` operations on keys (`/kv` and `/kv/{key}`).
- **Cluster Deployment**: Support for deploying a 3-member minimum cluster.
- **Dynamic Membership**: Ability to dynamically `ADD` or `REMOVE` nodes from the running cluster seamlessly (via `/add-node`).
- **Leader Election & Failover**: Automatic Raft leader election built-in to continue operations smoothly.
- **Linearizable Reads**: Utilizes Raft's `ReadIndex` for strongly consistent `GET` requests from any node.
- **Strict Leader Enforcement**: All write requests (`PUT`, `DELETE`, `ADD/REMOVE` nodes) are strictly validated. If sent to a follower, a `503 Service Unavailable` status is correctly returned, allowing clients to retry via the correct leader endpoint and avoiding silent data loss.
- **Robust Key Deletion**: Fully functioning `DELETE` logic that cleanly purges keys from underlying persistence storage maintaining state consistency.

## Benchmarks
Performance was tested locally with 1000 consecutive requests at a concurrency level of 10. `PUT` operations were run directly against the Raft Leader, and `GET` operations utilized `ReadIndex`.

| Operation | Total Requests | Concurrency | Success Rate | Throughput | Avg Latency | Min Latency | Max Latency |
|-----------|----------------|-------------|--------------|------------|-------------|-------------|-------------|
| **PUT**   | 1000           | 10          | 100% (1000/1000) | ~546 req/s | 16.64 ms    | 4.31 ms     | 38.38 ms    |
| **GET**   | 1000           | 10          | 95.8% (958/1000) | ~644 req/s | 14.34 ms    | 5.88 ms     | 33.24 ms    |

*(Note: The GET operation had a slight failure rate (~4%) mostly due to `ReadIndex` timeouts under high load or brief leader re-elections).*

## Known Shortcomings and Limitations
- **Limited Error Feedback**: Some failures such as timeouts inside `Node.Propose(ctx)` generate generic status warnings to clients without enough detail to retry intuitively.

---

## How to run it locally

```shell
git clone https://github.com/Sleepy-programmer-work/goRaft.git
cd goRaft
```
### Install dependencies
```shell
make install
```
### Create necessary directories
```shell
make create-dirs
```

### Start a 3 member cluster
```shell
make run-cluster
```

### Stop a cluster 
```shell
make stop-cluster
```

### Cleanup 
```shell
make clean
```