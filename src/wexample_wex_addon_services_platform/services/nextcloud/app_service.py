from __future__ import annotations

from wexample_filestate.const.disk import DiskItemType
from wexample_wex_addon_app.service.app_service import AppService as BaseAppService

# Nextcloud container runs as uid 33 (www-data) — constant across all calls.
_NC_MODE = {"owner": "33:33", "permissions": "750", "recursive": True}

# Workdir contribution is fully static; hoist to avoid rebuilding on every call.
_NC_WORKDIR_CONTRIBUTION = {
    "children": [
        {
            "name": "nextcloud",
            "type": DiskItemType.DIRECTORY,
            "should_exist": True,
            "children": [
                {
                    "name": "data",
                    "type": DiskItemType.DIRECTORY,
                    "should_exist": True,
                    "mode": _NC_MODE,
                },
            ],
        },
    ]
}


class AppService(BaseAppService):
    def get_workdir_contribution(self, workdir) -> dict:
        return _NC_WORKDIR_CONTRIBUTION
