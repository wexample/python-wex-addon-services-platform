from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Configure gitlab_runner service in app config",
)
def gitlab_runner__service__install(
    context: ExecutionContext,
    service: AppService,
) -> None:
    app_name = service.app_workdir.get_config().search("global.name").get_str()
    config_file = service.app_workdir.get_config_file()
    config = config_file.read_config()

    # Default concurrency: 4 jobs in parallel across all registered runners.
    # User can bump this in config.yml then rerun service/setup to apply.
    concurrent = (
        config.search(f"service.{service.name}.concurrent").get_int_or_none() or 4
    )
    config.set_by_path(f"service.{service.name}.concurrent", concurrent)

    config_file.write_config(config)
    service.app_workdir.get_runtime_config(rebuild=True)

    context.io.log(
        f"Configured gitlab_runner service for app '{app_name}' "
        f"(concurrent={concurrent})"
    )
