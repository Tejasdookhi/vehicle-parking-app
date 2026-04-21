from __future__ import annotations

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..models import ParkingLot, ParkingSpot, Reservation, now_ist
from ..utils import role_required

user_bp = Blueprint("user", __name__, url_prefix="/user")


def _active_reservation_for_user(user_id: int):
    return Reservation.query.filter_by(user_id=user_id, leaving_timestamp=None).first()


@user_bp.get("/dashboard")
@login_required
@role_required("user")
def dashboard():
    active = _active_reservation_for_user(current_user.id)
    active_spot = ParkingSpot.query.get(active.spot_id) if active else None
    active_lot = ParkingLot.query.get(active_spot.lot_id) if active_spot else None
    estimated_cost = 0
    elapsed_minutes = 0
    if active and active_lot:
        elapsed_seconds = max(0, (now_ist() - active.parking_timestamp).total_seconds())
        elapsed_minutes = int(elapsed_seconds // 60)
        estimated_cost = round((elapsed_seconds / 3600.0) * float(active_lot.price), 2)
    total_reservations = Reservation.query.filter_by(user_id=current_user.id).count()
    completed = (
        Reservation.query.filter_by(user_id=current_user.id)
        .filter(Reservation.leaving_timestamp.isnot(None))
        .count()
    )

    return render_template(
        "user/dashboard.html",
        active=active,
        active_spot=active_spot,
        active_lot=active_lot,
        estimated_cost=estimated_cost,
        elapsed_minutes=elapsed_minutes,
        total_reservations=total_reservations,
        completed=completed,
    )


@user_bp.get("/stats.json")
@login_required
@role_required("user")
def stats_json():
    active = 1 if _active_reservation_for_user(current_user.id) else 0
    total = Reservation.query.filter_by(user_id=current_user.id).count()
    completed = (
        Reservation.query.filter_by(user_id=current_user.id)
        .filter(Reservation.leaving_timestamp.isnot(None))
        .count()
    )
    return jsonify({"active": active, "total": total, "completed": completed})


@user_bp.get("/lots")
@login_required
@role_required("user")
def lots():
    lots = ParkingLot.query.order_by(ParkingLot.id.desc()).all()
    availability = {}
    for lot in lots:
        available = ParkingSpot.query.filter_by(lot_id=lot.id, status="Available").count()
        availability[lot.id] = available
    active = _active_reservation_for_user(current_user.id)
    return render_template("user/lots.html", lots=lots, availability=availability, active=active)


@user_bp.post("/book/<int:lot_id>")
@login_required
@role_required("user")
def book(lot_id: int):
    vehicle_number = (request.form.get("vehicle_number") or "").strip().upper()
    if not vehicle_number:
        flash("Please enter your vehicle number before booking.", "danger")
        return redirect(url_for("user.lots"))
    if len(vehicle_number) > 30:
        flash("Vehicle number must be 30 characters or less.", "danger")
        return redirect(url_for("user.lots"))

    if _active_reservation_for_user(current_user.id):
        flash("You already have an active parking session. Release it before booking again.", "warning")
        return redirect(url_for("user.lots"))

    lot = ParkingLot.query.get_or_404(lot_id)
    spot = (
        ParkingSpot.query.filter_by(lot_id=lot.id, status="Available")
        .order_by(ParkingSpot.id.asc())
        .first()
    )
    if not spot:
        flash("No available spots in this lot.", "danger")
        return redirect(url_for("user.lots"))

    spot.status = "Occupied"
    reservation = Reservation(spot_id=spot.id, user_id=current_user.id, vehicle_number=vehicle_number)
    db.session.add(reservation)
    db.session.commit()

    flash(f"Spot #{spot.id} booked successfully at {lot.prime_location_name}.", "success")
    return redirect(url_for("user.dashboard"))


@user_bp.post("/release/<int:reservation_id>")
@login_required
@role_required("user")
def release(reservation_id: int):
    reservation = Reservation.query.get_or_404(reservation_id)
    if reservation.user_id != current_user.id:
        flash("Not allowed.", "danger")
        return redirect(url_for("user.dashboard"))
    if reservation.leaving_timestamp is not None:
        flash("This reservation is already closed.", "info")
        return redirect(url_for("user.history"))

    spot = ParkingSpot.query.get(reservation.spot_id)
    lot = ParkingLot.query.get(spot.lot_id) if spot else None
    now = now_ist()

    reservation.leaving_timestamp = now
    if lot:
        duration_seconds = max(0, (now - reservation.parking_timestamp).total_seconds())
        hours = duration_seconds / 3600.0
        reservation.cost = round(hours * float(lot.price), 2)
    else:
        reservation.cost = 0.0

    if spot:
        spot.status = "Available"

    db.session.commit()
    flash("Spot released. Thank you!", "success")
    return redirect(url_for("user.history"))


@user_bp.get("/history")
@login_required
@role_required("user")
def history():
    reservations = (
        Reservation.query.filter_by(user_id=current_user.id)
        .order_by(Reservation.parking_timestamp.desc())
        .all()
    )
    lots = {l.id: l for l in ParkingLot.query.all()}
    spots = {s.id: s for s in ParkingSpot.query.all()}
    return render_template("user/history.html", reservations=reservations, lots=lots, spots=spots)
