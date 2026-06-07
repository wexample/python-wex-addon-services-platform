from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="List registered runners and their status against their GitLab instance",
)
def gitlab_runner__runner__list(
    context: ExecutionContext,
    service: AppService,
) -> None:
    import subprocess

    runtime = service.app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{service.name}"

    # `gitlab-runner list` reads config.toml and prints one line per
    # [[runners]] block; `gitlab-runner verify` then talks to each GitLab to
    # confirm the token is still valid.
    list_result = subprocess.run(
        ["docker", "exec", container_name, "gitlab-runner", "list"],
        capture_output=True,
        text=True,
    )
    context.io.log(list_result.stdout or list_result.stderr)

    verify_result = subprocess.run(
        ["docker", "exec", container_name, "gitlab-runner", "verify"],
        capture_output=True,
        text=True,
    )
    context.io.log(verify_result.stdout or verify_result.stderr)
