# backend/tasks.py
from datetime import datetime, timedelta
from backend.models import db, User, Reservation, ParkingLot, ParkingSpot
from backend.celery_app import make_celery
from backend.app import create_app
from backend.utils.email_utils import send_email
from backend.utils.timezone_utils import get_ist_now
import csv
import io
import os
import requests
from backend.config import BaseConfig

# ✅ Initialize Flask app and Celery properly
app = create_app()
celery = make_celery(app)

def send_google_chat_message(text):
    """Send a message to Google Chat via webhook."""
    webhook_url = os.getenv('GOOGLE_CHAT_WEBHOOK')
    if not webhook_url:
        print("⚠️ GOOGLE_CHAT_WEBHOOK not configured — skipping Google Chat notification")
        return False
    
    try:
        response = requests.post(
            webhook_url,
            json={'text': text},
            headers={'Content-Type': 'application/json'},
            timeout=10
        )
        if response.status_code == 200:
            print("✅ Google Chat message sent")
            return True
        else:
            print(f"❌ Google Chat failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Google Chat error: {e}")
        return False

@celery.task(name="tasks.send_daily_reminders")
def send_daily_reminders():
    """Send daily reminders to Google Chat for users inactive for 7 days."""
    week_ago = get_ist_now() - timedelta(days=7)

    # Get inactive users (haven't visited in 7 days)
    inactive_users = (
        db.session.query(User)
        .filter(
            User.is_admin == False,
            ~User.id.in_(
                db.session.query(Reservation.user_id).filter(
                    Reservation.parking_timestamp >= week_ago
                )
            ),
        )
        .all()
    )
    
    # Check for new parking lots created in the last day
    yesterday = get_ist_now() - timedelta(days=1)
    new_lots = ParkingLot.query.filter(
        ParkingLot.created_at >= yesterday
    ).all()
    
    # Build Google Chat message
    if len(inactive_users) > 0 or len(new_lots) > 0:
        message = "🚗 *Daily Parking Reminder*\n\n"
        
        # Add new parking lots section
        if len(new_lots) > 0:
            message += f"🆕 *{len(new_lots)} New Parking Lot(s) Available!*\n"
            for lot in new_lots:
                message += f"• {lot.prime_location_name} - {lot.number_of_spots} spots @ ₹{lot.price}/hr\n"
            message += "\n"
        
        # Add inactive users section
        if len(inactive_users) > 0:
            message += f"👥 *{len(inactive_users)} Inactive User(s)*\n"
            message += "The following users haven't visited in 7 days:\n\n"
            
            user_list = "\n".join([f"• {u.name} ({u.email})" for u in inactive_users[:15]])
            if len(inactive_users) > 15:
                user_list += f"\n... and {len(inactive_users) - 15} more"
            
            message += user_list + "\n\n"
            message += "💡 _Please book a parking spot if needed!_"
        
        # Send to Google Chat
        send_google_chat_message(message)
        print(f"📱 Google Chat reminder sent for {len(inactive_users)} users and {len(new_lots)} new lots")
        
        return f"Sent reminder to Google Chat: {len(inactive_users)} users, {len(new_lots)} new lots"
    else:
        print("✅ No inactive users or new lots - no reminder sent")
        return "No reminders needed"


@celery.task(name="tasks.generate_monthly_reports")
def generate_monthly_reports():
    """Generate monthly activity reports for all users."""
    users = User.query.filter_by(is_admin=False).all()

    for user in users:
        current_month = get_ist_now().replace(day=1)
        last_month = (current_month - timedelta(days=1)).replace(day=1)

        monthly_reservations = Reservation.query.filter(
            Reservation.user_id == user.id,
            Reservation.parking_timestamp >= last_month,
            Reservation.parking_timestamp < current_month,
        ).all()

        if monthly_reservations:
            report_html = generate_user_report_html(user, monthly_reservations)
            send_email(
                to=user.email,
                subject=f"Monthly Parking Report - {current_month.strftime('%B %Y')}",
                body=report_html
            )
            print(f"📄 Generated and sent report for {user.email}")

    return f"Generated and sent reports for {len(users)} users."


@celery.task(name="tasks.export_user_parking_history")
def export_user_parking_history(user_id):
    """Export user's parking history to a CSV file."""
    user = User.query.get(user_id)
    if not user:
        return "User not found."

    reservations = (
        db.session.query(Reservation, ParkingSpot, ParkingLot)
        .join(ParkingSpot, Reservation.spot_id == ParkingSpot.id)
        .join(ParkingLot, ParkingSpot.lot_id == ParkingLot.id)
        .filter(Reservation.user_id == user_id)
        .order_by(Reservation.parking_timestamp.desc())
        .all()
    )

    output = io.StringIO()
    writer = csv.writer(output)

    # Write header
    writer.writerow(
        [
            "Reservation ID",
            "Parking Lot",
            "Spot Number",
            "Vehicle Number",
            "Parking Time",
            "Leaving Time",
            "Duration (hours)",
            "Cost",
            "Status",
        ]
    )

    for res, spot, lot in reservations:
        duration = ""
        if res.leaving_timestamp and res.parking_timestamp:
            duration = round(
                (res.leaving_timestamp - res.parking_timestamp).total_seconds() / 3600, 2
            )

        writer.writerow(
            [
                res.id,
                lot.prime_location_name,
                spot.spot_number,
                res.vehicle_number,
                res.parking_timestamp.strftime("%Y-%m-%d %H:%M:%S")
                if res.parking_timestamp
                else "",
                res.leaving_timestamp.strftime("%Y-%m-%d %H:%M:%S")
                if res.leaving_timestamp
                else "",
                duration,
                res.parking_cost or "",
                "Active" if res.is_active else "Completed",
            ]
        )

    csv_content = output.getvalue()
    output.close()

    os.makedirs("exports", exist_ok=True)
    filename = f"parking_history_{user_id}_{get_ist_now().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join("exports", filename)
    with open(filepath, "w", newline="") as f:
        f.write(csv_content)

    print(f"💾 Exported history for {user.email} -> {filepath}")
    return filepath


def generate_user_report_html(user, reservations):
    """Generate HTML report for user."""
    total_cost = sum([r.parking_cost or 0 for r in reservations])
    total_hours = sum(
        [
            (r.leaving_timestamp - r.parking_timestamp).total_seconds() / 3600
            for r in reservations
            if r.leaving_timestamp and r.parking_timestamp
        ]
    )

    html = f"""
    <html>
    <head><title>Monthly Parking Report - {user.name}</title></head>
    <body>
        <h1>Monthly Parking Report</h1>
        <h2>User: {user.name}</h2>
        <p>Email: {user.email}</p>
        <ul>
            <li>Total Reservations: {len(reservations)}</li>
            <li>Total Hours Parked: {total_hours:.2f}</li>
            <li>Total Cost: ₹{total_cost:.2f}</li>
        </ul>
        <table border="1">
            <tr><th>Date</th><th>Location</th><th>Vehicle</th><th>Duration</th><th>Cost</th></tr>
    """
    for res in reservations:
        spot = ParkingSpot.query.get(res.spot_id)
        lot = ParkingLot.query.get(spot.lot_id)
        duration = ""
        if res.leaving_timestamp and res.parking_timestamp:
            duration = f"{(res.leaving_timestamp - res.parking_timestamp).total_seconds() / 3600:.2f} hrs"

        html += f"""
            <tr>
                <td>{res.parking_timestamp.strftime('%Y-%m-%d') if res.parking_timestamp else ''}</td>
                <td>{lot.prime_location_name}</td>
                <td>{res.vehicle_number}</td>
                <td>{duration}</td>
                <td>₹{res.parking_cost or 0:.2f}</td>
            </tr>
        """

    html += """
        </table>
    </body>
    </html>
    """
    return html
