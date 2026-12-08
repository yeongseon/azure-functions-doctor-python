# mypy: ignore-errors
import azure.functions as af
from azure_functions_logging import with_context as wc
from azure_functions_openapi import openapi as oa
from azure_functions_validation import validate_http as vh
from pydantic import BaseModel

app = af.FunctionApp(http_auth_level=af.AuthLevel.ANONYMOUS)


class Body(BaseModel):
    name: str


@oa(summary="aliased metadata decorator")
@app.route(route="a", methods=["POST"])
@wc
@vh(body=Body)
def a(req: af.HttpRequest, body: Body):
    return {"ok": True}


@app.route(route="b", methods=["POST"])
@vh(body=Body)
def b(req: af.HttpRequest, body: Body):
    return {"ok": True}
