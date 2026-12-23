# mypy: ignore-errors

import azure.functions as func
from azure_functions_logging import with_context
from azure_functions_validation import validate_http

app = func.FunctionApp()


@with_context
@app.route(route="hello")
@validate_http
def hello(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse("ok")
