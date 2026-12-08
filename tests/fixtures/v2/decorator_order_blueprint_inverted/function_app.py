# mypy: ignore-errors
import azure.functions as func
from azure_functions_validation import validate_http
from pydantic import BaseModel

bp = func.Blueprint()


class Body(BaseModel):
    name: str


@validate_http(body=Body)
@bp.route(route="a", methods=["POST"])
def a(req: func.HttpRequest, body: Body):
    return {"ok": True}
