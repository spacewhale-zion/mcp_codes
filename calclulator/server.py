import json
import sys
import inspect

def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    return a / b

def make_error(req_id,code,message):
    return {
        "jsonrpc":"2.0",
        "error":{
            "code":code,
            "message":message
        },
        "id":req_id
    }

METHODS={
    "add": add,
    "subtract": subtract,
    "multiply": multiply,
    "divide": divide
}

def handle_message(raw_message):

    try:
        request = json.loads(raw_message)

    except json.JSONDecodeError:
        return make_error(None, -32700, "Parse error")

    if isinstance(request, list):

        if not request:
            return make_error(None, -32600, "Invalid Request")

        responses = []

        for item in request:
            response = handle_request(item)

            if response is not None:
                responses.append(response)

        return responses if responses else None

    return handle_request(request)


def handle_request(request):
    
    if not isinstance(request,dict):
        return make_error(None,-32600,"Invalid Request")
    
    request_id=request.get("id")
    
    if request_id is not None and type(request_id) not in (str, int):
        return make_error(None,-32600,"Invalid Request: 'id' must be a string or integer")
    
    if (request.get("jsonrpc") != "2.0" or not isinstance(request.get("method"),str)):
        return make_error(request_id,-32600,"Invalid Request: 'jsonrpc' must be '2.0' and 'method' must be a string")
    
    is_notification = "id" not in request
    
    def fail(code,message):
        if is_notification:
            return None
        
        return make_error(request_id,code,message)
    
    method_name=request["method"]
    
    params=request.get("params",[])
    
    if method_name not in METHODS:
        return fail(-32601,"Method not found")
    
    func=METHODS[method_name]
    
    try:
        signature=inspect.signature(func)
        
        if isinstance(params, dict):
            bound=signature.bind(**params)
        elif isinstance(params, list):
            bound=signature.bind(*params)
        else:
            return fail(-32602, "Invalid params: expected an array or object")
        
    except TypeError as e:
        return fail(-32602, "Invalid params: " + str(e))
    
    try:
        result=func(*bound.args,**bound.kwargs)
        
    except ZeroDivisionError:
        return fail(-32000,"Server error: division by zero")
    
    except Exception:
        return fail(-32000,"Server error: " + str(sys.exc_info()[1]))
    
    if is_notification:
        return None
        
    return{
        "jsonrpc":"2.0",
        "result":result,
        "id":request_id
    }
    
def main():

    for line in sys.stdin:

        response = handle_message(line)

        if response is not None:
            print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
