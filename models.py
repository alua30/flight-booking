class Flight:
    """Бір рейс: коды, бағыты және бос орын саны."""

    def __init__(self, code, route, seats):
        self._code = code
        self._route = route
        self._seats = seats

    def __str__(self):
        return f"Flight({self._code}, {self._route}, бос орын: {self._seats})"

    # @property қорғалған атрибутты тек оқуға ашады: flight.code
    @property
    def code(self):
        return self._code

    @property
    def route(self):
        return self._route

    @property
    def seats(self):
        return self._seats

    def reserve(self):
        """Бос орын болса, оны 1-ге азайтып, True қайтарады."""
        if self._seats > 0:
            self._seats -= 1
            return True
        return False
