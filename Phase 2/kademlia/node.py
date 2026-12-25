from config import ID_BITS
from kademlia.routing_table import RoutingTable
from config import K

class Node:

    def __init__(self, node_id):
        if not isinstance(node_id, int):
            raise TypeError("Node ID must be an integer")

        if not 0 <= node_id < 2 ** ID_BITS:
            raise ValueError("Node ID is out of range")

        self.node_id = node_id
        self.online = True
        self.routing_table = RoutingTable(node_id)
    def distance_to(self, target_id):
        if not isinstance(target_id, int):
            raise TypeError("Target ID must be an integer")

        if not 0 <= target_id < 2 ** ID_BITS:
            raise ValueError("Target ID is out of range")

        return self.node_id ^ target_id
    
    def receive_ping(self):
        return self.online
    
    def receive_find_node(self, sender, target_id):

        if not self.online:
            return None

        closest = self.routing_table.find_closest_contacts(
            target_id,
            count=K
        )

        return closest
