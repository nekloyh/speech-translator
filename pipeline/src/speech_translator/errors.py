class AppError(Exception):
    code: str = "INTERNAL_ERROR"
    http_status: int = 500

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidAudioFormat(AppError):
    code = "INVALID_AUDIO_FORMAT"
    http_status = 415


class AudioTooLarge(AppError):
    code = "AUDIO_TOO_LARGE"
    http_status = 413


class AudioTooLong(AppError):
    code = "AUDIO_TOO_LONG"
    http_status = 400


class UnsupportedLanguage(AppError):
    code = "UNSUPPORTED_LANGUAGE"
    http_status = 400


class StyleTooLong(AppError):
    code = "STYLE_TOO_LONG"
    http_status = 400


class ValidationError(AppError):
    code = "VALIDATION_ERROR"
    http_status = 422


class ProviderError(AppError):
    code = "PROVIDER_ERROR"
    http_status = 502


class AudioNotFound(AppError):
    code = "AUDIO_NOT_FOUND"
    http_status = 404


class InternalError(AppError):
    code = "INTERNAL_ERROR"
    http_status = 500
