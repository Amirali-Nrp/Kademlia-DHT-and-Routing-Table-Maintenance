
import statistics

from experiment_common import run_lookup


def run_churn(network, nodes, leaving_nodes, lookup_pairs):

    # Unexpected node departures
    for node in leaving_nodes:
        network.take_node_offline(node.node_id)

    print("\n========== CHURN NETWORK ==========")

    print("Total Nodes:", len(nodes))
    print("Online Nodes:", sum(node.online for node in nodes))
    print("Offline Nodes:", len(leaving_nodes))
    print("Lookup Pairs:", len(lookup_pairs))

    results = []

    for initiator, target in lookup_pairs:

        result = run_lookup(
            network,
            initiator,
            target
        )

        results.append(result)

    success_rate = (
        sum(result["success"] for result in results)
        / len(results) * 100
    )

    average_latency = statistics.mean(
        result["latency"] for result in results
    )

    average_rpc = statistics.mean(
        result["rpc_count"] for result in results
    )

    total_failed_rpc = sum(
        result["failed_rpc"] for result in results
    )

    max_concurrent = max(
        result["max_concurrent"] for result in results
    )

    print("\n========== CHURN RESULTS ==========")

    print(f"Lookups: {len(results)}")
    print(f"Success Rate: {success_rate:.2f}%")
    print(f"Average Latency: {average_latency:.2f}")
    print(f"Average RPC Count: {average_rpc:.2f}")
    print(f"Total Failed RPCs: {total_failed_rpc}")
    print(f"Maximum Concurrent Requests: {max_concurrent}")

    return results
