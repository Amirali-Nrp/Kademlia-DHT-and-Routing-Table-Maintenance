from config import K
from kademlia.lookup import Lookup

class Network:

    def __init__(self):
        self.nodes = {}

    def register_node(self, node):
        if node.node_id in self.nodes:
            raise ValueError("Node ID already exists")

        self.nodes[node.node_id] = node

    def get_node(self, node_id):
        return self.nodes.get(node_id)

    def ping(self, sender_id, target_id):

        sender = self.get_node(sender_id)
        target = self.get_node(target_id)

        if sender is None or target is None:
            return False

        if not sender.online or not target.online:
            return False

        response = target.receive_ping()

        if not response:
            return False

        self.add_contact_with_probe(target, sender)
        self.add_contact_with_probe(sender, target)

        return True

    def find_node(self, sender_id, recipient_id, lookup_target_id):

        sender = self.get_node(sender_id)
        recipient = self.get_node(recipient_id)

        if sender is None or recipient is None:
            return None

        if not sender.online or not recipient.online:
            return None

        # Recipient learns about sender
        self.add_contact_with_probe(
            recipient,
            sender
        )

        response = recipient.receive_find_node(
            sender,
            lookup_target_id
        )

        return response

    def take_node_offline(self, node_id):
        node = self.get_node(node_id)

        if node is None:
            return False

        node.online = False
        return True


    def bring_node_online(self, node_id):
        node = self.get_node(node_id)

        if node is None:
            return False

        node.online = True
        return True

    def join_node(self, node, bootstrap_id, rpc_manager):

        bootstrap = self.get_node(bootstrap_id)

        if bootstrap is None or not bootstrap.online:
            return None

        if node.node_id in self.nodes:
            raise ValueError("Node already exists in network")

        # Register new node
        self.register_node(node)

        # Add bootstrap to routing table
        node.routing_table.add_contact(bootstrap)

        simulator = rpc_manager.simulator

        # Initial lookup
        initial_lookup = Lookup(
            network=self,
            initiator=node,
            target_id=node.node_id,
            rpc_manager=rpc_manager
        )

        initial_lookup.start()
        simulator.run()

        # Refresh selected buckets
        refresh_results = []

        buckets = node.routing_table.get_buckets_to_refresh()

        for bucket_index in buckets:

            target_id = node.routing_table.get_random_id_in_bucket(
                bucket_index
            )

            lookup = Lookup(
                network=self,
                initiator=node,
                target_id=target_id,
                rpc_manager=rpc_manager
            )

            lookup.start()
            simulator.run()

            refresh_results.append({
                "bucket_index": bucket_index,
                "target_id": target_id,
                "result": lookup.result
            })

        return {
            "initial_lookup": initial_lookup,
            "refresh_results": refresh_results
        }

    def add_contact_with_probe(self, receiver, new_node):

        result, probe_target = receiver.routing_table.add_contact(new_node)

        if result != "probe_required":
            return result

        # Ping the oldest contact
        oldest_alive = probe_target.receive_ping()

        bucket_index = receiver.routing_table.get_bucket_index(
            new_node.node_id
        )

        bucket = receiver.routing_table.buckets[bucket_index]

        return bucket.handle_probe_result(
            new_node=new_node,
            oldest_node_id=probe_target.node_id,
            oldest_alive=oldest_alive
        )
