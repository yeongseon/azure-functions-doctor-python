# mypy: ignore-errors
import azure.functions as func
from azure_functions_openapi import openapi
from azure_functions_validation import validate_http
from pydantic import BaseModel

bp = func.Blueprint()


class Body(BaseModel):
    name: str


@openapi(summary="blueprint, decorator above the route")
@bp.route(route="bp-above", methods=["POST"])
@validate_http(body=Body)
def bp_above(req: func.HttpRequest, body: Body):
    return {"ok": True}


@bp.route(route="bp-below", methods=["POST"])
@openapi(summary="blueprint, decorator below the route")
@validate_http(body=Body)
def bp_below(req: func.HttpRequest, body: Body):
    return {"ok": True}
