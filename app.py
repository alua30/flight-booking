import os
from datetime import date, time

from flask import Flask, abort, flash, redirect, render_template, request, url_for

import database
from config import MAX_SEATS

app = Flask(__name__)
# Құпия кілт flash-хабарламаларға керек. Серверде ол SECRET_KEY айнымалысынан алынады
app.secret_key = os.environ.get("SECRET_KEY", "tek-oz-kompyuterime-arnalgan")

database.create_tables()


@app.template_filter("money")
def money(value):
    """24900 -> 24 900"""
    return f"{value:,}".replace(",", " ")


@app.template_filter("kz_date")
def kz_date(value):
    """2026-12-31 -> 31.12.2026"""
    return date.fromisoformat(value).strftime("%d.%m.%Y")


def seat_names(capacity):
    """Орын атаулары: 1A, 1B, ..., 1F, 2A, ... Бір қатарда 6 орын."""
    return [f"{i // 6 + 1}{'ABCDEF'[i % 6]}" for i in range(capacity)]


@app.route("/")
def index():
    search = request.args.get("q", "").strip()
    return render_template("index.html", cards=database.get_flights(search), search=search)


@app.route("/flight/<code>")
def flight_page(code):
    card = database.get_flight(code)
    if card is None:
        abort(404)
    return render_template("flight.html", card=card,
                           seats=seat_names(card["capacity"]),
                           taken=database.get_taken_seats(code))


@app.route("/flight/<code>/book", methods=["POST"])
def book(code):
    card = database.get_flight(code)
    if card is None:
        abort(404)
    flight = card["flight"]
    passenger = request.form.get("passenger", "").strip()
    seat = request.form.get("seat", "")

    if not passenger or len(passenger) > 60:
        flash("Жолаушының аты-жөнін жазыңыз (60 таңбаға дейін).", "error")
    elif seat not in seat_names(card["capacity"]):
        flash("Схемадан орын таңдаңыз.", "error")
    elif not flight.reserve():
        flash("Бұл рейсте бос орын қалмады.", "error")
    elif not database.add_booking(code, passenger, seat):
        flash(f"{seat} орнын басқа жолаушы алып қойды. Басқа орын таңдаңыз.", "error")
    else:
        flash(f"{seat} орны брондалды. Рейсте {flight.seats} бос орын қалды.", "ok")
        return redirect(url_for("bookings_page"))
    return redirect(url_for("flight_page", code=code))


@app.route("/bookings")
def bookings_page():
    return render_template("bookings.html", bookings=database.get_bookings())


@app.route("/bookings/<int:booking_id>/cancel", methods=["POST"])
def cancel(booking_id):
    database.delete_booking(booking_id)
    flash("Бронь жойылды, орын қайта босады.", "ok")
    return redirect(url_for("bookings_page"))


@app.route("/flights/new", methods=["GET", "POST"])
def new_flight():
    if request.method == "POST":
        form = request.form
        code = form.get("code", "").strip().upper()
        origin = form.get("origin", "").strip()
        target = form.get("target", "").strip()
        try:
            day = date.fromisoformat(form.get("day", "")).isoformat()
            hour = time.fromisoformat(form.get("time", "")).strftime("%H:%M")
            price = int(form.get("price", ""))
            capacity = int(form.get("capacity", ""))
        except ValueError:
            flash("Күнді, уақытты, бағаны және орын санын дұрыс толтырыңыз.", "error")
            return render_template("new_flight.html", max_seats=MAX_SEATS, form=form)

        if not (code.isalnum() and origin and target):
            flash("Рейс коды тек әріп пен цифрдан тұрады, қалалар бос болмауы керек.", "error")
        elif price <= 0:
            flash("Баға нөлден үлкен болуы керек.", "error")
        elif not 1 <= capacity <= MAX_SEATS:
            flash(f"Орын саны 1 мен {MAX_SEATS} аралығында болуы керек.", "error")
        elif not database.add_flight(code, f"{origin} - {target}", day, hour, price, capacity):
            flash(f"{code} коды бар рейс бұрыннан бар.", "error")
        else:
            flash(f"{code} рейсі қосылды.", "ok")
            return redirect(url_for("index"))
        return render_template("new_flight.html", max_seats=MAX_SEATS, form=form)
    return render_template("new_flight.html", max_seats=MAX_SEATS, form={})


if __name__ == "__main__":
    app.run(debug=True)
