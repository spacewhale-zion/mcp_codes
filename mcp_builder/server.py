
import inspect
import json
import math
import sys
from enum import Enum,auto
from protocol import (MODERN, LEGACY, SERVER_INFO, RPCError, make_error,
                      valid_info, valid_capabilities, validate_metadata)

def add(a,b): return a+b
def subtract(a,b): return a-b
def multiply(a,b): return a*b
def divide(a,b): return a/b

METHODS = {"add": add, "subtract": subtract,
           "multiply": multiply, "divide": divide}

IDENTITY = {"name": "Calculator", "version": "1.0"}
CAPABILITIES = {"tools": {}}


class State(Enum):
    NEW = auto()
    WAITING_INITIALIZED = auto()
    READY = auto()
    
class Server:
    def __init__(self,era=None):
        if era not in (None,"legacy","modern"):
            raise ValueError("Invalid era")
        
        self.era=era
        self.state=State.NEW
        self.legacy_version=None
        
    def handle(self,request):
        if not isinstance(request,dict):
            return make_error(None,-32600,"Invalid Request")
        
        req_id=request.get("id")
        notification="id" not in request
        if (not notification and type(req_id) not in (str,int)):
            return make_error(None,-32600,"Invalid request ID")
        
        if request.get("jsonrpc")!="2.0" or not isinstance(request.get("method"),str):
            return make_error(req_id,-32600,"Invalid Request")
        
        try:
            params=request.get("params",{})
            if not isinstance(params,dict):
                raise RPCError(-32602,"Params must be an object")
            
            result=self.dispatch(request["method"],params,notification)
            
            if notification:
                return None
            
            if self.era=="modern":
                result={"resultType":"complete",**result,
                        "_meta":{SERVER_INFO:IDENTITY.copy()}
                        }
                
            return {"jsonrpc":"2.0","id":req_id,"result":result}
        except RPCError as e:
            return None if notification else make_error(req_id,e.code,str(e),e.data)
        except Exception:
            return None if notification else make_error(req_id,-32603,"Internal error")
        
    def dispatch(self,method,params,notification):
        # Auto-detect era per connection, not by changing it on each call.
        
        if self.era is None:
            if method =="initialize" and not notification:
                self.era="legacy"
                
            elif method=="server/discover" or "_meta" in params:
                self.era="modern"
            
            elif method=="ping" and not notification:
                return {}
            
            else:
                raise RPCError(-32602,"Initialize or supply modern metadata")
            
            
        if self.era=="legacy":
            if method=="initialize":
                if notification:
                    return {}
                
                if self.state is not State.NEW:
                    raise RPCError(-32602,"Already initialized")
                
                offered=params.get("protocolVersion")
                if (not isinstance(offered,str) or not valid_info(params.get("clientInfo"))) or not valid_capabilities(params.get("capabilities")):
                    raise RPCError(-32602,"Invalid initialization parameters")
                
                # Only one legacy version implemented;
                self.legacy_version=LEGACY
                self.state=State.WAITING_INITIALIZED
                return {"protocolVersion":self.legacy_version,"capabilities":CAPABILITIES.copy(),"serverInfo":IDENTITY.copy()}
            
            if method=="notifications/initialized":
                if not notification:
                    raise RPCError(-32600,"Expected notification")
                
                if self.state is State.WAITING_INITIALIZED:
                    self.state=State.READY
                    return {}
                
            if method!="ping" and self.state is not State.READY:
                    raise RPCError(-32000,"Server not initialized")
                
        else :
            if method=="initialize":
                raise RPCError(-32601,"Use modern version "+MODERN)
            
            if notification:
                return {}
            
            validate_metadata(params,[MODERN],[MODERN,LEGACY])
            
            if method=="server/discover":
                return {"supportedVersions":[MODERN,LEGACY],
                        "capabilities":CAPABILITIES.copy(),
                        "ttlMs":5000,"cacheScope":"public"}
                
                
        if notification:
            return {}
        
        if method=="ping":
            return {}
        
        if method=="tools/list":
            tools=[{"name":name,"description":f"{name.capitalize()} two numbers",
                    "inputSchema":{"type":"object",
                                   "properties":{"a":{"type":"number"},
                                                 "b":{"type":"number"}},
                                   "required":["a","b"],
                                   "additionalProperties":False}
                    } for name in METHODS]
            
            result={"tools":tools}
            
            if self.era=="modern":
                result.update(ttlMs=5000,cacheScope="public")
                
            return result
        
        if method == "tools/call":
                    name = params.get("name")
                    args = params.get("arguments", {})
                    if not isinstance(name, str) or not isinstance(args, dict):
                        raise RPCError(-32602, "Malformed tool call")
                    if name not in METHODS:
                        raise RPCError(-32602, "Unknown tool: " + name)
                    func = METHODS[name]
                    try:
                        bound = inspect.signature(func).bind(**args)
                        if not all(type(v) in (int, float) and math.isfinite(v)
                                   for v in bound.arguments.values()):
                            raise ValueError("Expected finite numeric arguments")
                        result = func(*bound.args, **bound.kwargs)
                        if not math.isfinite(result):
                            raise ValueError("Result not finite")
                        return {"content": [{"type": "text", "text": str(result)}],
                                "isError": False}
                    except (TypeError, ValueError, ArithmeticError) as e:
                        return {"content": [{"type": "text", "text": str(e)}], "isError": True}
        raise RPCError(-32601, "Method not found")
            
def main():
    server = Server()
    for line in sys.stdin:
        try:
            request = json.loads(line)
        except (ValueError, TypeError):
            response = make_error(None, -32700, "Parse error")
        else:
            response = server.handle(request)
        if response is not None:
            print(json.dumps(response, allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
