from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

if TYPE_CHECKING:
    from wexample_app.response.boolean_response import BooleanResponse
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Check if gitlab_runner service is ready",
)
def gitlab_runner__service__ready(
    context: ExecutionContext,
    service: AppService,
) -> BooleanResponse:
    import subprocess

    from wexample_app.response.boolean_response import BooleanResponse

    runtime = service.app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{service.name}"

    # `gitlab-runner verify` returns 0 when the runner can reach all
    # registered GitLab instances. If no runners are registered yet it also
    # succeeds (no-op) — which is what we want for a fresh install.
    result = subprocess.run(
        ["docker", "exec", container_name, "gitlab-runner", "verify"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    return BooleanResponse(kernel=context.kernel, content=result.returncode == 0)
