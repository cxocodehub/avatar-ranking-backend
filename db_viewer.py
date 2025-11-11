from pymongo import MongoClient
import json

def view_database():
    """Simple database viewer"""
    try:
        client = MongoClient('mongodb://localhost:27017/')
        db = client['avatar_ranking']
        
        print("=== DATABASE OVERVIEW ===")
        collections = db.list_collection_names()
        print(f"Collections: {collections}")
        
        for collection_name in collections:
            collection = db[collection_name]
            count = collection.count_documents({})
            print(f"\n{collection_name}: {count} documents")
            
            if count > 0:
                # Show first document
                sample = collection.find_one()
                if sample:
                    # Remove large fields for display
                    if 'image_base64' in sample:
                        sample['image_base64'] = f"[IMAGE DATA - {len(sample['image_base64'])} chars]"
                    
                    print("Sample document:")
                    print(json.dumps(sample, indent=2, default=str))
        
        client.close()
        
    except Exception as e:
        print(f"Database connection error: {e}")
        print("Make sure MongoDB is running on localhost:27017")

if __name__ == "__main__":
    view_database()