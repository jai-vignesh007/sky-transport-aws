"""
Tests for Service Recommender Rules Engine

Test scenarios:
1. Basic profiles (CA intrastate, TX interstate, etc.)
2. Different vehicle weights (light, heavy)
3. Different cargo types (general, hazmat)
4. State-specific requirements
5. Cost calculations
6. Priority ordering
7. Input validation
"""

import pytest
import sys
from pathlib import Path

# Add src to path
src_path = Path(__file__).parent.parent / 'src'
sys.path.insert(0, str(src_path))

from recommender import get_recommendations, get_total_cost, ServiceRecommender


class TestRecommenderBasics:
    """Test basic recommender functionality"""
    
    def test_recommender_initializes(self):
        """Test that recommender initializes without errors"""
        rec = ServiceRecommender()
        assert rec is not None
    
    def test_simple_intrastate_profile(self):
        """Test simple intrastate (local) carrier"""
        profile = {
            'state': 'NY',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 33000,
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        
        # Should have multiple services
        assert len(recommendations) > 0
        
        # DOT should be first
        assert recommendations[0]['service_id'] == 'DOT_NUMBER'
        
        # Should NOT have interstate services
        service_ids = [r['service_id'] for r in recommendations]
        assert 'MC_AUTHORITY' not in service_ids
        assert 'IRP' not in service_ids
        assert 'IFTA' not in service_ids
    
    def test_interstate_profile(self):
        """Test interstate (multi-state) carrier"""
        profile = {
            'state': 'TX',
            'fleet_size': 5,
            'operation_type': 'interstate',
            'gvwr': 80000,
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        
        # Should have interstate services
        service_ids = [r['service_id'] for r in recommendations]
        assert 'MC_AUTHORITY' in service_ids
        assert 'IRP' in service_ids
        assert 'IFTA' in service_ids
        assert 'UCR' in service_ids
        assert 'BOC_3' in service_ids
    
    def test_recommendations_sorted_by_priority(self):
        """Test that recommendations are sorted by priority"""
        profile = {
            'state': 'CA',
            'fleet_size': 2,
            'operation_type': 'interstate',
            'gvwr': 55000,
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        
        # Check sorted by priority
        priorities = [r['priority'] for r in recommendations]
        assert priorities == sorted(priorities)
    
    def test_recommendations_have_all_fields(self):
        """Test that each recommendation has required fields"""
        profile = {
            'state': 'FL',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 33000,
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        required_fields = ['service_id', 'name', 'category', 'priority', 'deadline', 'cost', 'description', 'reason']
        
        for rec in recommendations:
            for field in required_fields:
                assert field in rec, f"Missing field {field} in recommendation"


class TestStatePecificRules:
    """Test state-specific requirement rules"""
    
    def test_california_requirements(self):
        """Test that CA-specific services are recommended"""
        profile = {
            'state': 'CA',
            'fleet_size': 2,
            'operation_type': 'intrastate',
            'gvwr': 15000,
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        service_ids = [r['service_id'] for r in recommendations]
        
        # CA requires CA_NUMBER
        assert 'CA_NUMBER' in service_ids
        
        # Heavy trucks also need CARB + Clean Truck
        assert 'CARB_ARB_CERTIFICATE' in service_ids
        assert 'CLEAN_TRUCK_CHECK' in service_ids
    
    def test_california_light_truck(self):
        """Test that light trucks in CA don't get CARB requirements"""
        profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 14000,  # Just at the threshold
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        service_ids = [r['service_id'] for r in recommendations]
        
        # Should have CA_NUMBER but NOT CARB/Clean Truck (threshold is >14k)
        assert 'CA_NUMBER' in service_ids
        assert 'CARB_ARB_CERTIFICATE' not in service_ids
        assert 'CLEAN_TRUCK_CHECK' not in service_ids
    
    def test_texas_requirements(self):
        """Test Texas-specific requirements"""
        profile = {
            'state': 'TX',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 33000,
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        service_ids = [r['service_id'] for r in recommendations]
        
        assert 'TEXAS_MOTOR_CARRIER' in service_ids
    
    def test_kentucky_heavy_truck(self):
        """Test Kentucky weight-distance permit for heavy trucks"""
        profile = {
            'state': 'KY',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 27000,  # >26k threshold
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        service_ids = [r['service_id'] for r in recommendations]
        
        assert 'KENTUCKY_PERMIT' in service_ids
    
    def test_kentucky_light_truck(self):
        """Test that light trucks in KY don't need weight permit"""
        profile = {
            'state': 'KY',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 26000,  # At threshold
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        service_ids = [r['service_id'] for r in recommendations]
        
        assert 'KENTUCKY_PERMIT' not in service_ids


class TestWeightRules:
    """Test vehicle weight-based rules"""
    
    def test_light_vehicle_no_form_2290(self):
        """Test that light vehicles don't need Form 2290"""
        profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 33000,  # <55k
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        service_ids = [r['service_id'] for r in recommendations]
        
        assert 'FORM_2290' not in service_ids
    
    def test_heavy_vehicle_requires_form_2290(self):
        """Test that heavy vehicles (≥55k) need Form 2290"""
        profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 55000,  # Exactly at threshold
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        service_ids = [r['service_id'] for r in recommendations]
        
        assert 'FORM_2290' in service_ids


class TestCargoRules:
    """Test cargo-type-based rules"""
    
    def test_general_cargo_no_hazmat(self):
        """Test that general cargo doesn't require hazmat services"""
        profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 33000,
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        service_ids = [r['service_id'] for r in recommendations]
        
        assert 'HAZMAT_LICENSE' not in service_ids
        assert 'PHMSA' not in service_ids
    
    def test_hazmat_requires_licenses(self):
        """Test that hazmat cargo requires special licensing"""
        profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 33000,
            'cargo_type': 'hazmat'
        }
        
        recommendations = get_recommendations(profile)
        service_ids = [r['service_id'] for r in recommendations]
        
        assert 'HAZMAT_LICENSE' in service_ids
        assert 'PHMSA' in service_ids
    
    def test_refrigerated_cargo(self):
        """Test that refrigerated cargo doesn't trigger extra requirements"""
        profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 33000,
            'cargo_type': 'refrigerated'
        }
        
        recommendations = get_recommendations(profile)
        
        # Should work without errors
        assert len(recommendations) > 0


class TestComplexProfiles:
    """Test complex/realistic scenarios"""
    
    def test_california_heavy_hazmat_interstate(self):
        """Test complex profile: CA, heavy, hazmat, interstate"""
        profile = {
            'state': 'CA',
            'fleet_size': 5,
            'operation_type': 'interstate',
            'gvwr': 80000,
            'cargo_type': 'hazmat'
        }
        
        recommendations = get_recommendations(profile)
        service_ids = [r['service_id'] for r in recommendations]
        
        # Should have: federal, interstate, CA, hazmat, weight-based services
        assert 'DOT_NUMBER' in service_ids
        assert 'MC_AUTHORITY' in service_ids
        assert 'IRP' in service_ids
        assert 'CA_NUMBER' in service_ids
        assert 'CARB_ARB_CERTIFICATE' in service_ids
        assert 'HAZMAT_LICENSE' in service_ids
        assert 'FORM_2290' in service_ids
    
    def test_new_carrier_gets_safety_audit(self):
        """Test that new interstate carriers get safety audit"""
        profile = {
            'state': 'TX',
            'fleet_size': 1,
            'operation_type': 'interstate',
            'gvwr': 80000,
            'cargo_type': 'general',
            'is_new_carrier': True
        }
        
        recommendations = get_recommendations(profile)
        service_ids = [r['service_id'] for r in recommendations]
        
        assert 'SAFETY_AUDIT' in service_ids
    
    def test_existing_carrier_no_safety_audit(self):
        """Test that existing carriers don't get safety audit"""
        profile = {
            'state': 'TX',
            'fleet_size': 1,
            'operation_type': 'interstate',
            'gvwr': 80000,
            'cargo_type': 'general',
            'is_new_carrier': False
        }
        
        recommendations = get_recommendations(profile)
        service_ids = [r['service_id'] for r in recommendations]
        
        assert 'SAFETY_AUDIT' not in service_ids


class TestCostCalculations:
    """Test cost-related functionality"""
    
    def test_get_total_cost(self):
        """Test total cost calculation"""
        profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 33000,
            'cargo_type': 'general'
        }
        
        recommendations = get_recommendations(profile)
        total_cost = get_total_cost(recommendations)
        
        # Should be a positive number
        assert total_cost > 0
        
        # Should match sum of individual costs
        expected_cost = sum(r['cost'] for r in recommendations)
        assert total_cost == expected_cost
    
    def test_interstate_more_expensive(self):
        """Test that interstate operations cost more than intrastate"""
        intrastate_profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 33000,
            'cargo_type': 'general'
        }
        
        interstate_profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'interstate',
            'gvwr': 33000,
            'cargo_type': 'general'
        }
        
        intrastate_recs = get_recommendations(intrastate_profile)
        interstate_recs = get_recommendations(interstate_profile)
        
        intrastate_cost = get_total_cost(intrastate_recs)
        interstate_cost = get_total_cost(interstate_recs)
        
        # Interstate should cost more
        assert interstate_cost > intrastate_cost


class TestInputValidation:
    """Test input validation and error handling"""
    
    def test_missing_required_field(self):
        """Test error when required field is missing"""
        profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            # Missing gvwr and cargo_type
        }
        
        with pytest.raises(ValueError):
            get_recommendations(profile)
    
    def test_invalid_operation_type(self):
        """Test error with invalid operation_type"""
        profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'invalid',
            'gvwr': 33000,
            'cargo_type': 'general'
        }
        
        with pytest.raises(ValueError):
            get_recommendations(profile)
    
    def test_invalid_cargo_type(self):
        """Test error with invalid cargo_type"""
        profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 33000,
            'cargo_type': 'invalid_cargo'
        }
        
        with pytest.raises(ValueError):
            get_recommendations(profile)
    
    def test_invalid_fleet_size(self):
        """Test error with invalid fleet_size"""
        profile = {
            'state': 'CA',
            'fleet_size': 0,  # Invalid
            'operation_type': 'intrastate',
            'gvwr': 33000,
            'cargo_type': 'general'
        }
        
        with pytest.raises(ValueError):
            get_recommendations(profile)
    
    def test_invalid_gvwr(self):
        """Test error with invalid gvwr"""
        profile = {
            'state': 'CA',
            'fleet_size': 1,
            'operation_type': 'intrastate',
            'gvwr': 5000,  # Too low
            'cargo_type': 'general'
        }
        
        with pytest.raises(ValueError):
            get_recommendations(profile)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])