from config import REQUEST_DELAY, RESPONSE_DELAY, RPC_TIMEOUT

class RPCManager:

    def __init__(self, network, simulator):
        self.network = network
        self.simulator = simulator

        self.pending_requests = {}
        self.next_request_id = 0

        self.simulator.register_handler(
            "FIND_NODE_REQUEST",
            self.handle_find_node_request
        )

        self.simulator.register_handler(
            "FIND_NODE_RESPONSE",
            self.handle_find_node_response
        )

        self.simulator.register_handler(
            "RPC_TIMEOUT",
            self.handle_timeout
        )

    def send_find_node(
        self,
        sender_id,
        recipient_id,
        target_id,
        callback
    ):
        request_id = self.next_request_id
        self.next_request_id += 1

        self.pending_requests[request_id] = {
            "sender_id": sender_id,
            "recipient_id": recipient_id,
            "target_id": target_id,
            "callback": callback,
            "active": True
        }

        self.simulator.schedule_event(
            REQUEST_DELAY,
            "FIND_NODE_REQUEST",
            {"request_id": request_id}
        )

        self.simulator.schedule_event(
            RPC_TIMEOUT,
            "RPC_TIMEOUT",
            {"request_id": request_id}
        )

        return request_id

    def handle_find_node_request(self, data):

        request_id = data["request_id"]
        request = self.pending_requests[request_id]

        if not request["active"]:
            return

        response = self.network.find_node(
            sender_id=request["sender_id"],
            recipient_id=request["recipient_id"],
            lookup_target_id=request["target_id"]
        )

        if response is None:
            return

        self.simulator.schedule_event(
            RESPONSE_DELAY,
            "FIND_NODE_RESPONSE",
            {
                "request_id": request_id,
                "response": response
            }
        )

    def handle_find_node_response(self, data):

        request_id = data["request_id"]
        request = self.pending_requests[request_id]

        if not request["active"]:
            return

        request["active"] = False

        # Get sender and recipient
        sender = self.network.get_node(
            request["sender_id"]
        )

        recipient = self.network.get_node(
            request["recipient_id"]
        )

        # Sender learns about the responding node
        if sender is not None and recipient is not None:
            self.network.add_contact_with_probe(
                sender,
                recipient
            )

        # Notify lookup about the response
        callback = request["callback"]
        callback(data["response"], None)

    def handle_timeout(self, data):

        request_id = data["request_id"]
        request = self.pending_requests[request_id]

        if not request["active"]:
            return

        request["active"] = False

        callback = request["callback"]
        callback(None, "timeout")
