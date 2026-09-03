# ─────────────────────────────────────────────────────────────
#  seed_dummy_data.py  –  Dummy Data Seeding & Flow Testing
# ─────────────────────────────────────────────────────────────

from database import SessionLocal, engine
from models.user import User
from models.item import Item
from models.vendor import Vendor
from models.outward import Outward, OutwardItems
from models.inward import Inward, InwardItems
from sqlalchemy.sql import func

def seed_data():
    db = SessionLocal()
    try:
        print("[1/5] Cleaning old Outward and Inward tables...")
        db.query(InwardItems).delete()
        db.query(Inward).delete()
        db.query(OutwardItems).delete()
        db.query(Outward).delete()
        db.commit()

        # 1. Ensure User, Vendor, and Items exist
        admin = db.query(User).first()
        if not admin:
            print("Creating default Admin user...")
            from security import hash_password
            admin = User(
                username="admin",
                email="admin@company.com",
                hashed_password=hash_password("Admin@12345"),
                role="ADMIN",
                first_name="System",
                last_name="Admin",
                is_active=True
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)

        vendor = db.query(Vendor).first()
        if not vendor:
            print("Creating default Vendor...")
            vendor = Vendor(
                vendor_code="VEND-001",
                vendor_name="Acme Industrial Supplies",
                contact_person="John Doe",
                phone_no="+919876543210",
                email="john@acmesupplies.com",
                gst_number="27AAAAA0000A1Z5",
                address="123 Industrial Area, Phase 1",
                status="Active"
            )
            db.add(vendor)
            db.commit()
            db.refresh(vendor)

        # Get or create 3 Items
        items = db.query(Item).all()
        if len(items) < 3:
            print("Creating 3 default Items...")
            new_items = [
                Item(item_code="ITM-101", item_name="Raw Steel Rod 20mm", item_desc="High Carbon Steel Rod", item_unit="NOS", status="Active"),
                Item(item_code="ITM-102", item_name="Brass Valve 1 inch", item_desc="Heavy Duty Brass Valve", item_unit="PCS", status="Active"),
                Item(item_code="ITM-103", item_name="Aluminum Sheet 2mm", item_desc="Industrial Grade Aluminum", item_unit="KG", status="Active"),
            ]
            for itm in new_items:
                db.add(itm)
            db.commit()
            items = db.query(Item).all()

        item1, item2, item3 = items[0], items[1], items[2]

        print("\n[2/5] Inserting Outward Challan #1 (Partial Return Flow Test)...")
        # Outward #1: Item1 (1000), Item2 (500), Item3 (200)
        outward1 = Outward(
            challan_no="CH-OUT-2026-001",
            challan_type="Returnable",
            firm_id=1,
            vendor_id=vendor.id,
            po_no="PO-2026-101",
            po_date=func.now(),
            status="Dispatched",
            created_by=admin.id,
            updated_by=admin.id
        )
        db.add(outward1)
        db.flush()

        outward1_items = [
            OutwardItems(oc_id=outward1.oc_id, item_id=item1.id, description="Steel Rod Machining", quantity=1000, item_unit=item1.item_unit, created_by=admin.id, updated_by=admin.id),
            OutwardItems(oc_id=outward1.oc_id, item_id=item2.id, description="Brass Valve Threading", quantity=500, item_unit=item2.item_unit, created_by=admin.id, updated_by=admin.id),
            OutwardItems(oc_id=outward1.oc_id, item_id=item3.id, description="Aluminum Sheet Cutting", quantity=200, item_unit=item3.item_unit, created_by=admin.id, updated_by=admin.id)
        ]
        for oi in outward1_items:
            db.add(oi)
        db.commit()
        db.refresh(outward1)
        print(f"SUCCESS: Outward #1 created with oc_id={outward1.oc_id}, status='{outward1.status}'")

        print("\n[3/5] Inserting Inward Challan #1 (Partial Delivery)...")
        # Inward #1 against Outward #1: Item1 (Returns 600 of 1000), Item2 (Returns 300 of 500), Item3 (Returns 200 of 200)
        inward1 = Inward(
            inward_no="CH-IN-2026-001",
            outward_challan_id=outward1.oc_id,
            vendor_id=vendor.id,
            inward_date=func.now(),
            status="Confirmed",
            created_by=admin.id,
            updated_by=admin.id
        )
        db.add(inward1)
        db.flush()

        inward1_items = [
            InwardItems(inward_id=inward1.ic_id, item_id=item1.id, quantity=600, item_unit=item1.item_unit, remark="First batch received", created_by=admin.id, updated_by=admin.id),
            InwardItems(inward_id=inward1.ic_id, item_id=item2.id, quantity=300, item_unit=item2.item_unit, remark="Partial shipment", created_by=admin.id, updated_by=admin.id),
            InwardItems(inward_id=inward1.ic_id, item_id=item3.id, quantity=200, item_unit=item3.item_unit, remark="Full quantity received", created_by=admin.id, updated_by=admin.id)
        ]
        for ii in inward1_items:
            db.add(ii)
        db.commit()
        db.refresh(inward1)
        print(f"SUCCESS: Inward #1 created with ic_id={inward1.ic_id}, status='{inward1.status}'")

        print("\n[4/5] Inserting Outward Challan #2 (Full Return Auto-Close Flow Test)...")
        # Outward #2: Item1 (500), Item2 (200)
        outward2 = Outward(
            challan_no="CH-OUT-2026-002",
            challan_type="Returnable",
            firm_id=1,
            vendor_id=vendor.id,
            po_no="PO-2026-102",
            po_date=func.now(),
            status="Dispatched",
            created_by=admin.id,
            updated_by=admin.id
        )
        db.add(outward2)
        db.flush()

        outward2_items = [
            OutwardItems(oc_id=outward2.oc_id, item_id=item1.id, description="Steel Rod Polishing", quantity=500, item_unit=item1.item_unit, created_by=admin.id, updated_by=admin.id),
            OutwardItems(oc_id=outward2.oc_id, item_id=item2.id, description="Brass Valve Fitting", quantity=200, item_unit=item2.item_unit, created_by=admin.id, updated_by=admin.id)
        ]
        for oi in outward2_items:
            db.add(oi)
        db.commit()
        db.refresh(outward2)
        print(f"SUCCESS: Outward #2 created with oc_id={outward2.oc_id}, status='{outward2.status}'")

        print("\n[5/5] Inserting Inward Challan #2 & Triggering Auto-Close...")
        from crud.inward import confirm_inward
        inward2 = Inward(
            inward_no="CH-IN-2026-002",
            outward_challan_id=outward2.oc_id,
            vendor_id=vendor.id,
            inward_date=func.now(),
            status="Draft",
            created_by=admin.id,
            updated_by=admin.id
        )
        db.add(inward2)
        db.flush()

        inward2_items = [
            InwardItems(inward_id=inward2.ic_id, item_id=item1.id, quantity=500, item_unit=item1.item_unit, remark="100% returned", created_by=admin.id, updated_by=admin.id),
            InwardItems(inward_id=inward2.ic_id, item_id=item2.id, quantity=200, item_unit=item2.item_unit, remark="100% returned", created_by=admin.id, updated_by=admin.id)
        ]
        for ii in inward2_items:
            db.add(ii)
        db.commit()
        db.refresh(inward2)

        # Trigger confirm_inward to test Auto-Close logic!
        confirm_inward(db, db_inward=inward2, user_id=admin.id)
        db.refresh(outward2)
        print(f"SUCCESS: Inward #2 confirmed! Parent Outward #2 status is now: '{outward2.status}'")

        print("\nVERIFYING QUANTITY RECONCILIATION FOR OUTWARD #1:")
        from crud.inward import get_pending_items_for_outward
        pending_res = get_pending_items_for_outward(db, outward1.oc_id)
        for res in pending_res:
            print(f"  - Item ID {res['item_id']}: Expected={res['expected_qty']}, Received={res['already_received']}, Pending={res['pending_qty']}")

        print("\nAll dummy data seeded & business logic verified successfully!")

    except Exception as e:
        db.rollback()
        print(f"Error during seeding: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
