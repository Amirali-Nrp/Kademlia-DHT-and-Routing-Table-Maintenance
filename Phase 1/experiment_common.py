
import random
import io
import contextlib

from config import (
    ID_BITS,
    NUM_NODES,
    NUM_LOOKUPS,
    CHURN_RATIO,
    RANDOM_SEED
)

from kademlia.node import Node
from kademlia.lookup import Lookup

from simulation.network import Network
from simulation.simulator import Simulator
from simulation.rpc import RPCManager


def create_experiment_setup():

    rng = random.Random(RANDOM_SEED)
    network = Network()

    # Generate unique random node IDs
    node_ids = set()

    while len(node_ids) < NUM_NODES:
        node_ids.add(rng.getrandbits(ID_BITS))

    nodes = [
        Node(node_id)
        for node_id in sorted(node_ids)
    ]

    # Register all nodes
    for node in nodes:
        network.register_node(node)

    # Create a connected ring topology
    for i in range(len(nodes)):

        first = nodes[i]
        second = nodes[(i + 1) % len(nodes)]

        network.ping(first.node_id, second.node_id)

    # Add random connections
    extra_connections = 3

    for node in nodes:

        current_contacts = node.routing_table.get_all_contacts()

        possible_peers = [
            peer for peer in nodes
            if peer.node_id != node.node_id
            and peer not in current_contacts
        ]

        selected_peers = rng.sample(
            possible_peers,
            extra_connections
        )

        for peer in selected_peers:
            network.ping(node.node_id, peer.node_id)

    # Select nodes for churn
    churn_count = int(NUM_NODES * CHURN_RATIO)

    leaving_nodes = rng.sample(
        nodes,
        churn_count
    )

    # Select identical lookup pairs for both scenarios
    available_nodes = [
        node for node in nodes
        if node not in leaving_nodes
    ]

    lookup_pairs = [
        tuple(rng.sample(available_nodes, 2))
        for _ in range(NUM_LOOKUPS)
    ]

    return network, nodes, leaving_nodes, lookup_pairs


def run_lookup(network, initiator, target):

    simulator = Simulator()

    rpc_manager = RPCManager(
        network,
        simulator
    )

    lookup = Lookup(
        network=network,
        initiator=initiator,
        target_id=target.node_id,
        rpc_manager=rpc_manager
    )

    start_time = simulator.current_time

    with contextlib.redirect_stdout(io.StringIO()):
        lookup.start()
        simulator.run()

    latency = (
        lookup.completion_time - start_time
        if lookup.completion_time is not None
        else None
    )

    return {
        "success": any(
            node.node_id == target.node_id
            for node in lookup.result
        ),

        "latency": latency,

        "rpc_count": rpc_manager.next_request_id,

        "failed_rpc": len(lookup.failed),

        "max_concurrent": lookup.max_in_flight
    }