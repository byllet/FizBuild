from http import HTTPStatus

import httpx
from pydantic import TypeAdapter, ValidationError


class UpstreamError(RuntimeError):
    def __init__(self, status_code: HTTPStatus, message: str):
        super().__init__(message)
        self.status_code = status_code


def send_json[T](
    service: str,
    request: httpx.Request,
    response_type: TypeAdapter[T],
    *,
    bad_request_detail: str | None = None,
) -> T:
    try:
        with httpx.Client(timeout=5.0) as client:
            response = client.send(request)
    except httpx.RequestError as exc:
        raise UpstreamError(HTTPStatus.SERVICE_UNAVAILABLE, f"{service} unavailable") from exc

    if response.is_server_error:
        raise UpstreamError(HTTPStatus.SERVICE_UNAVAILABLE, f"{service} unavailable")
    if response.status_code == HTTPStatus.BAD_REQUEST and bad_request_detail is not None:
        try:
            error_body = response.json()
        except ValueError:
            error_body = None
        if error_body == {"detail": bad_request_detail}:
            raise UpstreamError(HTTPStatus.BAD_REQUEST, bad_request_detail)
    if not response.is_success:
        raise UpstreamError(HTTPStatus.BAD_GATEWAY, f"invalid {service} response")

    try:
        return response_type.validate_json(response.content, strict=True)
    except ValidationError as exc:
        raise UpstreamError(HTTPStatus.BAD_GATEWAY, f"invalid {service} response") from exc
