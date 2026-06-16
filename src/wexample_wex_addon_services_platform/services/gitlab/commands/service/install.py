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
    description="Configure gitlab service in app config",
    tags=[
        DomainTag.CI,
        DomainTag.GIT,
        DomainTag.PLATFORM,
        DomainTag.SERVICE,
        EffectTag.WRITE,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
        ScopeTag.REMOTE,
    ],
)
def gitlab__service__install(
    context: ExecutionContext,
    service: AppService,
) -> None:
    app_workdir = service.app_workdir
    svc_name = service.name
    app_name = app_workdir.get_config().search("global.name").get_str()
    config_file = app_workdir.get_config_file()
    config = config_file.read_config()

    svc_path = f"service.{svc_name}"
    config.set_by_path(f"{svc_path}.host", f"{app_name}_{svc_name}")
    config.set_by_path(f"{svc_path}.port", 80)
    config.set_by_path(f"{svc_path}.port_ssh", 4567)

    config_file.write_config(config)
    app_workdir.get_runtime_config(rebuild=True)

    context.io.log(f"Configured gitlab service for app '{app_name}'")
