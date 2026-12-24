import json
import subprocess
import sys
from pathlib import Path
from protocol import RequestBuilder, MODERN, LEGACY
from cache import DiscoveryCache

class Client:
    def __init__(self, transport, builder=None, modern_versions=(MODERN,),legacy_version={LEGACY,}):
        self.send = transport
        self.builder = builder if builder is not None else RequestBuilder()
        self.modern_versions = tuple(modern_versions)
        self.legacy_versions = tuple(legacy_version)
        self.cache=DiscoveryCache()
        
    def modern_request(self, method, params=None):
        request=self.builder.modern(method, params)
        response=self.send(request)
        error=response.get("error", {})
        if error.get("code") != -32022:
            return response
        supported = error.get("data", {}).get("supported", [])
        if not isinstance(supported, list):
            raise RuntimeError("Server returned an invalid supported-version list")
        common = set(self.modern_versions) & set(supported)
        if not common:
            raise RuntimeError("No mutually supported modern version")
        
        version=max(common)
        response = self.send(self.builder.modern(method, params, version=version))
        
        if "result" in response:
            self.builder.version=version
        return response
    
    def initialize_legacy(self):
        response=self.send(self.builder.initialize(max(self.legacy_versions)))
        if "error" in response:
            raise RuntimeError(response["error"])
        
        version=response["result"]["protocolVersion"]
        if version not in self.legacy_versions:
            raise RuntimeError("Incompatible legacy protocol version")
        self.send(self.builder.initialized())
        return version
    
    
    def discover(self,server_key,auth_context):
        def variant():
            return json.dumps([self.builder.version,self.builder.client_info,self.builder.capabilities],sort_keys=True)
        
        result =self.cache.get(server_key,variant(),auth_context)
        if result is not None:
            return result
        
        response=self.modern_request("server/discover")
        if "error" in response:
            raise RuntimeError(response["error"])
        
        result=response["result"]
        self.cache.put(server_key,variant(),auth_context,result)
        return result
    
    
class Stdio:
    def __enter__(self):
        self.process = subprocess.Popen(
            [sys.executable, str(Path(__file__).parent / "server.py")],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        return self

    def send(self, request):
        if self.process.poll() is not None:
            raise RuntimeError("Server process has exited")
        self.process.stdin.write(json.dumps(request) + "\n")
        self.process.stdin.flush()
        if "id" not in request:
            return None
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError("Server closed the output stream")
        response = json.loads(line)
        if response.get("id") != request["id"]:
            raise RuntimeError("Mismatched response ID")
        return response

    def __exit__(self, *exc):
        self.process.stdin.close()
        self.process.stdout.close()
        try:
            self.process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()
     
if __name__ == "__main__":
    args = {"name": "add", "arguments": {"a": 10, "b": 20}}
    with Stdio() as transport:
        # Deliberately unsupported version to demonstrate the retry.
        client = Client(transport.send, RequestBuilder(version="2099-01-01"))
        print("Modern:", client.modern_request("tools/call", args))
        print("Discovery:", client.discover("local-calculator", "demo-user"))
    with Stdio() as transport:
        client = Client(transport.send)
        print("Legacy negotiated:", client.initialize_legacy())
        print("Legacy:", transport.send(client.builder.legacy("tools/call", args)))    
