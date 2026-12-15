import logging
import time

import grpc
from google.protobuf.json_format import MessageToDict

from pb.iim_pb2 import IterationStatusRequest, LogItemsRequest
from pb.iim_pb2_grpc import IIMStub

logger = logging.getLogger("rg.grpc")


class IIMClient(object):
    def __init__(self):
        self.channel = grpc.insecure_channel("0.0.0.0:50051")
        self.stub = IIMStub(self.channel)

    def get_status(self, id: int):
        req = IterationStatusRequest(id=id)
        req_size = req.ByteSize()
        started = time.perf_counter()
        try:
            resp = self.stub.GetStatus(req)
            elapsed_ms = (time.perf_counter() - started) * 1000
            resp_size = resp.ByteSize()
            data = MessageToDict(
                resp,
                preserving_proto_field_name=True,
            )
            logger.info(
                "grpc GetStatus id=%s duration_ms=%.3f req_bytes=%s resp_bytes=%s resp=%s",
                id,
                elapsed_ms,
                req_size,
                resp_size,
                data,
            )
            return data
        except grpc.RpcError as rpc_error:
            elapsed_ms = (time.perf_counter() - started) * 1000
            logger.exception(
                "grpc GetStatus failed id=%s duration_ms=%.3f req_bytes=%s",
                id,
                elapsed_ms,
                req_size,
            )
            return {
                "iim_status": rpc_error.details()
            }

    def log_items(self) -> int:
        req = LogItemsRequest(items=[])
        started = time.perf_counter()
        count = 0
        batch = []
        try:
            for resp in self.stub.LogItems(req):
                batch.append(resp.item)
                count += 1
                if len(batch) == 1000:
                    logger.info("grpc LogItems batch=%s last_item=%s", count // 1000, batch[-1])
                    batch = []
            if batch:
                logger.info("grpc LogItems tail=%s last_item=%s", len(batch), batch[-1])
            logger.info(
                "grpc LogItems done count=%s duration_ms=%.3f",
                count,
                (time.perf_counter() - started) * 1000,
            )
            return count
        except grpc.RpcError:
            logger.exception("grpc LogItems failed count=%s", count)
            return count
