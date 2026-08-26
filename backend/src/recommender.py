"""
Service Recommender Rules Engine

Takes customer profile and determines which services they need.
Uses business rules based on:
- Location (state)
- Fleet size
- Operation type (intrastate vs interstate)
- Vehicle weight (GVW)
- Cargo type (general, hazmat, refrigerated)
"""

import sys
from pathlib import Path

# Add src directory to path
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from services_db import get_all_services


class ServiceRecommender:
    """
    Intelligent rules engine for service recommendations
    """
    
    def __init__(self):
        self.services = {s['service_id']: s for s in get_all_services()}
    
    def recommend(self, profile: dict) -> list:
        """
        Get recommended services for a customer profile
        
        Args:
            profile: Customer profile dict with keys:
                - state (str): 2-letter state code (e.g., 'CA', 'TX')
                - fleet_size (int): Number of trucks
                - operation_type (str): 'intrastate' or 'interstate'
                - gvwr (int): Gross Vehicle Weight Rating in lbs
                - cargo_type (str): 'general', 'hazmat', or 'refrigerated'
                - is_new_carrier (bool, optional): True if new carrier
        
        Returns:
            List of dicts with service_id, name, reason, priority, deadline, cost
            Sorted by priority (lower number = must do first)
        """
        
        # Validate profile
        self._validate_profile(profile)
        
        # Get recommended services
        recommendations = []
        
        # RULE 1: DOT Number is ALWAYS required (foundation for everything)
        recommendations.append(
            self._create_recommendation(
                'DOT_NUMBER',
                'Required foundation for all commercial motor vehicles'
            )
        )
        
        # RULE 2: Interstate operation requires multiple federal services
        if profile.get('operation_type') == 'interstate':
            recommendations.extend([
                self._create_recommendation(
                    'MC_AUTHORITY',
                    'Required for for-hire carriers operating interstate'
                ),
                self._create_recommendation(
                    'IRP',
                    'Required for multi-state vehicle registration'
                ),
                self._create_recommendation(
                    'IFTA',
                    'Required for interstate fuel tax reporting'
                ),
                self._create_recommendation(
                    'UCR',
                    'Federal registration for interstate commerce'
                ),
                self._create_recommendation(
                    'BOC_3',
                    'Designates legal process agent for interstate carriers'
                ),
            ])
        
        # RULE 3: Heavy vehicles (>55k GVW) require Form 2290
        if profile.get('gvwr', 0) >= 55000:
            recommendations.append(
                self._create_recommendation(
                    'FORM_2290',
                    f"Federal tax required for vehicles ≥55k GVW (yours: {profile.get('gvwr')} lbs)"
                )
            )
        
        # RULE 4: California-specific requirements
        if profile.get('state') == 'CA':
            recommendations.append(
                self._create_recommendation(
                    'CA_NUMBER',
                    'California Highway Patrol identifier required for CA operations'
                )
            )
            
            # If vehicle is heavy (>14k GVW), add CARB requirements
            if profile.get('gvwr', 0) > 14000:
                recommendations.extend([
                    self._create_recommendation(
                        'CARB_ARB_CERTIFICATE',
                        'California Air Resources Board certificate required for vehicles >14k GVW'
                    ),
                    self._create_recommendation(
                        'CLEAN_TRUCK_CHECK',
                        'California emissions testing required for heavy trucks'
                    ),
                ])
        
        # RULE 5: Texas-specific requirements
        if profile.get('state') == 'TX':
            recommendations.append(
                self._create_recommendation(
                    'TEXAS_MOTOR_CARRIER',
                    'Texas Motor Carrier Credentialing System (TxMCCS) required for TX operations'
                )
            )
        
        # RULE 6: Connecticut requirements
        if profile.get('state') == 'CT':
            recommendations.append(
                self._create_recommendation(
                    'CONNECTICUT_HUT_PERMIT',
                    'Connecticut weight distance permit required for CT operations'
                )
            )
        
        # RULE 7: Kentucky requirements
        if profile.get('state') == 'KY' and profile.get('gvwr', 0) > 26000:
            recommendations.append(
                self._create_recommendation(
                    'KENTUCKY_PERMIT',
                    f"Kentucky weight distance permit required for vehicles >26k GVW (yours: {profile.get('gvwr')} lbs)"
                )
            )
        
        # RULE 8: New York requirements
        if profile.get('state') == 'NY':
            recommendations.append(
                self._create_recommendation(
                    'NEW_YORK_HUT_PERMIT',
                    'New York weight-distance permit required for NY operations'
                )
            )
        
        # RULE 9: Hazmat cargo requires special licensing
        if profile.get('cargo_type') == 'hazmat':
            recommendations.extend([
                self._create_recommendation(
                    'HAZMAT_LICENSE',
                    'License required for transporting hazardous materials'
                ),
                self._create_recommendation(
                    'PHMSA',
                    'PHMSA registration required for hazmat operations'
                ),
            ])
        
        # RULE 10: Driver compliance (ALWAYS required)
        recommendations.extend([
            self._create_recommendation(
                'DRUG_ALCOHOL_COMPLIANCE',
                'DOT-required drug and alcohol testing program (all carriers)'
            ),
            self._create_recommendation(
                'EPN',
                'Employer Pull Notice to monitor driver licenses (all carriers)'
            ),
            self._create_recommendation(
                'DRIVER_QUALIFICATION_FILES',
                'Maintain driver documentation: licenses, medical certs, pre-employment screening'
            ),
        ])
        
        # RULE 11: Vehicle/Operations compliance (ALWAYS required)
        recommendations.extend([
            self._create_recommendation(
                'MCS_150_UPDATE',
                'Biennial Motor Carrier Safety Report (MCSR) update'
            ),
            self._create_recommendation(
                'VEHICLE_MAINTENANCE_RECORDS',
                'FMCSA-required vehicle maintenance and inspection records'
            ),
            self._create_recommendation(
                'HOURS_OF_SERVICE_COMPLIANCE',
                'Driver hours tracking and compliance with federal regulations'
            ),
        ])
        
        # RULE 12: New interstate carriers need safety audit
        if profile.get('operation_type') == 'interstate' and profile.get('is_new_carrier', False):
            recommendations.append(
                self._create_recommendation(
                    'SAFETY_AUDIT',
                    'FMCSA safety audit required for new interstate entrants'
                )
            )
        
        # Remove duplicates (by service_id)
        seen = set()
        unique_recommendations = []
        for rec in recommendations:
            if rec['service_id'] not in seen:
                seen.add(rec['service_id'])
                unique_recommendations.append(rec)
        
        # Sort by priority
        unique_recommendations.sort(key=lambda x: x['priority'])
        
        return unique_recommendations
    
    def _create_recommendation(self, service_id: str, reason: str) -> dict:
        """
        Create a recommendation dict for a service
        
        Args:
            service_id: Service ID from database
            reason: Why this service is recommended
        
        Returns:
            Recommendation dict with all details
        """
        service = self.services.get(service_id)
        
        if not service:
            raise ValueError(f"Service {service_id} not found in database")
        
        return {
            'service_id': service_id,
            'name': service['name'],
            'category': service['category'],
            'priority': service['priority'],
            'deadline': service['deadline'],
            'cost': service['cost'],
            'description': service['description'],
            'reason': reason
        }
    
    def _validate_profile(self, profile: dict) -> None:
        """
        Validate that profile has required fields
        
        Args:
            profile: Customer profile dict
        
        Raises:
            ValueError: If required fields missing or invalid
        """
        required_fields = ['state', 'fleet_size', 'operation_type', 'gvwr', 'cargo_type']
        
        for field in required_fields:
            if field not in profile:
                raise ValueError(f"Missing required field: {field}")
        
        # Validate field values
        if profile['operation_type'] not in ['intrastate', 'interstate']:
            raise ValueError(f"Invalid operation_type: {profile['operation_type']}")
        
        if profile['cargo_type'] not in ['general', 'hazmat', 'refrigerated']:
            raise ValueError(f"Invalid cargo_type: {profile['cargo_type']}")
        
        if not isinstance(profile['fleet_size'], int) or profile['fleet_size'] < 1:
            raise ValueError(f"Invalid fleet_size: {profile['fleet_size']}")
        
        if not isinstance(profile['gvwr'], int) or profile['gvwr'] < 10000:
            raise ValueError(f"Invalid gvwr: {profile['gvwr']}")
        
        if len(profile['state']) != 2:
            raise ValueError(f"Invalid state code: {profile['state']}")
    
    def get_total_cost(self, recommendations: list) -> float:
        """Calculate total estimated cost of services"""
        return sum(rec['cost'] for rec in recommendations)
    
    def get_services_by_priority(self, recommendations: list, priority_range: tuple) -> list:
        """
        Filter recommendations by priority range
        
        Args:
            recommendations: List of recommendations
            priority_range: Tuple of (min_priority, max_priority)
        
        Returns:
            Filtered recommendations
        """
        min_p, max_p = priority_range
        return [r for r in recommendations if min_p <= r['priority'] <= max_p]


# Singleton instance
recommender = ServiceRecommender()


def get_recommendations(profile: dict) -> list:
    """Get service recommendations for a customer profile"""
    return recommender.recommend(profile)


def get_total_cost(recommendations: list) -> float:
    """Get total cost of recommended services"""
    return recommender.get_total_cost(recommendations)