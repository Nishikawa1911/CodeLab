"""
Жобаға тән (custom) ерекшеліктер (exceptions) мен оларды JSON жауапқа
түрлендіретін handler-лер.

Сервис/репозиторий қабаттары HTTPException-ді тікелей тудырмайды — орнына
осы жердегі домендік ерекшеліктерді көтереді, ал FastAPI handler-лері оларды
дұрыс HTTP статус-кодына және бірыңғай форматтағы JSON денеге айналдырады.
"""
from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppException(Exception):
    """Барлық домендік ерекшеліктердің базалық класы."""

    status_code: int = status.HTTP_400_BAD_REQUEST
    error_code: str = "APP_ERROR"

    def __init__(self, message: str, *, status_code: int | None = None, error_code: str | None = None):
        self.message = message
        if status_code is not None:
            self.status_code = status_code
        if error_code is not None:
            self.error_code = error_code
        super().__init__(message)


class NotFoundError(AppException):
    status_code = status.HTTP_404_NOT_FOUND
    error_code = "NOT_FOUND"


class AlreadyExistsError(AppException):
    status_code = status.HTTP_409_CONFLICT
    error_code = "ALREADY_EXISTS"


class InvalidCredentialsError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "INVALID_CREDENTIALS"


class UnauthorizedError(AppException):
    status_code = status.HTTP_401_UNAUTHORIZED
    error_code = "UNAUTHORIZED"


class ForbiddenError(AppException):
    status_code = status.HTTP_403_FORBIDDEN
    error_code = "FORBIDDEN"


class ValidationFailedError(AppException):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    error_code = "VALIDATION_FAILED"


def _error_body(error_code: str, message: str, details: object | None = None) -> dict:
    return {
        "success": False,
        "error": {
            "code": error_code,
            "message": message,
            "details": details,
        },
    }


def register_exception_handlers(app: FastAPI) -> None:
    """main.py ішінде шақырылатын орталық қате өңдеу тіркеушісі."""

    @app.exception_handler(AppException)
    async def handle_app_exception(_: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(exc.error_code, exc.message),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_exception(_: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=_error_body("VALIDATION_FAILED", "Жіберілген деректер дұрыс емес", jsonable_encoder(exc.errors())),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_exception(_: Request, exc: Exception) -> JSONResponse:
        # Күтпеген серверлік қателер — production-да стек-трейсті клиентке көрсетпейміз
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=_error_body("INTERNAL_SERVER_ERROR", "Ішкі сервер қатесі орын алды"),
        )
