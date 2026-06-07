from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.decorator.command import command
from wexample_cli.decorator.option import option
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@option(
    name="url",
    short_name="u",
    type=str,
    required=True,
    description="GitLab instance URL (e.g. https://gitlab.example.com)",
)
@option(
    name="token",
    short_name="t",
    type=str,
    required=True,
    description="Runner authentication token (glrt-...) obtained from GitLab UI",
)
@option(
    name="name",
    short_name="n",
    type=str,
    required=False,
    description="Runner display name in GitLab (defaults to hostname)",
)
@option(
    name="executor",
    type=str,
    required=False,
    description="Executor type (docker, shell, ...)",
)
@option(
    name="image",
    type=str,
    required=False,
    description="Default docker image when executor=docker",
)
@option(
    name="privileged",
    type=bool,
    is_flag=True,
    required=False,
    description="Run docker executor in privileged mode (needed for dind builds)",
)
@command(
    type=COMMAND_TYPE_SERVICE,
    description="Register a new [[runners]] entry against a GitLab instance",
)
def gitlab_runner__runner__register(
    context: ExecutionContext,
    service: AppService,
    url: str,
    token: str,
    name: str | None = None,
    executor: str = "docker",
    image: str = "alpine:latest",
    privileged: bool = False,
) -> None:
    import subprocess

    runtime = service.app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{service.name}"

    cmd = [
        "docker",
        "exec",
        container_name,
        "gitlab-runner",
        "register",
        "--non-interactive",
        "--url",
        url,
        "--token",
        token,
        "--executor",
        executor,
    ]
    if name:
        cmd += ["--name", name]
    if executor == "docker":
        cmd += ["--docker-image", image]
        if privileged:
            cmd += ["--docker-privileged"]
        cmd += [
            "--docker-volumes",
            "/cache",
            "--docker-volumes",
            "/var/run/docker.sock:/var/run/docker.sock",
            "--docker-volumes",
            "/var/www:/var/www",
        ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"gitlab-runner register failed:\n{result.stderr}")

    context.io.log(f"Registered runner against {url}")
    if result.stdout:
        context.io.log(result.stdout.strip())
