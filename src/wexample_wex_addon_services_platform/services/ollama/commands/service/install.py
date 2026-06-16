from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

from wexample_wex_addon_services_platform.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Configure ollama service in app config",
    tags=[
        DomainTag.AI,
        DomainTag.SERVICE,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def ollama__service__install(
    context: ExecutionContext,
    service: AppService,
) -> None:
    app_workdir = service.app_workdir
    app_name = app_workdir.get_config().search("global.name").get_str()
    config_file = app_workdir.get_config_file()
    config = config_file.read_config()

    service_name = service.name
    service_key = f"service.{service_name}"
    config.set_by_path(f"{service_key}.host", f"{app_name}_{service_name}")
    config.set_by_path(f"{service_key}.port", 11434)

    config_file.write_config(config)
    app_workdir.get_runtime_config(rebuild=True)

    context.io.log(f"Configured ollama service for app '{app_name}'")
