from datetime import datetime, timedelta
from typing import Dict, List, Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Project MedSupply - Predictive Healthcare Supply Chain API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class InventoryItem(BaseModel):
    facility_id: str
    facility_name: str
    region: str
    medicine_id: str
    medicine_name: str
    category: str
    current_stock: int
    daily_consumption: float
    expiry_date: str  # YYYY-MM-DD
    lead_time_days: int
    unit_cost: float


# Simulated multi-facility healthcare dataset (including the exact challenge scenario)
INVENTORY_DB: List[InventoryItem] = [
    InventoryItem(
        facility_id="FAC-A",
        facility_name="Facility A (Metro General)",
        region="North Zone",
        medicine_id="MED-X",
        medicine_name="Medicine X (Insulin Glargine)",
        category="Endocrinology",
        current_stock=100,
        daily_consumption=20.0,  # Runs out in 5 days
        expiry_date=(datetime.now() + timedelta(days=120)).strftime("%Y-%m-%d"),
        lead_time_days=7,
        unit_cost=45.0,
    ),
    InventoryItem(
        facility_id="FAC-B",
        facility_name="Facility B (District Medical)",
        region="North Zone",
        medicine_id="MED-X",
        medicine_name="Medicine X (Insulin Glargine)",
        category="Endocrinology",
        current_stock=500,
        daily_consumption=10.0,  # 50 days of cover (Surplus)
        expiry_date=(datetime.now() + timedelta(days=95)).strftime("%Y-%m-%d"),
        lead_time_days=7,
        unit_cost=45.0,
    ),
    InventoryItem(
        facility_id="FAC-C",
        facility_name="Facility C (Rural Clinic)",
        region="East Zone",
        medicine_id="MED-Y",
        medicine_name="Medicine Y (Ceftriaxone 1g)",
        category="Antibiotics",
        current_stock=80,
        daily_consumption=20.0,  # Runs out in 4 days
        expiry_date=(datetime.now() + timedelta(days=60)).strftime("%Y-%m-%d"),
        lead_time_days=6,
        unit_cost=12.5,
    ),
    InventoryItem(
        facility_id="FAC-A",
        facility_name="Facility A (Metro General)",
        region="North Zone",
        medicine_id="MED-Y",
        medicine_name="Medicine Y (Ceftriaxone 1g)",
        category="Antibiotics",
        current_stock=420,
        daily_consumption=15.0,  # 28 days of cover (Surplus)
        expiry_date=(datetime.now() + timedelta(days=35)).strftime("%Y-%m-%d"),
        lead_time_days=5,
        unit_cost=12.5,
    ),
    InventoryItem(
        facility_id="FAC-B",
        facility_name="Facility B (District Medical)",
        region="North Zone",
        medicine_id="MED-Z",
        medicine_name="Medicine Z (Epinephrine Auto-Injector)",
        category="Emergency",
        current_stock=20,
        daily_consumption=5.0,  # Runs out in 4 days
        expiry_date=(datetime.now() + timedelta(days=180)).strftime("%Y-%m-%d"),
        lead_time_days=8,
        unit_cost=85.0,
    ),
    InventoryItem(
        facility_id="FAC-C",
        facility_name="Facility C (Rural Clinic)",
        region="East Zone",
        medicine_id="MED-Z",
        medicine_name="Medicine Z (Epinephrine Auto-Injector)",
        category="Emergency",
        current_stock=120,
        daily_consumption=2.0,  # 60 days of cover (Surplus)
        expiry_date=(datetime.now() + timedelta(days=40)).strftime("%Y-%m-%d"),
        lead_time_days=8,
        unit_cost=85.0,
    ),
]


def analyze_supply_chain():
    today = datetime.now()
    predictions = []
    shortages = []
    surpluses = []
    expiring_soon = []

    for item in INVENTORY_DB:
        days_until_stockout = (
            round(item.current_stock / item.daily_consumption, 1)
            if item.daily_consumption > 0
            else 999
        )
        exp_dt = datetime.strptime(item.expiry_date, "%Y-%m-%d")
        days_to_expiry = (exp_dt - today).days

        # Risk classification
        if days_until_stockout <= 5:
            status = "CRITICAL_SHORTAGE"
        elif days_until_stockout <= item.lead_time_days + 3:
            status = "WARNING"
        elif days_until_stockout >= 25:
            status = "SURPLUS"
        else:
            status = "HEALTHY"

        # Expiry wastage check (more stock than can be consumed before expiry)
        max_consumable_before_expiry = item.daily_consumption * max(days_to_expiry, 0)
        at_risk_expiry_units = max(0, int(item.current_stock - max_consumable_before_expiry))

        record = {
            **item.model_dump(),
            "days_until_stockout": days_until_stockout,
            "days_to_expiry": days_to_expiry,
            "status": status,
            "at_risk_expiry_units": at_risk_expiry_units,
        }
        predictions.append(record)

        if status in ("CRITICAL_SHORTAGE", "WARNING"):
            shortages.append(record)
        elif status == "SURPLUS":
            surpluses.append(record)

        if days_to_expiry <= 45 or at_risk_expiry_units > 0:
            expiring_soon.append(record)

    # Smart Resource Redistribution Engine
    redistributions = []
    procurement_orders = []
    ai_insights = []

    for short in shortages:
        # Target 14 days of safety buffer stock
        target_stock = int(short["daily_consumption"] * 14)
        deficit_units = max(0, target_stock - short["current_stock"])

        # Find matching surplus facilities for the same medicine
        matching_surplus = [
            s for s in surpluses if s["medicine_id"] == short["medicine_id"]
        ]

        fulfilled_by_transfer = 0
        for donor in matching_surplus:
            donor_safe_reserve = int(donor["daily_consumption"] * 14)
            available_to_give = max(0, donor["current_stock"] - donor_safe_reserve)

            if available_to_give > 0 and deficit_units > 0:
                transfer_qty = min(deficit_units, available_to_give)
                fulfilled_by_transfer += transfer_qty
                deficit_units -= transfer_qty

                urgency = (
                    "IMMEDIATE (24h)"
                    if short["days_until_stockout"] <= 4
                    else "HIGH (48h)"
                )
                redistributions.append(
                    {
                        "id": f"TRF-{short['medicine_id']}-{donor['facility_id']}-{short['facility_id']}",
                        "medicine_id": short["medicine_id"],
                        "medicine_name": short["medicine_name"],
                        "from_facility": donor["facility_name"],
                        "to_facility": short["facility_name"],
                        "transfer_units": transfer_qty,
                        "urgency": urgency,
                        "donor_post_transfer_days": round(
                            (donor["current_stock"] - transfer_qty)
                            / donor["daily_consumption"],
                            1,
                        ),
                        "recipient_post_transfer_days": round(
                            (short["current_stock"] + transfer_qty)
                            / short["daily_consumption"],
                            1,
                        ),
                    }
                )

                ai_insights.append(
                    {
                        "severity": "HIGH",
                        "title": f"Prevent Stockout of {short['medicine_name']} at {short['facility_name']}",
                        "explanation": (
                            f"{short['facility_name']} will deplete {short['medicine_name']} in "
                            f"{short['days_until_stockout']} days ({short['current_stock']} units at "
                            f"{short['daily_consumption']}/day). {donor['facility_name']} holds a "
                            f"{donor['days_until_stockout']}-day surplus ({donor['current_stock']} units). "
                            f"Transferring {transfer_qty} units extends {short['facility_name']}'s runway "
                            f"to {round((short['current_stock'] + transfer_qty) / short['daily_consumption'], 1)} days "
                            f"while reducing expiry risk at {donor['facility_name']}."
                        ),
                    }
                )

        # Intelligent Procurement Planning for remaining deficit or supplier lead-time buffer
        reorder_qty = int(
            (short["daily_consumption"] * (short["lead_time_days"] + 14))
            - (short["current_stock"] + fulfilled_by_transfer)
        )
        if reorder_qty > 0:
            procurement_orders.append(
                {
                    "po_id": f"PO-{short['facility_id']}-{short['medicine_id']}",
                    "facility_name": short["facility_name"],
                    "medicine_name": short["medicine_name"],
                    "recommended_order_units": reorder_qty,
                    "estimated_cost": round(reorder_qty * short["unit_cost"], 2),
                    "supplier_lead_time_days": short["lead_time_days"],
                    "reason": f"Cover {short['lead_time_days']}-day supplier lead time + 14-day safety buffer",
                }
            )

    return {
        "kpis": {
            "total_facilities": len({i.facility_id for i in INVENTORY_DB}),
            "critical_shortages": len(
                [s for s in shortages if s["status"] == "CRITICAL_SHORTAGE"]
            ),
            "active_transfers": len(redistributions),
            "expiry_alerts": len(expiring_soon),
        },
        "inventory": predictions,
        "redistributions": redistributions,
        "procurement": procurement_orders,
        "expiry_risks": expiring_soon,
        "ai_insights": ai_insights,
    }


@app.get("/api/dashboard")
def get_dashboard():
    return analyze_supply_chain()


@app.post("/api/simulate")
def add_or_update_inventory(item: InventoryItem):
    for idx, existing in enumerate(INVENTORY_DB):
        if (
            existing.facility_id == item.facility_id
            and existing.medicine_id == item.medicine_id
        ):
            INVENTORY_DB[idx] = item
            return {"message": "Updated inventory record", "data": analyze_supply_chain()}
    INVENTORY_DB.append(item)
    return {"message": "Added inventory record", "data": analyze_supply_chain()}
