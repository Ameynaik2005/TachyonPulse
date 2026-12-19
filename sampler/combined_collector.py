
"""Collector that combines normal thread and async task stacks."""

from profiling.sampling.collector import iter_async_frames
from profiling.sampling.stack_collector import CollapsedStackCollector


class CombinedCollapsedStackCollector(CollapsedStackCollector):
    """Collect normal thread stacks and reconstructed async task stacks."""

    def collect(self, stack_frames, timestamps_us=None):
        normal_stacks, async_stacks = stack_frames

        weight = len(timestamps_us) if timestamps_us else 1

        # Collect normal OS thread stacks.
        for frames, thread_id in self._iter_all_frames(normal_stacks):
            if frames:
                self.process_frames(frames, thread_id, weight=weight)

        # Collect reconstructed async task stacks.
        for frames, thread_id, _ in iter_async_frames(async_stacks):
            if frames:
                self.process_frames(frames, thread_id, weight=weight)
