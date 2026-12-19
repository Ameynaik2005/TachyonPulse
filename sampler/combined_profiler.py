"""Sampling engine for combined thread and async task profiling."""

from profiling.sampling.sample import SampleProfiler


class CombinedSampleProfiler(SampleProfiler):
    """Capture normal and async stacks in the same sampling cycle."""

    def __init__(self, *args, async_mode="running", **kwargs):
        super().__init__(*args, **kwargs)

        if async_mode not in ("running", "all"):
            raise ValueError("Async mode must be 'running' or 'all'.")

        self.async_mode = async_mode

    def _get_stack_trace(self, async_aware=None):
        self.unwinder.pause_threads()

        try:
            normal_stacks = self.unwinder.get_stack_trace()

            if self.async_mode == "all":
                async_stacks = self.unwinder.get_all_awaited_by()
            else:
                async_stacks = self.unwinder.get_async_stack_trace()

            return normal_stacks, async_stacks

        finally:
            self.unwinder.resume_threads()