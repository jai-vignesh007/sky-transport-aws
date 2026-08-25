"""
Tests for DynamoDB Services Database

Make sure to have table running locally or on AWS
"""

import sys
from pathlib import Path
from decimal import Decimal

# Add src directory to path
src_path = Path(__file__).parent.parent / 'src'
sys.path.insert(0, str(src_path))

from services_db import (
    db,
    get_service,
    get_all_services,
    get_service_count,
    list_service_names,
    get_services_by_category
)


class TestServicesDatabase:
    
    def test_get_service_exists(self):
        """Test getting an existing service"""
        service = get_service("DOT_NUMBER")
        assert service is not None
        assert service["name"] == "US DOT Number"
        assert service["priority"] == 1
    
    def test_get_service_not_found(self):
        """Test getting non-existent service"""
        service = get_service("NONEXISTENT")
        assert service is None
    
    def test_get_all_services(self):
        """Test getting all services"""
        services = get_all_services()
        assert len(services) > 0
        assert len(services) >= 20
    
    def test_service_count(self):
        """Test service count"""
        count = get_service_count()
        assert count >= 20
        assert count == 24  # We seeded 24 services
    
    def test_list_service_names(self):
        """Test listing all service names"""
        names = list_service_names()
        assert len(names) > 0
        assert "US DOT Number" in names
    
    def test_get_services_by_category(self):
        """Test filtering by category"""
        federal = get_services_by_category("federal")
        assert len(federal) > 0
        
        california = get_services_by_category("california")
        assert len(california) > 0
        
        for service in california:
            assert service["category"] == "california"
    
    def test_service_has_required_fields(self):
        """Test that services have all required fields"""
        services = get_all_services()
        required_fields = ["service_id", "name", "category", "priority", "deadline", "cost", "description", "required_when"]
        
        for service in services:
            for field in required_fields:
                assert field in service, f"Service {service['service_id']} missing {field}"
    
    def test_dot_is_priority_1(self):
        """Test that DOT is always first"""
        service = get_service("DOT_NUMBER")
        assert service["priority"] == 1
    
    def test_priorities_are_unique(self):
        """Test that all priorities are unique"""
        services = get_all_services()
        priorities = [s["priority"] for s in services]
        assert len(priorities) == len(set(priorities))
    


    def test_costs_are_numeric(self):
        """Test that costs are numbers"""
        services = get_all_services()
        for service in services:
            assert isinstance(service["cost"], (int, float, Decimal))
            assert service["cost"] >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])