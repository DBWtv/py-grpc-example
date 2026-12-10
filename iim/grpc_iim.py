import logging
import time

from grpc import StatusCode
from grpc_interceptor.exceptions import NotFound, GrpcException

from pb.iim_pb2 import IterationStatusResponse
from pb.iim_pb2_grpc import IIMServicer

from db import get_status

logger = logging.getLogger("iim.grpc")


class IIMBaseService(IIMServicer):

    def GetStatus(self, request, context):
        started = time.perf_counter()
        req_bytes = request.ByteSize()
        st = get_status(request.id)
        resp = IterationStatusResponse(status=st)
        duration_ms = (time.perf_counter() - started) * 1000
        logger.info(
            "grpc GetStatus id=%s duration_ms=%.3f req_bytes=%s resp_bytes=%s status=%s",
            request.id,
            duration_ms,
            req_bytes,
            resp.ByteSize(),
            st,
        )
        return resp
