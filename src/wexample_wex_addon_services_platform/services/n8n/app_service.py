from __future__ import annotations

from wexample_wex_addon_app.service.app_service import AppService as BaseAppService


class AppService(BaseAppService):
    def get_workdir_contribution(self, workdir) -> dict:
        from wexample_filestate.const.disk import DiskItemType

        # n8n container runs as uid 1000 (node user)
        return {
            "children": [
                {
                    "name": "n8n",
                    "type": DiskItemType.DIRECTORY,
                    "should_exist": True,
                    "mode": {
                        "owner": "1000:1000",
                        "permissions": "750",
                        "recursive": True,
                    },
                },
            ]
        }
