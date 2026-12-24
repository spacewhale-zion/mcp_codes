from itertools import count
from copy import deepcopy
MODERN = "2026-07-28"
LEGACY = "2025-11-25"
PREFIX = "io.modelcontextprotocol/"
VERSION = PREFIX + "protocolVersion"
CAPS = PREFIX + "clientCapabilities"
INFO = PREFIX + "clientInfo"
SERVER_INFO = PREFIX + "serverInfo"
SUPPORTED_VERSIONS = ["2026-07-28"]

class RequestBuilder:
    def __init__(self, version=MODERN, client_info=None, capabilities=None):
        self.version = version
        self.client_info = deepcopy(
            client_info if client_info is not None else {"name": "mcp_client", "version": "1.0"}
        )
        self.capabilities = deepcopy(capabilities if capabilities is not None else {})
        self.ids = count(1)
        
    def legacy(self,method,params=None,notification=False):
        message={"jsonrpc":"2.0","method":method}
        if params is not None:
            message["params"]=deepcopy(params)
            
        if not notification:
            message["id"]=next(self.ids)
            
        return message
        
    def modern(self, method, params=None, version=None):
        params = deepcopy(params if params is not None else {})
        if not isinstance(params, dict):
            raise TypeError("params must be a dictionary")
        
        params["_meta"]={
            VERSION: self.version if version is None else version,
            INFO:deepcopy(self.client_info),
            CAPS:deepcopy(self.capabilities)
        }
        return self.legacy(method,params)
        
    def initialize(self,version=LEGACY):
        return self.legacy("initialize",{
            "protocolVersion":version,
            "clientInfo":deepcopy(self.client_info),
            "capabilities":deepcopy(self.capabilities)
        })
        
    def initialized(self):
            return self.legacy("notifications/initialized", notification=True)

        
class RPCError(Exception):
    def __init__(self,code,message,data=None):
        super().__init__(message)
        self.code=code
        self.data=data
        
def make_error(req_id,code,message,data=None):
    error={"code":code,"message":message}
    
    if data is not None:
        error["data"]=data
        
    response={"jsonrpc":"2.0","error":error}
    
    if req_id is not None:
        response["id"]=req_id
        
    return response

def valid_info(info):
    return isinstance(info,dict) and all(isinstance(info.get(k),str) for k in ("name","version"))
            
def valid_capabilities(caps):
    if not isinstance(caps,dict):
        return False
    
    if not all(isinstance(value,dict) for value in caps.values()):
        return False
    
    for key, fields in {"sampling": ("context", "tools"),
                            "elicitation": ("form", "url")}.items():
            if any(field in caps.get(key, {}) and
                   not isinstance(caps[key][field], dict) for field in fields):
                return False
    return True
        
        
        
def validate_metadata(params,modern_versions,advertised_versions):
    if not isinstance(params, dict):
        raise RPCError(-32602, "Params must be an object")
    meta= params.get("_meta")
    
    if not isinstance(meta,dict):
        raise RPCError(-32602,"Missing or invalid _meta")
    
    version=meta.get(VERSION)
    if not isinstance(version,str) or not version:
        raise RPCError(-32602,"Missing or invalid protocolVersion")
    
    if not valid_capabilities(meta.get(CAPS)):
            raise RPCError(-32602, "Missing or invalid clientCapabilities")
    if INFO in meta and not valid_info(meta[INFO]):
            raise RPCError(-32602, "Invalid clientInfo")
    if version not in modern_versions:
            raise RPCError(-32022, "Unsupported protocol version",
                           {"requested": version, "supported": list(advertised_versions)})
    
    return version
    
    
    
    
        
