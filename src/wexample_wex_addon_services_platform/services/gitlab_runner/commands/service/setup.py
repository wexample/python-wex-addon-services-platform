from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Seed gitlab-runner config.toml if missing",
)
def gitlab_runner__service__setup(
    context: ExecutionContext,
    service: AppService,
) -> None:
    # config.toml is the single source of truth for all registered runners
    # (each [[runners]] block carries its own token + executor). When it's
    # already present (typical: repo cloned from git with a versioned
    # config.toml), we leave it alone. Otherwise seed a minimal stub so the
    # container has a valid file to mount.
    runtime = service.app_workdir.get_runtime_config()
    concurrent = runtime.search(
        f"service.{service.name}.concurrent"
    ).get_int_or_default(4)

    conf_path = service.app_workdir.get_path() / "config" / "config.toml"
    if conf_path.exists():
        return

    conf_lines = [
        f"concurrent = {concurrent}",
        "check_interval = 0",
        "",
        "[session_server]",
        "  session_timeout = 1800",
        "",
    ]

    conf_path.parent.mkdir(parents=True, exist_ok=True)
    conf_path.write_text("\n".join(conf_lines))

    context.io.log(f"Seeded {conf_path.name}")
