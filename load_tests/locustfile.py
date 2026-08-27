from locust import HttpUser,between,task
import uuid
class GatewayUser(HttpUser):
    
    
    
    wait_time=between(1,3)
    
    def on_start(self):
        self.api_key=f"load_test:{uuid.uuid4()}"
    @task
    def send_chat_request(self):
        self.client.post("api/v1/chat_route",json={ "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": "What is the capital of United States?"}]}, headers={"x-api-key": self.api_key})
    