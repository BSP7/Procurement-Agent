import time
from typing import Any
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from fastapi import FastAPI
from app.core.config import settings

class TelemetryService:
    @staticmethod
    def setup_telemetry(app: FastAPI):
        if not settings.ENABLE_TELEMETRY:
            return

        resource = Resource(attributes={
            "service.name": settings.PROJECT_NAME
        })

        provider = TracerProvider(resource=resource)
        processor = BatchSpanProcessor(OTLPSpanExporter())
        provider.add_span_processor(processor)

        # Sets the global default tracer provider
        trace.set_tracer_provider(provider)

        # Instrument FastAPI
        FastAPIInstrumentor.instrument_app(app)

    @staticmethod
    def get_tracer(module_name: str):
        return trace.get_tracer(module_name)
