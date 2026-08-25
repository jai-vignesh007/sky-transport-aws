"""
Seed DynamoDB with initial services data
"""
import sys
from pathlib import Path

# Add src directory to path (proper standard way)
src_path = Path(__file__).parent.parent / 'src'
sys.path.insert(0, str(src_path))

from services_db import insert_services_batch
from services_data import SERVICES_DATA

def seed():
    print(f"Seeding {len(SERVICES_DATA)} services into DynamoDB...")
    
    successful, failed = insert_services_batch(SERVICES_DATA)
    
    print(f"\n✅ Successfully inserted: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"\nDone!")

if __name__ == "__main__":
    seed()