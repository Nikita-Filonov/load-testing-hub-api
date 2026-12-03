from apps.integrations.schema.integrations.controllers import (
    CreateIntegrationRequest,
    UpdateIntegrationRequest,
)
from core.integrations import IntegrationPatch, NewIntegration


def map_new_integration(request: CreateIntegrationRequest) -> NewIntegration:
    return NewIntegration(
        name=request.name,
        service_id=request.service_id,
        system_type=request.system_type.value,
        order_index=request.order_index,
        url_template=request.url_template,
        environment_type=request.environment_type.value,
    )


def map_integration_patch(request: UpdateIntegrationRequest) -> IntegrationPatch:
    fields: IntegrationPatch = {}
    if "name" in request.model_fields_set:
        fields["name"] = request.name
    if "system_type" in request.model_fields_set:
        fields["system_type"] = (
            request.system_type.value if request.system_type is not None else None
        )
    if "order_index" in request.model_fields_set:
        fields["order_index"] = request.order_index
    if "url_template" in request.model_fields_set:
        fields["url_template"] = request.url_template
    if "environment_type" in request.model_fields_set:
        fields["environment_type"] = (
            request.environment_type.value
            if request.environment_type is not None
            else None
        )
    return fields
