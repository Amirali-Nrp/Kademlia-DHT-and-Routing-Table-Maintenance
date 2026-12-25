
import heapq

from simulation.event import Event


class Simulator:

    def __init__(self):
        self.current_time = 0
        self.event_queue = []
        self.sequence = 0
        self.handlers = {}

    def register_handler(self, event_type, handler):
        self.handlers[event_type] = handler

    def schedule_event(self, delay, event_type, data=None):

        if delay < 0:
            raise ValueError("Delay cannot be negative")

        event = Event(
            time=self.current_time + delay,
            sequence=self.sequence,
            event_type=event_type,
            data=data
        )

        self.sequence += 1
        heapq.heappush(self.event_queue, event)

    def run(self):

        while self.event_queue:

            event = heapq.heappop(self.event_queue)
            self.current_time = event.time

            print(
                f"Time: {self.current_time} | "
                f"Event: {event.event_type}"
            )

            handler = self.handlers.get(event.event_type)

            if handler is None:
                print("No handler registered!")
                continue

            handler(event.data)
