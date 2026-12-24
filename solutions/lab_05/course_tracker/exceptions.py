class CourseError(Exception):
    pass


class ValidationError(CourseError):
    pass


class DuplicateError(ValidationError):
    pass


class MissingError(CourseError):
    pass
