from apps.services.schema.services import CreateServiceRequest, UpdateServiceRequest
from core.catalog.fields import NewService, ServicePatch


def map_new_service(request: CreateServiceRequest) -> NewService:
    return NewService(
        url=str(request.url),
        name=request.name,
        cluster=request.cluster,
        namespace=request.namespace,
    )


def map_service_patch(request: UpdateServiceRequest) -> ServicePatch:
    fields: ServicePatch = {}
    if "url" in request.model_fields_set:
        fields["url"] = str(request.url) if request.url is not None else None
    if "name" in request.model_fields_set:
        fields["name"] = request.name
    if "cluster" in request.model_fields_set:
        fields["cluster"] = request.cluster
    if "namespace" in request.model_fields_set:
        fields["namespace"] = request.namespace
    return fields
