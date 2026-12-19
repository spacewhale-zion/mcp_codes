from typing import TypeGuard, TypedDict, Literal
# ==========================================
# 1. Type Definitions
# ==========================================

RequestId= str | int

class Request(TypedDict):
    kind: Literal["request"]
    method: str
    id: RequestId
    
class Notification(TypedDict):
    kind: Literal["notification"]
    method: str


class Result(TypedDict):
    kind: Literal["result"]
    id: RequestId
    result: object


class ErrorDetails(TypedDict):
    code: int
    message: str


class ErrorResponse(TypedDict):
    kind: Literal["error"]
    id: RequestId | None
    error: ErrorDetails
    
JsonRpcMessage = Request | Notification | Result | ErrorResponse

# ==========================================
# 2. Helper Functions
# ==========================================

def is_object(value:object)->TypeGuard[dict[str,object]]:
    return isinstance(value, dict) and all(isinstance(key,str)for key in value)

def is_request(value:object)->TypeGuard[Request]:
    return isinstance(value,str) or type(value) is int

# ==========================================
# 3. Message Classification
# ==========================================

def classify_message(value:object)->JsonRpcMessage:
    
    if not is_object(value) or value.get("jsonrpc")!="2.0":
        raise ValueError("Invalid JSON-RPC message: missing or incorrect 'jsonrpc' field")
    
    has_id="id" in value
    has_method="method" in value
    has_result="result" in value
    has_error="error" in value
    
    if has_method:
        
        method=value["method"]
        if not isinstance(method, str) or has_result or has_error:
            raise ValueError("Invalid request or notification: 'method' must be a string and cannot have 'result' or 'error'")
        
        if not has_id:
            return {"kind":"notification","method":method}
        
        
        request_id=value["id"]
        
        if not is_request(request_id):
            raise ValueError("Invalid request: 'id' must be a string or integer")
        
        return {
                    "kind": "request",
                    "id": request_id,
                    "method": method
                }
        
    # Validate response structure
    if not has_id or has_result == has_error:
            raise ValueError(
                "A response must have an ID and exactly one "
                "of result or error."
            )
    
    request_id = value["id"]
    
    if has_result:
        
        if not is_request(request_id):
            raise ValueError(
                "Response ID must be a string or integer."
            )
        return {
            "kind": "result",
            "id": request_id,
            "result": value["result"]
        }
        
    error = value["error"]
    
    if not is_object(error):
            raise ValueError("Invalid JSON-RPC error object.")
        
    code=error.get("code")
    message=error.get("message")
    
    if type(code) is not int or not isinstance(message, str):
            raise ValueError("Invalid JSON-RPC error object.")
    
    if request_id is not None and not is_request(request_id):
            raise ValueError(
                "Error response ID must be a string, integer, or null."
            )
    
    return {
            "kind": "error",
            "id": request_id,
            "error": {
                "code": code,
                "message": message
            }
        }
    

# ==========================================
# 4. Pending Request Storage
# ==========================================

pending_requests: dict[RequestId,str]={}

# ==========================================
# 5. Track Outgoing Requests
# ==========================================

def track_request(raw:object,label:str)->None:
    message=classify_message(raw)
    
    if message["kind"] != "request":
        raise ValueError("Only request messages can be tracked.")
    
    request_id=message["id"]
    
    if request_id in pending_requests:
        raise ValueError(f"Request ID {request_id} is already being tracked.")
    
    pending_requests[request_id] = label
    

# ==========================================
# 6. Receive Incoming Messages
# ==========================================

def receive_message(raw:object)->None:
    message=classify_message(raw)
    # Handle notification
    if message["kind"] == "notification":
            print(f"Notification: {message['method']}")
            return
        
    if message["kind"] == "request":
            raise ValueError(
                "Expected a response or notification from the server."
            )
            
    request_id = message["id"]
    
    # Handle unmatched protocol errors
    if request_id is None:
            if message["kind"] == "error":
                print(
                    f"Unmatched protocol error: "
                    f"{message['error']['message']}"
                )
            return
        
    label=pending_requests.get(request_id)
    
    if label is None:
            print(f"No pending request for ID {request_id}.")
            return
        
    # Remove completed request
    del pending_requests[request_id]
    
    # Handle error response
    if message["kind"] == "error":
            print(
                f"Request {request_id} ({label}) failed: "
                f"{message['error']['message']}"
            )
            return
        
    print(
            f"Request {request_id} ({label}) completed:",
            message["result"]
        )
    


# ==========================================
# 7. Testing
# ==========================================


if __name__ == "__main__":
    
    
    # Register Redis request
    track_request(
            {
                "jsonrpc": "2.0",
                "id": 7,
                "method": "tools/call"
            },
            "Redis"
        )
    
    # Register Postgres request
    track_request(
            {
                "jsonrpc": "2.0",
                "id": 8,
                "method": "tools/call"
            },
            "Postgres"
        )
    
    # Receive notification
    receive_message({
            "jsonrpc": "2.0",
            "method": "notifications/tools/list_changed"
        })
    
    # Request 8 completes before request 7
    receive_message({
            "jsonrpc": "2.0",
            "id": 8,
            "result": {
                "resultType": "complete",
                "content": [],
                "isError": False
            }
        })
   
    print("Still pending:", list(pending_requests.keys()))
    
    # Request 7 fails
    receive_message({
            "jsonrpc": "2.0",
            "id": 7,
            "error": {
                "code": -32602,
                "message": "Invalid params"
            }
        })  
    
    print("Still pending:", list(pending_requests.keys()))
    
    # Test invalid message
    try:
            classify_message({
                "jsonrpc": "2.0",
                "id": 9,
                "result": {},
                "error": {
                    "code": -32603,
                    "message": "Internal error"
                }
            })
    
    except ValueError as error:
            print(f"Rejected: {error}")
    

