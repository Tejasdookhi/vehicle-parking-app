from __future__ import annotations

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import login_required
from ..extensions import db
from ..models import ParkingLot, ParkingSpot, Reservation, User
from ..utils import role_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.get("/dashboard")
@login_required
@role_required("admin")
def dashboard():
    total_lots = ParkingLot.query.count()
    total_spots = ParkingSpot.query.count()
    occupied_spots = ParkingSpot.query.filter_by(status="Occupied").count()
    available_spots = total_spots - occupied_spots
    recent_reservations = Reservation.query.order_by(Reservation.parking_timestamp.desc()).limit(6).all()
    recent_users = {user.id: user for user in User.query.all()}
    recent_spots = {spot.id: spot for spot in ParkingSpot.query.all()}
    recent_lots = {lot.id: lot for lot in ParkingLot.query.all()}

    return render_template(
        "admin/dashboard.html",
        total_lots=total_lots,
        total_spots=total_spots,
        occupied_spots=occupied_spots,
        available_spots=available_spots,
        recent_reservations=recent_reservations,
        recent_users=recent_users,
        recent_spots=recent_spots,
        recent_lots=recent_lots,
    )


@admin_bp.get("/stats.json")
@login_required
@role_required("admin")
def stats_json():
    total_lots = ParkingLot.query.count()
    total_spots = ParkingSpot.query.count()
    occupied_spots = ParkingSpot.query.filter_by(status="Occupied").count()
    available_spots = total_spots - occupied_spots
    return jsonify(
        {
            "total_lots": total_lots,
            "total_spots": total_spots,
            "occupied_spots": occupied_spots,
            "available_spots": available_spots,
        }
    )


@admin_bp.get("/lots")
@login_required
@role_required("admin")
def lots():
    lots = ParkingLot.query.order_by(ParkingLot.id.desc()).all()
    spot_summary = {}
    for lot in lots:
        occupied = ParkingSpot.query.filter_by(lot_id=lot.id, status="Occupied").count()
        available = ParkingSpot.query.filter_by(lot_id=lot.id, status="Available").count()
        spot_summary[lot.id] = {"occupied": occupied, "available": available}

    return render_template("admin/lots.html", lots=lots, spot_summary=spot_summary)


@admin_bp.get("/lots/new")
@login_required
@role_required("admin")
def lot_new():
    return render_template("admin/lot_form.html", lot=None)


@admin_bp.post("/lots/new")
@login_required
@role_required("admin")
def lot_new_post():
    prime_location_name = (request.form.get("prime_location_name") or "").strip()
    address = (request.form.get("address") or "").strip()
    pin_code = (request.form.get("pin_code") or "").strip()
    price = request.form.get("price") or ""
    max_spots = request.form.get("max_spots") or ""

    try:
        price_val = float(price)
        max_spots_val = int(max_spots)
    except ValueError:
        flash("Price must be a number and max spots must be an integer.", "danger")
        return redirect(url_for("admin.lot_new"))

    if not prime_location_name or not address or not pin_code or price_val <= 0 or max_spots_val <= 0:
        flash("All fields are required, and values must be positive.", "danger")
        return redirect(url_for("admin.lot_new"))

    lot = ParkingLot(
        prime_location_name=prime_location_name,
        address=address,
        pin_code=pin_code,
        price=price_val,
        max_spots=max_spots_val,
    )
    db.session.add(lot)
    db.session.flush()

    for _ in range(max_spots_val):
        db.session.add(ParkingSpot(lot_id=lot.id, status="Available"))

    db.session.commit()
    flash("Parking lot created and spots generated.", "success")
    return redirect(url_for("admin.lots"))


@admin_bp.get("/lots/<int:lot_id>")
@login_required
@role_required("admin")
def lot_detail(lot_id: int):
    lot = ParkingLot.query.get_or_404(lot_id)
    spots = ParkingSpot.query.filter_by(lot_id=lot.id).order_by(ParkingSpot.id.asc()).all()

    active_reservations = (
        db.session.query(Reservation)
        .join(ParkingSpot, ParkingSpot.id == Reservation.spot_id)
        .filter(ParkingSpot.lot_id == lot.id)
        .filter(Reservation.leaving_timestamp.is_(None))
        .order_by(Reservation.parking_timestamp.desc())
        .all()
    )
    active_by_spot = {r.spot_id: r for r in active_reservations}
    users = {u.id: u for u in User.query.all()}

    occupied = sum(1 for s in spots if s.status == "Occupied")
    available = len(spots) - occupied

    return render_template(
        "admin/lot_detail.html",
        lot=lot,
        spots=spots,
        active_by_spot=active_by_spot,
        users=users,
        occupied=occupied,
        available=available,
    )


@admin_bp.get("/lots/<int:lot_id>/edit")
@login_required
@role_required("admin")
def lot_edit(lot_id: int):
    lot = ParkingLot.query.get_or_404(lot_id)
    return render_template("admin/lot_form.html", lot=lot)


@admin_bp.post("/lots/<int:lot_id>/edit")
@login_required
@role_required("admin")
def lot_edit_post(lot_id: int):
    lot = ParkingLot.query.get_or_404(lot_id)

    prime_location_name = (request.form.get("prime_location_name") or "").strip()
    address = (request.form.get("address") or "").strip()
    pin_code = (request.form.get("pin_code") or "").strip()
    price = request.form.get("price") or ""
    max_spots = request.form.get("max_spots") or ""

    try:
        price_val = float(price)
        max_spots_val = int(max_spots)
    except ValueError:
        flash("Price must be a number and max spots must be an integer.", "danger")
        return redirect(url_for("admin.lot_edit", lot_id=lot.id))

    if not prime_location_name or not address or not pin_code or price_val <= 0 or max_spots_val <= 0:
        flash("All fields are required, and values must be positive.", "danger")
        return redirect(url_for("admin.lot_edit", lot_id=lot.id))

    current_spots = ParkingSpot.query.filter_by(lot_id=lot.id).count()
    if max_spots_val < current_spots:
        flash("Reducing max spots is not supported (to keep history consistent).", "warning")
        return redirect(url_for("admin.lot_edit", lot_id=lot.id))

    lot.prime_location_name = prime_location_name
    lot.address = address
    lot.pin_code = pin_code
    lot.price = price_val
    lot.max_spots = max_spots_val

    if max_spots_val > current_spots:
        for _ in range(max_spots_val - current_spots):
            db.session.add(ParkingSpot(lot_id=lot.id, status="Available"))

    db.session.commit()
    flash("Parking lot updated.", "success")
    return redirect(url_for("admin.lot_detail", lot_id=lot.id))


@admin_bp.post("/lots/<int:lot_id>/delete")
@login_required
@role_required("admin")
def lot_delete(lot_id: int):
    lot = ParkingLot.query.get_or_404(lot_id)

    occupied_count = ParkingSpot.query.filter_by(lot_id=lot.id, status="Occupied").count()
    if occupied_count > 0:
        flash("Cannot delete: one or more spots are occupied.", "danger")
        return redirect(url_for("admin.lot_detail", lot_id=lot.id))

    db.session.delete(lot)
    db.session.commit()
    flash("Parking lot deleted.", "success")
    return redirect(url_for("admin.lots"))


@admin_bp.get("/users")
@login_required
@role_required("admin")
def users():
    users = User.query.order_by(User.id.asc()).all()
    return render_template("admin/users.html", users=users)
