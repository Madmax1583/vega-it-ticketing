"""Local Streamlit launcher for Vega Ticketing.

This application uses only the isolated local SQLite database:
data/vega_ticketing_dev.db

It does not connect to Supabase or modify the live application.
"""

from datetime import date, datetime

import pandas as pd
import streamlit as st

from db.local_database import LocalDatabase

st.set_page_config(
    page_title="Vega Ticketing - Local",
    page_icon="🎫",
    layout="wide",
)

DATABASE = LocalDatabase("data/vega_ticketing_dev.db")
DATABASE.initialize("migrations/d1_schema.sql")

STATUS_OPTIONS = [
    "Open",
    "In Progress",
    "On Hold - User Busy",
    "Resolved",
]

CATEGORY_OPTIONS = [
    "CCTVCamera",
    "LaptopHardware",
    "EmailOutlook",
    "Printer",
    "SAP",
    "Network",
    "ServerUPS",
    "AVSupport",
    "AccessControl",
    "Telephony",
    "SoftwareSupport",
    "InstallationSetup",
    "Other",
]

TECHNICIANS = [
    "Satish",
    "Priyanshu",
    "Amit",
    "Ranjan",
    "Manish",
]

SERVERS = [
    "HRI",
    "Vega",
    "Sery",
    "Rise",
]


def ticket_to_dataframe(tickets):
    columns = [
        "id",
        "date",
        "username",
        "department",
        "complaint",
        "location",
        "attendedby",
        "status",
        "category",
        "starttime",
        "closetime",
        "resolutiontime",
        "remarks",
    ]
    return pd.DataFrame(tickets, columns=columns)


def nas_to_dataframe(logs):
    columns = [
        "id",
        "date",
        "servername",
        "status",
        "storageused",
        "remarks",
        "method",
        "duration",
    ]
    return pd.DataFrame(logs, columns=columns)


st.title("Vega Ticketing — Local Development")
st.caption(
    "This is an isolated local environment. "
    "It uses data/vega_ticketing_dev.db and does not connect to Supabase."
)

menu = st.sidebar.radio(
    "Navigation",
    [
        "Create Ticket",
        "Ticket Queue",
        "Update Ticket",
        "NAS Backup Log",
        "NAS Records",
    ],
)

if menu == "Create Ticket":
    st.subheader("Create Local Ticket")

    with st.form("create_ticket_form"):
        col1, col2 = st.columns(2)

        ticket_date = col1.date_input("Ticket Date", value=date.today())
        username = col2.text_input("User Name")

        col3, col4 = st.columns(2)
        department = col3.text_input("Department")
        location = col4.selectbox(
            "Location",
            [
                "Sector - 136 Vega",
                "Knitpro 28-29",
                "Sector - 155 Vega",
                "Knitpro - Jaipur",
            ],
        )

        complaint = st.text_area("Complaint / Issue")

        col5, col6 = st.columns(2)
        attendedby = col5.selectbox("Assigned Technician", TECHNICIANS)
        category = col6.selectbox("Category", CATEGORY_OPTIONS)

        col7, col8 = st.columns(2)
        status = col7.selectbox("Status", STATUS_OPTIONS)
        start_time = col8.time_input("Start Time")

        remarks = st.text_area("Remarks")

        submitted = st.form_submit_button("Create Ticket", use_container_width=True)

    if submitted:
        if not username.strip() or not complaint.strip():
            st.error("User Name and Complaint are required.")
        else:
            ticket_id = DATABASE.create_ticket(
                {
                    "date": ticket_date.strftime("%Y-%m-%d"),
                    "username": username.strip(),
                    "department": department.strip(),
                    "complaint": complaint.strip(),
                    "location": location,
                    "attendedby": attendedby,
                    "status": status,
                    "category": category,
                    "starttime": f"{ticket_date.strftime('%Y-%m-%d')} {start_time.strftime('%H:%M:%S')}",
                    "closetime": None,
                    "resolutiontime": 0,
                    "remarks": remarks.strip(),
                }
            )
            st.success(f"Local ticket created with ID {ticket_id}.")
            st.rerun()

elif menu == "Ticket Queue":
    st.subheader("Local Ticket Queue")

    tickets = DATABASE.list_tickets()
    df = ticket_to_dataframe(tickets)

    col1, col2, col3 = st.columns(3)
    status_filter = col1.selectbox("Status", ["All"] + STATUS_OPTIONS)
    location_filter = col2.selectbox(
        "Location",
        [
            "All",
            "Sector - 136 Vega",
            "Knitpro 28-29",
            "Sector - 155 Vega",
            "Knitpro - Jaipur",
        ],
    )
    technician_filter = col3.selectbox(
        "Technician",
        ["All"] + TECHNICIANS,
    )

    if status_filter != "All":
        df = df[df["status"] == status_filter]

    if location_filter != "All":
        df = df[df["location"] == location_filter]

    if technician_filter != "All":
        df = df[df["attendedby"] == technician_filter]

    st.dataframe(df, use_container_width=True, hide_index=True)

elif menu == "Update Ticket":
    st.subheader("Update Local Ticket")

    tickets = DATABASE.list_tickets()

    if not tickets:
        st.info("No local tickets available. Create one first.")
    else:
        ticket_options = {
            f"#{ticket['id']} — {ticket['username']} — {ticket['complaint'][:50]}": ticket["id"]
            for ticket in tickets
        }

        selected = st.selectbox("Select Ticket", list(ticket_options.keys()))
        ticket_id = ticket_options[selected]
        ticket = DATABASE.get_ticket(ticket_id)

        with st.form("update_ticket_form"):
            col1, col2 = st.columns(2)

            new_status = col1.selectbox(
                "Status",
                STATUS_OPTIONS,
                index=STATUS_OPTIONS.index(ticket["status"])
                if ticket["status"] in STATUS_OPTIONS
                else 0,
            )

            new_technician = col2.selectbox(
                "Technician",
                TECHNICIANS,
                index=TECHNICIANS.index(ticket["attendedby"])
                if ticket["attendedby"] in TECHNICIANS
                else 0,
            )

            new_resolution = st.number_input(
                "Resolution Time (minutes)",
                min_value=0,
                value=int(ticket["resolutiontime"] or 0),
            )

            new_remarks = st.text_area(
                "Remarks",
                value=ticket["remarks"] or "",
            )

            submitted = st.form_submit_button(
                "Save Changes",
                use_container_width=True,
            )

        if submitted:
            payload = {
                "status": new_status,
                "attendedby": new_technician,
                "resolutiontime": int(new_resolution),
                "remarks": new_remarks.strip(),
            }

            if new_status == "Resolved" and not ticket["closetime"]:
                payload["closetime"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            DATABASE.update_ticket(ticket_id, payload)
            st.success(f"Ticket #{ticket_id} updated.")
            st.rerun()

elif menu == "NAS Backup Log":
    st.subheader("Create Local NAS Backup Log")

    with st.form("nas_log_form"):
        col1, col2 = st.columns(2)

        log_date = col1.date_input("Backup Date", value=date.today())
        servername = col2.selectbox("Server", SERVERS)

        col3, col4 = st.columns(2)
        backup_status = col3.selectbox("Backup Status", ["Success", "Failed"])
        storage_used = col4.number_input(
            "Storage Used (GB)",
            min_value=0.0,
            value=0.0,
            step=0.0001,
        )

        remarks = st.text_area("Remarks")

        submitted = st.form_submit_button("Save NAS Log", use_container_width=True)

    if submitted:
        log_id = DATABASE.save_nas_log(
            {
                "date": log_date.strftime("%Y-%m-%d"),
                "servername": servername,
                "status": backup_status,
                "storageused": float(storage_used),
                "remarks": remarks.strip(),
            }
        )
        st.success(f"NAS backup log created with ID {log_id}.")
        st.rerun()

elif menu == "NAS Records":
    st.subheader("Local NAS Backup Records")

    logs = DATABASE.list_nas_logs()
    df = nas_to_dataframe(logs)

    server_filter = st.selectbox("Server", ["All"] + SERVERS)

    if server_filter != "All":
        df = df[df["servername"] == server_filter]

    st.dataframe(df, use_container_width=True, hide_index=True)