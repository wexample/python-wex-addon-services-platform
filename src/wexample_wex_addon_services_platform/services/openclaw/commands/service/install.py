from __future__ import annotations

import json
from typing import TYPE_CHECKING

from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

if TYPE_CHECKING:
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Configure openclaw service in app config",
)
def openclaw__service__install(
    context: ExecutionContext,
    service: AppService,
) -> None:
    import os

    from wexample_helpers.helpers.string import string_random_token

    config_file = service.app_workdir.get_config_file()
    config = config_file.read_config()

    config.set_by_path(f"service.{service.name}.skip_onboarding", True)
    config.set_by_path(f"service.{service.name}.sandbox", False)
    config.set_by_path(
        f"service.{service.name}.init_token",
        string_random_token(),
    )

    config_file.write_config(config)
    service.app_workdir.get_runtime_config(rebuild=True)

    # Seed openclaw.json once. The container then owns this file (tokens,
    # paired devices, last-good snapshots) — do not touch it on subsequent
    # runs.
    json_path = service.app_workdir.get_path() / "openclaw" / "data" / "openclaw.json"
    if not json_path.exists():
        domain = config.search("domain").get_str_or_none()
        allowed_origins = [
            "http://localhost:18789",
            "http://127.0.0.1:18789",
        ]
        if domain:
            allowed_origins += [f"http://{domain}", f"https://{domain}"]

        payload = {
            "gateway": {
                "mode": "local",
                "controlUi": {"allowedOrigins": allowed_origins},
                # RFC1918 — covers any docker bridge the wex-proxy sidecar
                # lands on without hard-coding a CIDR.
                "trustedProxies": [
                    "10.0.0.0/8",
                    "172.16.0.0/12",
                    "192.168.0.0/16",
                ],
            }
        }

        json_path.parent.mkdir(parents=True, exist_ok=True)
        json_path.write_text(json.dumps(payload, indent=2) + "\n")
        json_path.chmod(0o750)
        try:
            os.chown(json_path, 1000, 1000)
        except PermissionError:
            context.io.warning(
                f"Could not chown {json_path} to 1000:1000 (run as root if needed)"
            )

        context.io.log(f"Seeded {json_path.name}")

    context.io.log("Configured openclaw service defaults")
