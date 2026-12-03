from apps.results.mappers.ratios import map_ratio_results
from apps.services.schema.scenarios import CreateScenarioRequest, UpdateScenarioRequest
from core.catalog.fields import NewScenario, ScenarioPatch


def map_new_scenario(request: CreateScenarioRequest) -> NewScenario:
    return NewScenario(
        service_id=request.service_id,
        name=request.name,
        file=request.file,
        tags=[tag.value for tag in request.tags],
        version=request.version,
        ratio_total=map_ratio_results(request.ratio_total),
        ratio_per_class=map_ratio_results(request.ratio_per_class),
        number_of_users=request.number_of_users,
        runtime_duration=request.runtime_duration,
    )


def map_scenario_patch(request: UpdateScenarioRequest) -> ScenarioPatch:
    fields: ScenarioPatch = {}
    if "name" in request.model_fields_set:
        fields["name"] = request.name
    if "file" in request.model_fields_set:
        fields["file"] = request.file
    if "tags" in request.model_fields_set:
        fields["tags"] = (
            [tag.value for tag in request.tags] if request.tags is not None else None
        )
    if "version" in request.model_fields_set:
        fields["version"] = request.version
    if "ratio_total" in request.model_fields_set:
        fields["ratio_total"] = (
            map_ratio_results(request.ratio_total, include_default_id=False)
            if request.ratio_total is not None
            else None
        )
    if "ratio_per_class" in request.model_fields_set:
        fields["ratio_per_class"] = (
            map_ratio_results(request.ratio_per_class, include_default_id=False)
            if request.ratio_per_class is not None
            else None
        )
    if "number_of_users" in request.model_fields_set:
        fields["number_of_users"] = request.number_of_users
    if "runtime_duration" in request.model_fields_set:
        fields["runtime_duration"] = request.runtime_duration
    return fields
