type RequestId = string | number;

type JsonRpcMessage =
  | { kind: "request"; id: RequestId; method: string }
  | { kind: "notification"; method: string }
  | { kind: "result"; id: RequestId; result: unknown }
  | {
      kind: "error";
      id: RequestId | null;
      error: { code: number; message: string };
    };

function isObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}
