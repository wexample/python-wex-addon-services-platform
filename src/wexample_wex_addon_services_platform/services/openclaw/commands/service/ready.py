from __future__ import annotations

import subprocess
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
    description="Check if openclaw service is ready",
    tags=[
        DomainTag.AI,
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
def openclaw__service__ready(
    context: ExecutionContext,
    service: AppService,
) -> BooleanResponse:
    from wexample_app.response.boolean_response import BooleanResponse

    runtime = service.app_workdir.get_runtime_config()
    app_project_name = runtime.search("app.project_name").get_str()
    container_name = f"{app_project_name}_{service.name}"

    # OpenClaw gateway answers on 18789. Endpoint to refine after first install
    # — fallback to root probe accepting any HTTP response.
    result = subprocess.run(
        [
            "docker",
            "exec",
            container_name,
            "curl",
            "-sf",
            "-o",
            "/dev/null",
            "http://localhost:18789/",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    return BooleanResponse(kernel=context.kernel, content=result.returncode == 0)
