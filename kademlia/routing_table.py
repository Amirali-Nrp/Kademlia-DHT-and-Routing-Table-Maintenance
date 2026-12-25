
from config import ID_BITS, K
from kademlia.k_bucket import KBucket
import random


class RoutingTable:

    def __init__(self, owner_id):
        self.owner_id = owner_id

        self.buckets = [
            KBucket(K) for _ in range(ID_BITS)
        ]

    def get_bucket_index(self, node_id):
        distance = self.owner_id ^ node_id

        if distance == 0:
            return None

        return distance.bit_length() - 1

    def add_contact(self, node):
        if node.node_id == self.owner_id:
            return "self_contact", None

        index = self.get_bucket_index(node.node_id)

        return self.buckets[index].add_contact(node)

    def get_all_contacts(self):
        contacts = []

        for bucket in self.buckets:
            contacts.extend(bucket.get_contacts())

        return contacts

    def find_closest_contacts(self, target_id, count=K):
        contacts = self.get_all_contacts()

        contacts.sort(
            key=lambda node: node.node_id ^ target_id
        )

        return contacts[:count]

    def get_random_id_in_bucket(self, bucket_index):

        if not 0 <= bucket_index < ID_BITS:
            raise ValueError("Invalid bucket index")

        min_distance = 1 << bucket_index
        max_distance = 1 << (bucket_index + 1)

        distance = random.randrange(
            min_distance,
            max_distance
        )

        return self.owner_id ^ distance

    def get_buckets_to_refresh(self):

        contacts = self.get_all_contacts()

        if not contacts:
            return []

        closest = min(
            contacts,
            key=lambda node: node.node_id ^ self.owner_id
        )

        closest_bucket = self.get_bucket_index(
            closest.node_id
        )

        return list(
            range(closest_bucket + 1, ID_BITS)
        )
