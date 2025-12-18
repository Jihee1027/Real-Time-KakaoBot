class AppException(Exception):
    def __init__(self, message: str, error: Exception = None):
        super().__init__(message)
        self.message = message
        self.error = error
        
    def __str__(self):
        return self.message + (f" -> {str(self.error)}" if self.error else "")

class EmailException(AppException):
    def __init__(self, message: str, error: Exception = None):
        super().__init__(message, error)
        
class DataFetchServiceException(AppException):
    def __init__(self, message: str, error: Exception = None):
        super().__init__(message, error)
 
class AppwideLoggerException(AppException):
    pass

class DataTransformerException(AppException):
    def __init__(self, message: str, error: Exception = None):
        super().__init__(message, error)

class FileHandlerException(AppException):
    def __init__(self, message: str, error: Exception = None):
        super().__init__(message, error)
        
class DataSaverServiceException(AppException):
    def __init__(self, message: str, error: Exception = None):
        super().__init__(message, error)
        
class TaskException(AppException):
    def __init__(self, message: str, error: Exception = None):
        super().__init__(message, error)
        
class DataFormatterServiceException(AppException):
    def __init__(self, message: str, error: Exception = None):
        super().__init__(message, error)