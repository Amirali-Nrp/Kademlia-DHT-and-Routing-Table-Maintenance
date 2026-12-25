
from experiment_common import create_experiment_setup

from stable_experiment import run_stable
from churn_experiment import run_churn


def main():

    print("=" * 55)
    print("KADEMLIA BASELINE EXPERIMENT")
    print("=" * 55)

    # Create independent but identical initial networks
    stable_setup = create_experiment_setup()
    churn_setup = create_experiment_setup()

    # Run stable scenario
    stable_results = run_stable(
        network=stable_setup[0],
        nodes=stable_setup[1],
        lookup_pairs=stable_setup[3]
    )

    # Run churn scenario
    churn_results = run_churn(
        network=churn_setup[0],
        nodes=churn_setup[1],
        leaving_nodes=churn_setup[2],
        lookup_pairs=churn_setup[3]
    )

    # Final comparison
    print("\n" + "=" * 55)
    print("FINAL COMPARISON")
    print("=" * 55)

    print(
        f"{'Metric':<25}"
        f"{'Stable':<15}"
        f"{'Churn':<15}"
    )

    print("-" * 55)

    def calculate_metrics(results):

        return {
            "Success Rate": (
                sum(r["success"] for r in results)
                / len(results) * 100
            ),

            "Average Latency": (
                sum(r["latency"] for r in results)
                / len(results)
            ),

            "Average RPC Count": (
                sum(r["rpc_count"] for r in results)
                / len(results)
            ),

            "Failed RPCs": sum(
                r["failed_rpc"] for r in results
            ),

            "Max Concurrent": max(
                r["max_concurrent"] for r in results
            )
        }

    stable_metrics = calculate_metrics(stable_results)
    churn_metrics = calculate_metrics(churn_results)

    for metric in stable_metrics:

        print(
            f"{metric:<25}"
            f"{stable_metrics[metric]:<15.2f}"
            f"{churn_metrics[metric]:<15.2f}"
        )

    print("\nExperiments Completed Successfully!")


if __name__ == "__main__":
    main()
