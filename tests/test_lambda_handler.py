
from unittest.mock import MagicMock

from backend.lambda_handler import handler


def test_lambda_handler_root_endpoint():
    event = {
        "version": "2.0",
        "routeKey": "GET /",
        "rawPath": "/",
        "rawQueryString": "",
        "headers": {
            "host": "localhost",
            "x-forwarded-proto": "https"
        },
        "requestContext": {
            "http": {
                "method": "GET",
                "path": "/",
                "protocol": "HTTP/1.1",
                "sourceIp": "127.0.0.1",
                "userAgent": "pytest"
            }
        },
        "isBase64Encoded": False
    }

    context = MagicMock(aws_request_id="test-request")

    response = handler(event, context)

    assert response["statusCode"] == 200
    assert "Multi-Tenant SaaS API is running" in response["body"]
