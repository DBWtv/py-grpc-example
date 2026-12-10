import logging
from concurrent import futures

import grpc
from grpc_interceptor import ExceptionToStatusInterceptor

from pb.iim_pb2_grpc import add_IIMServicer_to_server
from grpc_iim import IIMBaseService


def serve():

    logging.basicConfig(level=logging.DEBUG)
    logging.info('IIM Server Starter...')

    interceptors = [ExceptionToStatusInterceptor()]
    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10),
        interceptors=interceptors,
    )
    add_IIMServicer_to_server(IIMBaseService(), server)
    server.add_insecure_port("[::]:50051")
    server.start()
    server.wait_for_termination()
