import logging
import time

import grpc
from google.protobuf.json_format import MessageToDict

from pb.iim_pb2 import IterationStatusRequest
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
