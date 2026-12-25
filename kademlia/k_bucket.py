
class KBucket:

    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("Capacity must be positive")

        self.capacity = capacity
        self.contacts = []

    def touch_contact(self, node_id):
        for i, contact in enumerate(self.contacts):
            if contact.node_id == node_id:
                self.contacts.append(self.contacts.pop(i))
                return True

        return False

    def add_contact(self, node):
        # Check for duplicate contact
        if self.touch_contact(node.node_id):
            return "updated", None

        # Insert if bucket has available space
        if len(self.contacts) < self.capacity:
            self.contacts.append(node)
            return "inserted", None

        # Bucket is full: request a ping
        oldest = self.contacts[0]

        return "probe_required", oldest

    def handle_probe_result(self, new_node, oldest_node_id, oldest_alive):

        # Check if the new node already exists
        if self.touch_contact(new_node.node_id):
            return "updated"

        # Verify that the probe result is still relevant
        if not self.contacts or self.contacts[0].node_id != oldest_node_id:
            return "stale_probe"

        oldest = self.contacts[0]

        if oldest_alive:
            self.contacts.append(self.contacts.pop(0))
            return "kept_oldest"

        self.contacts.pop(0)
        self.contacts.append(new_node)

        return "replaced_oldest"

    def get_contacts(self):
        return list(self.contacts)
