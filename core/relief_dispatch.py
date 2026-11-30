"""
State/City Disaster Relief Force Directory & SOS Email Dispatch Engine
======================================================================
Maps every Indian State & Union Territory to its respective State Disaster
Management Authority (SDMA) / State Emergency Operations Center (SEOC) and
NDRF control room, formats structured SOS dispatch payloads, generates
one-click mailto: links, supports optional direct SMTP email dispatch, and
persists the SOS rescue queue to JSON.
"""

from email.message import EmailMessage
import json
import os
import smtplib
from typing import Any, Dict, List, Optional, Tuple
import urllib.parse

NDMA_CONTROL_EMAIL = "controlroom@ndma.gov.in"
NDRF_HQ_EMAIL = "hq.ndrf@nic.in"

STATE_RELIEF_AUTHORITIES: Dict[str, Dict[str, str]] = {
    "Andaman & Nicobar": {"agency": "A&N Directorate of Disaster Management", "email": "ddm-andaman@nic.in", "ndrf": "NDRF 03 Bn (Kolkata / Port Blair Det.)", "helpline": "1070"},
    "Andhra Pradesh": {"agency": "APSDMA (Andhra Pradesh State Disaster Management Authority)", "email": "seoc-apsdma@ap.gov.in", "ndrf": "NDRF 10 Bn (Guntur / Vijayawada)", "helpline": "1070"},
    "Arunachal Pradesh": {"agency": "Arunachal Pradesh SDMA", "email": "seoc.itanagar@gov.in", "ndrf": "NDRF 12 Bn (Itanagar)", "helpline": "1070"},
    "Assam": {"agency": "ASDMA (Assam State Disaster Management Authority)", "email": "asdma.seoc@assam.gov.in", "ndrf": "NDRF 01 Bn (Guwahati)", "helpline": "1079"},
    "Bihar": {"agency": "BSDMA (Bihar State Disaster Management Authority)", "email": "seoc.disaster@bihar.gov.in", "ndrf": "NDRF 09 Bn (Bihta, Patna)", "helpline": "1070"},
    "Chhattisgarh": {"agency": "CGSDMA (Chhattisgarh Revenue & Disaster Management)", "email": "relief.cg@gov.in", "ndrf": "NDRF 03 Bn (Cuttack / Raipur Det.)", "helpline": "1070"},
    "Delhi NCR": {"agency": "DDMA (Delhi Disaster Management Authority)", "email": "ddma.delhi@nic.in", "ndrf": "NDRF 08 Bn (Ghaziabad / NCR)", "helpline": "1077"},
    "Goa": {"agency": "Goa SDMA & Collectorate Control Room", "email": "seoc.goa@gov.in", "ndrf": "NDRF 05 Bn (Pune / Goa Det.)", "helpline": "1077"},
    "Gujarat": {"agency": "GSDMA (Gujarat State Disaster Management Authority)", "email": "seoc-guj@gujarat.gov.in", "ndrf": "NDRF 06 Bn (Vadodara)", "helpline": "1070"},
    "Haryana": {"agency": "HSDMA (Haryana Revenue & Disaster Management)", "email": "seoc.haryana@gov.in", "ndrf": "NDRF 08 Bn (NCR / Haryana)", "helpline": "1070"},
    "Himachal Pradesh": {"agency": "HPSDMA (Himachal Pradesh SDMA)", "email": "seoc-hp@nic.in", "ndrf": "NDRF 14 Bn (Nurpur, HP)", "helpline": "1077"},
    "Jammu & Kashmir": {"agency": "JKSDMA (J&K Disaster Management Authority)", "email": "seoc.jksdma@jk.gov.in", "ndrf": "NDRF 13 Bn (Ludhiana / J&K Det.)", "helpline": "112"},
    "Jharkhand": {"agency": "JSDMA (Jharkhand Disaster Management Dept.)", "email": "seoc.jharkhand@gov.in", "ndrf": "NDRF 09 Bn (Ranchi Det.)", "helpline": "1070"},
    "Karnataka": {"agency": "KSDMA (Karnataka State Natural Disaster Monitoring Centre)", "email": "seoc.ksdma@karnataka.gov.in", "ndrf": "NDRF 10 Bn (Bengaluru Det.)", "helpline": "112"},
    "Kerala": {"agency": "KSDMA (Kerala State Disaster Management Authority)", "email": "seoc.ksdma@kerala.gov.in", "ndrf": "NDRF 04 Bn (Arakkonam / Thrissur Det.)", "helpline": "1077"},
    "Ladakh": {"agency": "UT Ladakh Disaster Management Authority", "email": "ddma.leh@ladakh.gov.in", "ndrf": "NDRF 13 Bn / ITBP Mountain Rescue", "helpline": "112"},
    "Lakshadweep": {"agency": "Lakshadweep Disaster Management Authority", "email": "ldma.kavaratti@nic.in", "ndrf": "Indian Coast Guard & NDRF 04 Bn", "helpline": "1077"},
    "Madhya Pradesh": {"agency": "MPSDMA (Madhya Pradesh SDMA)", "email": "seoc.mp@mp.gov.in", "ndrf": "NDRF 11 Bn (Bhopal Det.)", "helpline": "1079"},
    "Maharashtra": {"agency": "Maharashtra SDMA & Mantralaya Control Room", "email": "seoc.maharashtra@gov.in", "ndrf": "NDRF 05 Bn (Pune / Mumbai)", "helpline": "1077"},
    "Manipur": {"agency": "Manipur Relief & Disaster Management", "email": "seoc.manipur@gov.in", "ndrf": "NDRF 12 Bn (Imphal Det.)", "helpline": "1070"},
    "Meghalaya": {"agency": "MSDMA (Meghalaya State Disaster Management Authority)", "email": "msdma.shillong@gov.in", "ndrf": "NDRF 01 Bn (Shillong Det.)", "helpline": "1070"},
    "Odisha": {"agency": "OSDMA (Odisha State Disaster Management Authority)", "email": "seoc.osdma@odisha.gov.in", "ndrf": "NDRF 03 Bn (Mundali, Cuttack)", "helpline": "1070"},
    "Puducherry": {"agency": "Puducherry Disaster Management Authority", "email": "seoc.py@gov.in", "ndrf": "NDRF 04 Bn (Arakkonam)", "helpline": "1070"},
    "Punjab": {"agency": "Punjab Revenue & Disaster Management", "email": "seoc.punjab@gov.in", "ndrf": "NDRF 07 Bn (Bathinda)", "helpline": "112"},
    "Rajasthan": {"agency": "RSDMA (Rajasthan Disaster Management & Relief)", "email": "seoc.rajasthan@gov.in", "ndrf": "NDRF 06 Bn (Ajmer Det.)", "helpline": "1070"},
    "Sikkim": {"agency": "SSDMA (Sikkim State Disaster Management Authority)", "email": "seoc.sikkim@gov.in", "ndrf": "NDRF 02 Bn (Siliguri / Gangtok Det.)", "helpline": "1070"},
    "Tamil Nadu": {"agency": "TNSDMA (Tamil Nadu State Disaster Management Authority)", "email": "seoc.tnsdma@tn.gov.in", "ndrf": "NDRF 04 Bn (Arakkonam)", "helpline": "1070"},
    "Telangana": {"agency": "Telangana Disaster Management & Fire Services", "email": "seoc.telangana@gov.in", "ndrf": "NDRF 10 Bn (Hyderabad Det.)", "helpline": "1070"},
    "Tripura": {"agency": "TSDMA (Tripura State Disaster Management Authority)", "email": "seoc.tripura@gov.in", "ndrf": "NDRF 01 Bn (Agartala Det.)", "helpline": "1070"},
    "Uttar Pradesh": {"agency": "UPSDMA (Uttar Pradesh Relief Commissioner Office)", "email": "rahat.up@nic.in", "ndrf": "NDRF 11 Bn (Varanasi / Lucknow)", "helpline": "1070"},
    "Uttarakhand": {"agency": "USDMA (Uttarakhand State Disaster Management Authority)", "email": "seoc.usdma@uk.gov.in", "ndrf": "NDRF 15 Bn (Gadarpur, UK)", "helpline": "1070"},
    "West Bengal": {"agency": "WBSDMA (West Bengal Disaster Management & Civil Defence)", "email": "seoc.wbdm@wb.gov.in", "ndrf": "NDRF 02 Bn (Haringhata, WB)", "helpline": "1070"},
}


def get_relief_authority(state: str) -> Dict[str, str]:
    """Returns the SDMA/SEOC and NDRF battalion details for a given state."""
    return STATE_RELIEF_AUTHORITIES.get(
        state,
        {
            "agency": f"{state} State Disaster Management Authority (SDMA)",
            "email": NDMA_CONTROL_EMAIL,
            "ndrf": "NDRF National HQ Response Desk",
            "helpline": "112",
        },
    )


def build_sos_dispatch_email(
    ticket: Dict[str, Any],
    zone: Optional[Dict[str, Any]] = None,
) -> Dict[str, str]:
    """
    Constructs a structured emergency dispatch email (to, cc, subject, body,
    and one-click mailto: URL) addressed to the respective state/city relief force.
    """
    state = ticket.get("state") or (zone.get("state") if zone else "India")
    auth = get_relief_authority(state)
    city_or_zone = ticket.get("zone_name") or (zone.get("name") if zone else "Unspecified Zone")
    district = ticket.get("district") or (zone.get("district") if zone else "")

    subject = (
        f"[URGENT SOS DISPATCH - {ticket.get('id', 'SOS')}] "
        f"{ticket.get('disaster_type', 'Disaster')} | {city_or_zone}, {state} "
        f"({ticket.get('people', 1)} Stranded)"
    )

    coords_line = ""
    shelter_line = ""
    if zone:
        coords_line = f"GPS Coordinates : {zone.get('lat')}, {zone.get('lon')}\n"
        shelter_line = (
            f"Nearest Shelter : {zone.get('shelter_near')} "
            f"({zone.get('shelter_free', 0):,} free beds)\n"
            f"Live 24h Rain   : {zone.get('forecast_24h_mm', 0.0)} mm "
            f"({zone.get('rain_alert_level', 'Monitored')})\n"
        )

    body = (
        f"EMERGENCY SOS DISPATCH — SAFEHAVEN NATIONAL PORTAL\n"
        f"===================================================\n"
        f"Ticket ID       : {ticket.get('id', 'N/A')}\n"
        f"Timestamp       : {ticket.get('created_at', ticket.get('time', 'Now'))}\n"
        f"Target Authority: {auth['agency']}\n"
        f"Assigned NDRF   : {auth['ndrf']}\n\n"
        f"LOCATION & DISASTER DETAILS\n"
        f"---------------------------\n"
        f"State / UT      : {state}\n"
        f"District / Zone : {district} — {city_or_zone}\n"
        f"{coords_line}"
        f"Landmark/Address: {ticket.get('landmark', ticket.get('location', ''))}\n"
        f"Disaster Threat : {ticket.get('disaster_type', 'Emergency')}\n"
        f"{shelter_line}\n"
        f"STRANDED CITIZENS & REQUIREMENTS\n"
        f"--------------------------------\n"
        f"Caller / Head   : {ticket.get('caller_name', 'Citizen Reporter')}\n"
        f"Contact Phone   : {ticket.get('phone', 'N/A')}\n"
        f"People Stranded : {ticket.get('people', 1)}\n"
        f"Urgent Needs    : {ticket.get('need', 'Immediate rescue')}\n\n"
        f"Please acknowledge and dispatch nearest SDRF/NDRF unit immediately.\n"
        f"Toll-Free Helpline Reference: {auth['helpline']} / 112\n"
    )

    query = urllib.parse.urlencode(
        {"cc": NDRF_HQ_EMAIL, "subject": subject, "body": body},
        quote_via=urllib.parse.quote,
    )
    mailto_url = f"mailto:{auth['email']}?{query}"

    return {
        "to": auth["email"],
        "cc": NDRF_HQ_EMAIL,
        "agency": auth["agency"],
        "ndrf": auth["ndrf"],
        "helpline": auth["helpline"],
        "subject": subject,
        "body": body,
        "mailto_url": mailto_url,
    }


def send_smtp_dispatch(
    to_email: str,
    subject: str,
    body: str,
    smtp_host: str,
    smtp_port: int,
    smtp_user: str,
    smtp_password: str,
    cc_email: Optional[str] = None,
) -> Tuple[bool, str]:
    """
    Sends an SOS dispatch email directly via SMTP STARTTLS/SSL.
    Returns (success, status_message).
    """
    if not all([to_email, smtp_host, smtp_user, smtp_password]):
        return False, "Missing SMTP server or credential fields."

    msg = EmailMessage()
    msg["From"] = smtp_user
    msg["To"] = to_email
    if cc_email:
        msg["Cc"] = cc_email
    msg["Subject"] = subject
    msg.set_content(body)

    try:
        if int(smtp_port) == 465:
            with smtplib.SMTP_SSL(smtp_host, int(smtp_port), timeout=10) as server:
                server.login(smtp_user, smtp_password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(smtp_host, int(smtp_port), timeout=10) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                server.send_message(msg)
        return True, f"Email successfully dispatched to {to_email}."
    except Exception as exc:
        return False, f"SMTP dispatch failed: {exc}"


def load_sos_queue(filepath: str, default_items: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    """Loads persisted SOS tickets from JSON file, falling back to default_items."""
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return data
        except (OSError, ValueError):
            pass
    return list(default_items or [])


def save_sos_queue(filepath: str, queue: List[Dict[str, Any]]) -> None:
    """Persists the SOS rescue queue to JSON."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(queue, f, indent=2, ensure_ascii=False)
