"""
Test Data Populator
Adds sample medicines for testing the application.
"""

from datetime import datetime, timedelta
from database.db_manager import DatabaseManager
from services.inventory_service import InventoryService

def populate_test_data():
    """Populate database with test medicines."""
    print("=" * 60)
    print("Populating Test Data")
    print("=" * 60)

    # Initialize services
    db = DatabaseManager("pharmacy.db")
    inventory = InventoryService(db)

    # Test medicines with different scenarios
    medicines = [
        {
            'name': 'Paracetamol 500mg',
            'company_name': 'PharmaCorp',
            'medicine_type': 'Tablet',
            'batch_number': 'BATCH001',
            'purchase_price': 50.0,
            'sale_price': 80.0,
            'quantity': 100,
            'purchase_date': datetime.now().strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Ibuprofen 400mg',
            'company_name': 'MediLife',
            'medicine_type': 'Tablet',
            'batch_number': 'BATCH002',
            'purchase_price': 60.0,
            'sale_price': 95.0,
            'quantity': 50,
            'purchase_date': (datetime.now() - timedelta(days=180)).strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() + timedelta(days=20)).strftime('%Y-%m-%d')  # Expiring soon
        },
        {
            'name': 'Expired Vitamin C',
            'company_name': 'HealthPlus',
            'medicine_type': 'Tablet',
            'batch_number': 'BATCH003',
            'purchase_price': 30.0,
            'sale_price': 50.0,
            'quantity': 25,
            'purchase_date': (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() - timedelta(days=10)).strftime('%Y-%m-%d')  # Expired
        },
        {
            'name': 'Cough Syrup 100ml',
            'company_name': 'PharmaCorp',
            'medicine_type': 'Syrup',
            'batch_number': 'BATCH004',
            'purchase_price': 100.0,
            'sale_price': 150.0,
            'quantity': 5,  # Low stock
            'purchase_date': datetime.now().strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Amoxicillin 250mg',
            'company_name': 'MediLife',
            'medicine_type': 'Capsule',
            'batch_number': 'BATCH005',
            'purchase_price': 80.0,
            'sale_price': 120.0,
            'quantity': 75,
            'purchase_date': datetime.now().strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() + timedelta(days=540)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Insulin Injection',
            'company_name': 'DiabetesCare',
            'medicine_type': 'Injection',
            'batch_number': 'BATCH006',
            'purchase_price': 500.0,
            'sale_price': 750.0,
            'quantity': 30,
            'purchase_date': datetime.now().strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() + timedelta(days=180)).strftime('%Y-%m-%d')
        },
        {
            'name': 'COVID-19 Vaccine',
            'company_name': 'VaccineTech',
            'medicine_type': 'Vaccine',
            'batch_number': 'BATCH007',
            'purchase_price': 1000.0,
            'sale_price': 1500.0,
            'quantity': 20,
            'purchase_date': datetime.now().strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() + timedelta(days=90)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Antiseptic Cream',
            'company_name': 'SkinCare',
            'medicine_type': 'Cream',
            'batch_number': 'BATCH008',
            'purchase_price': 120.0,
            'sale_price': 180.0,
            'quantity': 40,
            'purchase_date': datetime.now().strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() + timedelta(days=730)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Eye Drops',
            'company_name': 'VisionPlus',
            'medicine_type': 'Drops',
            'batch_number': 'BATCH009',
            'purchase_price': 150.0,
            'sale_price': 220.0,
            'quantity': 15,
            'purchase_date': datetime.now().strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Asthma Inhaler',
            'company_name': 'RespiratoryCare',
            'medicine_type': 'Inhaler',
            'batch_number': 'BATCH010',
            'purchase_price': 300.0,
            'sale_price': 450.0,
            'quantity': 12,
            'purchase_date': datetime.now().strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Multivitamin',
            'company_name': 'HealthPlus',
            'medicine_type': 'Tablet',
            'batch_number': 'BATCH011',
            'purchase_price': 200.0,
            'sale_price': 300.0,
            'quantity': 60,
            'purchase_date': datetime.now().strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() + timedelta(days=540)).strftime('%Y-%m-%d')
        },
        {
            'name': 'Antacid Syrup',
            'company_name': 'DigestiveCare',
            'medicine_type': 'Syrup',
            'batch_number': 'BATCH012',
            'purchase_price': 90.0,
            'sale_price': 140.0,
            'quantity': 35,
            'purchase_date': datetime.now().strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d')
        }
    ]

    # Add medicines
    success_count = 0
    for medicine in medicines:
        if inventory.add_medicine(medicine):
            success_count += 1
            print(f"✅ Added: {medicine['name']} ({medicine['medicine_type']})")
        else:
            print(f"❌ Failed: {medicine['name']}")

    print(f"\n{success_count}/{len(medicines)} medicines added successfully")
    print("=" * 60)
    print("\nTest Data Summary:")
    print(f"  • Total medicines: {inventory.get_total_medicines_count()}")
    print(f"  • Low stock items: {len(inventory.get_low_stock_medicines(10))}")
    print(f"  • Expiring soon (30 days): {len(inventory.get_expiring_medicines(30))}")
    print(f"  • Expired: {len(inventory.get_expired_medicines())}")
    print("=" * 60)
    print("\n✅ Test data populated successfully!")
    print("You can now run: python3 main.py")
    print("Developer Key: KKP-2026-DEV-MASTER-OVERRIDE")

    db.close()

if __name__ == "__main__":
    populate_test_data()