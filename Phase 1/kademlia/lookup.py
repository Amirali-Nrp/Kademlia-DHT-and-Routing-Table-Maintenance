
from config import K, ALPHA


class Lookup:

    def __init__(self, network, initiator, target_id, rpc_manager):

        self.network = network
        self.initiator = initiator
        self.target_id = target_id
        self.rpc = rpc_manager
        self.max_in_flight = 0
        self.completion_time = None

        self.candidates = {}

        self.queried = set()
        self.in_flight = set()
        self.responded = set()
        self.failed = set()

        self.done = False
        self.result = []

        # Initialize candidates from routing table
        for node in initiator.routing_table.get_all_contacts():
            if node.node_id != initiator.node_id:
                self.candidates[node.node_id] = node

    def distance(self, node):
        return node.node_id ^ self.target_id

    def get_closest_candidates(self):

        available = [
            node
            for node_id, node in self.candidates.items()
            if node_id not in self.failed
        ]

        available.sort(key=self.distance)

        return available[:K]

    def start(self):

        if self.done:
            return

        self._pump()

    def _pump(self):

        if self.done:
            return

        # Calculate available request slots
        available_slots = ALPHA - len(self.in_flight)

        if available_slots > 0:

            closest = self.get_closest_candidates()

            to_query = [
                node for node in closest
                if node.node_id not in self.queried
            ][:available_slots]

            for node in to_query:

                node_id = node.node_id

                self.queried.add(node_id)
                self.in_flight.add(node_id)

                self.rpc.send_find_node(
                    sender_id=self.initiator.node_id,
                    recipient_id=node_id,
                    target_id=self.target_id,
                    callback=lambda response, error, nid=node_id:
                        self._handle_response(nid, response, error)
                )
                self.max_in_flight = max(
                    self.max_in_flight,
                    len(self.in_flight)
                )

        # Finish only when no request is pending
        # and no eligible unqueried candidate remains
        closest = self.get_closest_candidates()

        has_unqueried = any(
            node.node_id not in self.queried
            for node in closest
        )

        if not self.in_flight and not has_unqueried:
            self._finish()

    def _handle_response(self, node_id, response, error):

        if self.done:
            return

        self.in_flight.discard(node_id)

        if error is not None:

            self.failed.add(node_id)

        else:

            self.responded.add(node_id)

            # Add newly discovered contacts
            for discovered_node in response:

                if discovered_node.node_id == self.initiator.node_id:
                    continue

                self.candidates[discovered_node.node_id] = discovered_node

        # Fill newly available request slots
        self._pump()

    def _finish(self):

        if self.done:
            return

        self.done = True

        self.completion_time = self.rpc.simulator.current_time

        self.result = self.get_closest_candidates()