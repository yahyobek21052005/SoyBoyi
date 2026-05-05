from app.tools.retrieve_site_info import retrieve_site_info


def register_project_tools(mcp):
    @mcp.tool()
    def get_project_info(project_name: str) -> dict:
        """
        Get structured information for a real estate project.

        Args:
            project_name: Project name, for example "SOY BO'YI" or "C1"
        """
        result = retrieve_site_info(
            query="project_info",
            project_name=project_name,
        )

        if not isinstance(result, dict):
            return {
                "found": False,
                "message": "Unexpected response format",
            }

        if result.get("error"):
            return {
                "found": False,
                "project_name": project_name,
                "message": result["error"],
            }

        return {
            "found": True,
            "project_name": result.get("name"),
            "status": result.get("status"),
            "guarantee": result.get("guarantee"),
            "description": result.get("description"),
            "address": result.get("address"),
            "phones": result.get("phones"),
            "emails": result.get("emails"),
            "working_hours": result.get("working_hours"),
            "blocks": result.get("blocks"),
            "apartments": result.get("apartments"),
            "phases": result.get("phases"),
            "project_area": result.get("project_area"),
            "highlights": result.get("highlights"),
        }
