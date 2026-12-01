FAILURE_MESSAGES = {
    "WORKER_UNAVAILABLE": "The generation worker is unavailable. Try again later.",
    "WORKER_TIMEOUT": "Generation timed out. Try again later.",
    "WORKER_OUTPUT_INVALID": "The generation worker returned an invalid result.",
    "RESULT_MISMATCH": "The result did not match this generation job.",
    "SPEC_INVALID": "The generated game did not match the supported game specification.",
    "SPEC_SEMANTICS_INVALID": "The generated game contains invalid gameplay references or rules.",
    "ENDING_UNREACHABLE": "The generated game has no reachable winning ending.",
    "ENDING_UNVERIFIED": "A reachable winning ending could not be verified within the search limit.",
    "UNSUPPORTED_STORY": "The story cannot be represented in the supported game format.",
    "UNSAFE_CONTENT": "The generation worker rejected content that cannot be published.",
    "GENERATION_FAILED": "The worker could not generate a game.",
    "DEMO_STORY_UNSUPPORTED": "Demo mode only accepts the Lighthouse Key calibration story.",
    "JOB_INTERRUPTED": "The service restarted during generation. Submit a new version to retry.",
    "INTERNAL_ERROR": "The service could not finish this generation.",
}


class ApiProblem(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(code)
        self.status = status
        self.code = code
        self.message = message


class GenerationFailure(Exception):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def problem(code: str, message: str | None = None) -> dict[str, str]:
    return {"code": code, "message": message if message is not None else FAILURE_MESSAGES[code]}
