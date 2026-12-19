from sampler.combined_profiler import CombinedSampleProfiler


class FakeUnwinder:
    def __init__(self):
        self.calls = []

    def pause_threads(self):
        self.calls.append("pause")

    def get_stack_trace(self):
        self.calls.append("threads")
        return ["thread_stacks"]

    def get_async_stack_trace(self):
        self.calls.append("running")
        return ["running_tasks"]

    def get_all_awaited_by(self):
        self.calls.append("all")
        return ["all_tasks"]

    def resume_threads(self):
        self.calls.append("resume")


def make_profiler(async_mode):
    profiler = object.__new__(CombinedSampleProfiler)
    profiler.unwinder = FakeUnwinder()
    profiler.async_mode = async_mode
    return profiler


def test_combined_profiler_running_mode():
    profiler = make_profiler("running")

    result = profiler._get_stack_trace()

    assert result == (["thread_stacks"], ["running_tasks"])
    assert profiler.unwinder.calls == [
        "pause", "threads", "running", "resume"
    ]


def test_combined_profiler_all_mode():
    profiler = make_profiler("all")

    result = profiler._get_stack_trace()

    assert result == (["thread_stacks"], ["all_tasks"])
    assert profiler.unwinder.calls == [
        "pause", "threads", "all", "resume"
    ]
