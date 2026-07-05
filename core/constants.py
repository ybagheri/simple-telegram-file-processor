class MessageType:
    JOB = "job"
    RESULT = "result"
    PASSWORD_REQUEST = "password_request"
    PASSWORD_RESPONSE = "password_response"
    ERROR = "error"
    INFO = "info"

class FileType:
    VIDEO = "video"
    AUDIO = "audio"
    PDF = "pdf"
    ARCHIVE = "archive"
    IMAGE = "image"
    UNKNOWN = "unknown"

class JobStatus:
    PENDING = "pending"
    DOWNLOADING = "downloading"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    PASSWORD_NEEDED = "password_needed"
