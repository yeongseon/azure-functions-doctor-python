# mypy: ignore-errors
"""Both valid @openapi layouts (above and below the route) with app-scanned docs."""

import azure.functions as func
from azure_functions_openapi import openapi, register_openapi_routes
from azure_functions_validation import validate_http
from blueprints import bp
from pydantic import BaseModel

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)
app.register_functions(bp)
register_openapi_routes(app)


class Body(BaseModel):
    name: str


@openapi(summary="decorator above the route")
@app.route(route="above", methods=["POST"])
@validate_http(body=Body)
def above(req: func.HttpRequest, body: Body):
    return {"ok": True}


@app.route(route="below", methods=["POST"])
@openapi(summary="decorator below the route")
@validate_http(body=Body)
def below(req: func.HttpRequest, body: Body):
    return {"ok": True}
