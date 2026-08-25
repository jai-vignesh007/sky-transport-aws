"""
DynamoDB Services Database Client

Handles all operations with the services table:
- Get single service
- Get all services
- Insert service
- Update service
- Query by category
"""

import boto3
from typing import Dict, List, Optional, Tuple
import json

# Initialize DynamoDB
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
table = dynamodb.Table('sky_transport_services')


class ServicesDatabase:
    """Client for DynamoDB services table"""
    
    def __init__(self):
        self.table = table
    
    def get_service(self, service_id: str) -> Optional[Dict]:
        """
        Get a single service by ID
        
        Args:
            service_id: Service identifier (e.g., 'DOT_NUMBER')
        
        Returns:
            Service dict or None if not found
        """
        try:
            response = self.table.get_item(Key={'service_id': service_id})
            return response.get('Item')
        except Exception as e:
            raise Exception(f"Error getting service {service_id}: {str(e)}")
    
    def get_all_services(self) -> List[Dict]:
        """
        Get all services from table
        
        Returns:
            List of all service dicts
        """
        try:
            response = self.table.scan()
            return response.get('Items', [])
        except Exception as e:
            raise Exception(f"Error scanning services: {str(e)}")
    
    def get_services_by_category(self, category: str) -> List[Dict]:
        """
        Get all services in a category
        
        Args:
            category: Service category (federal, california, texas, etc.)
        
        Returns:
            List of services in that category
        """
        try:
            response = self.table.scan(
                FilterExpression='category = :cat',
                ExpressionAttributeValues={':cat': category}
            )
            return response.get('Items', [])
        except Exception as e:
            raise Exception(f"Error querying category {category}: {str(e)}")
    
    def insert_service(self, service: Dict) -> bool:
        """
        Insert a new service
        
        Args:
            service: Service dict with all required fields
        
        Returns:
            True if successful
        """
        try:
            required_fields = ['service_id', 'name', 'category', 'priority', 'deadline', 'cost', 'description', 'required_when']
            
            # Validate
            for field in required_fields:
                if field not in service:
                    raise ValueError(f"Missing required field: {field}")
            
            # Insert
            self.table.put_item(Item=service)
            return True
        except Exception as e:
            raise Exception(f"Error inserting service: {str(e)}")
    
    def insert_services_batch(self, services: List[Dict]) -> Tuple[int, int]:
        """
        Insert multiple services (batch)
        
        Args:
            services: List of service dicts
        
        Returns:
            Tuple of (successful, failed)
        """
        successful = 0
        failed = 0
        
        with self.table.batch_writer() as batch:
            for service in services:
                try:
                    batch.put_item(Item=service)
                    successful += 1
                except Exception as e:
                    print(f"Failed to insert {service.get('service_id')}: {str(e)}")
                    failed += 1
        
        return successful, failed
    
    def get_service_count(self) -> int:
        """Get total number of services"""
        try:
            response = self.table.scan(Select='COUNT')
            return response.get('Count', 0)
        except Exception as e:
            raise Exception(f"Error counting services: {str(e)}")
    
    def list_service_names(self) -> List[str]:
        """Get all service names"""
        try:
            services = self.get_all_services()
            return [s['name'] for s in services]
        except Exception as e:
            raise Exception(f"Error listing service names: {str(e)}")
    
    def validate_service_exists(self, service_id: str) -> Tuple[bool, str]:
        """Validate that a service exists"""
        service = self.get_service(service_id)
        if service is None:
            return False, f"Service {service_id} not found"
        return True, "Valid"


# Singleton instance
db = ServicesDatabase()


# Helper functions (for backward compatibility)
def get_service(service_id: str) -> Optional[Dict]:
    return db.get_service(service_id)


def get_all_services() -> List[Dict]:
    return db.get_all_services()


def get_service_count() -> int:
    return db.get_service_count()


def list_service_names() -> List[str]:
    return db.list_service_names()


def get_services_by_category(category: str) -> List[Dict]:
    return db.get_services_by_category(category)


def insert_service(service: Dict) -> bool:
    return db.insert_service(service)


def insert_services_batch(services: List[Dict]) -> Tuple[int, int]:
    return db.insert_services_batch(services)