from locust import HttpUser, task, between


class ChaosUser(HttpUser):
    wait_time = between(0.5, 1.5)  # constant traffic

    @task(1)
    def memory_leak(self):
        self.client.get("/leak?mb=1")

    @task(2)
    def cpu_spike(self):
        self.client.get("/cpu?seconds=1")

    @task(2)
    def threaded_work(self):
        self.client.get("/threads?n=4&seconds=1")
        
    @task(5)
    def checkout(self):
        self.client.get("/checkout")
