from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.decorator.command import command
from wexample_cli.decorator.option import option
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@option(
    name="name",
    short_name="n",
    type=str,
    required=True,
    description="Runner name as it appears in config.toml ([[runners]].name)",
)
@command(
    type=COMMAND_TYPE_SERVICE,
    description="Unregister a runner by name (drops the [[runners]] block)",
)
def gitlab_runner__runner__unregister(
    context: ExecutionContext,
    service: AppService,
    name: str,
) -> None:
    import subprocess

    runtime = service.app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{service.name}"

    result = subprocess.run(
        [
            "docker",
            "exec",
            container_name,
            "gitlab-runner",
            "unregister",
            "--name",
            name,
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"gitlab-runner unregister failed:\n{result.stderr}")

    context.io.log(f"Unregistered runner '{name}'")
