class Flight:
    def __init__(self, code, route, seats):
        self._code = code
        self._route = route
        self._seats = seats

    def __str__(self):
        return f"Flight({self._code}, {self._route}, бос орын: {self._seats})"