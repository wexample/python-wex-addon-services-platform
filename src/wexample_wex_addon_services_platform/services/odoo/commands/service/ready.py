from __future__ import annotations

from typing import TYPE_CHECKING

from wexample_cli.const.tags import AudienceTag, EffectTag, ScopeTag
from wexample_cli.decorator.command import command
from wexample_wex_core.const.globals import COMMAND_TYPE_SERVICE

from wexample_wex_addon_services_platform.const.tags import DomainTag

if TYPE_CHECKING:
    from wexample_app.response.boolean_response import BooleanResponse
    from wexample_cli.context.execution_context import ExecutionContext
    from wexample_wex_addon_app.service.app_service import AppService


@command(
    type=COMMAND_TYPE_SERVICE,
    description="Check if odoo service is ready",
    tags=[
        DomainTag.PLATFORM,
        DomainTag.SERVICE,
        EffectTag.IDEMPOTENT,
        EffectTag.NETWORK_CALL,
        EffectTag.READ_ONLY,
        EffectTag.SUBPROCESS_SPAWN,
        AudienceTag.AGENT_SAFE,
        ScopeTag.APP,
        ScopeTag.LOCAL,
    ],
)
def odoo__service__ready(
    context: ExecutionContext,
    service: AppService,
) -> BooleanResponse:
    import subprocess

    from wexample_app.response.boolean_response import BooleanResponse

    runtime = service.app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{service.name}"

    # /web/login responds 200 once Odoo finished its module init pass and the
    # HTTP worker is up. Before that the port may be open but routing returns
    # 5xx during `-i base` initialization.
    result = subprocess.run(
        [
            "docker",
            "exec",
            container_name,
            "curl",
            "-sf",
            "-o",
            "/dev/null",
            "http://localhost:8069/web/login",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    return BooleanResponse(kernel=context.kernel, content=result.returncode == 0)
