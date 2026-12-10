# Message Classifier

`message_classifier.py` is a small example of handling JSON-RPC 2.0 messages. It checks incoming Python objects, identifies what kind of message they represent, and tracks outgoing requests until their responses arrive.

## What it does

- **Validates and classifies messages** as requests, notifications, successful responses, or error responses.
- **Tracks outgoing requests** by ID and associates each one with a label, such as `Redis` or `Postgres`.
- **Processes incoming messages:** prints notifications, reports successful or failed requests, and removes completed requests from the pending list.
- **Rejects malformed messages**, including responses that contain both `result` and `error` or neither.

The classifier expects message objects to use the `jsonrpc` value `"2.0"`. Request and response IDs may be strings or integers. Error responses may also use a `null` ID to represent an error that could not be matched to a request.

## Run the example

From this directory, run:

```bash
python message_classifier.py
```

The example registers two requests, handles a notification, processes the requests' responses, shows which request remains pending after the first response, and demonstrates rejection of an invalid response.

## Main functions

- `classify_message(value)` validates a message and returns a typed dictionary with its `kind` and relevant fields. It raises `ValueError` for invalid messages.
- `track_request(raw, label)` validates and registers an outgoing request in `pending_requests`.
- `receive_message(raw)` validates and handles an incoming notification or response. Incoming requests are rejected because this example expects server messages to be responses or notifications.

The `TypedDict` definitions and `JsonRpcMessage` union describe the shape of each classified message for static type checking; they do not add runtime validation on their own.
