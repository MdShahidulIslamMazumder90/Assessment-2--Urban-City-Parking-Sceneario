from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional
import json

class VehicleType(Enum):
    """Vehicle type enumeration"""
    CAR = "car"
    MOTORCYCLE = "motorcycle"
    TRUCK = "truck"

class PassType(Enum):
    """Pass type enumeration"""
    SINGLE = "single"
    MONTHLY = "monthly"

class PricingStrategy(ABC):
    """Abstract base class for pricing strategies"""
    
    @abstractmethod
    def calculate_fee(self, vehicle_type: VehicleType, duration_hours: float, is_weekend: bool = False) -> float:
        """Calculate parking fee based on strategy"""
        pass

class StandardPricing(PricingStrategy):
    """Standard pricing implementation"""
    
    def __init__(self):
        self.rates = {
            VehicleType.CAR: {"base": 5.0, "hourly": 2.0},
            VehicleType.MOTORCYCLE: {"base": 3.0, "hourly": 1.0},
            VehicleType.TRUCK: {"base": 10.0, "hourly": 4.0}
        }
    
    def calculate_fee(self, vehicle_type: VehicleType, duration_hours: float, is_weekend: bool = False) -> float:
        """Calculate standard fee"""
        try:
            rate = self.rates[vehicle_type]
            base_fee = rate["base"] + (duration_hours * rate["hourly"])
            
            # Weekend surcharge
            if is_weekend:
                base_fee *= 1.2
                
            return round(base_fee, 2)
        except KeyError:
            raise ValueError(f"Invalid vehicle type: {vehicle_type}")

class PeakPricing(PricingStrategy):
    """Peak hours pricing implementation"""
    
    def __init__(self):
        self.rates = {
            VehicleType.CAR: {"base": 8.0, "hourly": 3.0},
            VehicleType.MOTORCYCLE: {"base": 5.0, "hourly": 1.5},
            VehicleType.TRUCK: {"base": 15.0, "hourly": 6.0}
        }
    
    def calculate_fee(self, vehicle_type: VehicleType, duration_hours: float, is_weekend: bool = False) -> float:
        """Calculate peak hours fee"""
        try:
            rate = self.rates[vehicle_type]
            base_fee = rate["base"] + (duration_hours * rate["hourly"])
            
            if is_weekend:
                base_fee *= 1.3
                
            return round(base_fee, 2)
        except KeyError:
            raise ValueError(f"Invalid vehicle type: {vehicle_type}")

class Pass(ABC):
    """Abstract base class for parking passes"""
    
    def __init__(self, pass_id: str, vehicle_plate: str, vehicle_type: VehicleType):
        self.pass_id = pass_id
        self.vehicle_plate = vehicle_plate
        self.vehicle_type = vehicle_type
        self.created_date = datetime.now()
    
    @abstractmethod
    def is_valid(self) -> bool:
        """Check if pass is valid"""
        pass
    
    @abstractmethod
    def get_fee(self, duration_hours: float) -> float:
        """Get parking fee for this pass"""
        pass

class SinglePass(Pass):
    """Single entry pass implementation"""
    
    def __init__(self, pass_id: str, vehicle_plate: str, vehicle_type: VehicleType):
        super().__init__(pass_id, vehicle_plate, vehicle_type)
        self.used = False
    
    def is_valid(self) -> bool:
        """Single pass is valid if not used and within 24 hours"""
        time_limit = self.created_date + timedelta(hours=24)
        return not self.used and datetime.now() <= time_limit
    
    def get_fee(self, duration_hours: float) -> float:
        """Single pass uses standard pricing"""
        pricing = StandardPricing()
        is_weekend = datetime.now().weekday() >= 5
        return pricing.calculate_fee(self.vehicle_type, duration_hours, is_weekend)
    
    def use_pass(self):
        """Mark pass as used"""
        self.used = True

class MonthlyPass(Pass):
    """Monthly pass implementation"""
    
    def __init__(self, pass_id: str, vehicle_plate: str, vehicle_type: VehicleType, 
                 start_date: datetime = None):
        super().__init__(pass_id, vehicle_plate, vehicle_type)
        self.start_date = start_date or datetime.now()
        self.end_date = self.start_date + timedelta(days=30)
    
    def is_valid(self) -> bool:
        """Monthly pass is valid within date range"""
        now = datetime.now()
        return self.start_date <= now <= self.end_date
    
    def get_fee(self, duration_hours: float) -> float:
        """Monthly pass has no additional fee"""
        return 0.0

class ParkingSpace:
    """Individual parking space"""
    
    def __init__(self, space_id: int):
        self.space_id = space_id
        self.is_occupied = False
        self.vehicle_plate = None
        self.entry_time = None
        self.vehicle_type = None
    
    def occupy(self, vehicle_plate: str, vehicle_type: VehicleType) -> bool:
        """Occupy the parking space"""
        if self.is_occupied:
            return False
        
        self.is_occupied = True
        self.vehicle_plate = vehicle_plate
        self.vehicle_type = vehicle_type
        self.entry_time = datetime.now()
        return True
    
    def vacate(self) -> Dict:
        """Vacate the parking space and return session info"""
        if not self.is_occupied:
            raise ValueError("Space is not occupied")
        
        exit_time = datetime.now()
        duration = (exit_time - self.entry_time).total_seconds() / 3600  # hours
        
        session_info = {
            "vehicle_plate": self.vehicle_plate,
            "vehicle_type": self.vehicle_type,
            "entry_time": self.entry_time,
            "exit_time": exit_time,
            "duration_hours": round(duration, 2)
        }
        
        # Reset space
        self.is_occupied = False
        self.vehicle_plate = None
        self.entry_time = None
        self.vehicle_type = None
        
        return session_info

class ParkingSystem:
    """Main parking management system"""
    
    def __init__(self, total_spaces: int = 300):
        self.total_spaces = total_spaces
        self.spaces = {i: ParkingSpace(i) for i in range(1, total_spaces + 1)}
        self.passes = {}
        self.parking_sessions = []
        
        # Pricing strategies
        self.standard_pricing = StandardPricing()
        self.peak_pricing = PeakPricing()
    
    def get_available_spaces(self) -> List[int]:
        """Get list of available space IDs"""
        return [space_id for space_id, space in self.spaces.items() if not space.is_occupied]
    
    def get_occupied_spaces(self) -> List[int]:
        """Get list of occupied space IDs"""
        return [space_id for space_id, space in self.spaces.items() if space.is_occupied]
    
    def create_single_pass(self, vehicle_plate: str, vehicle_type: VehicleType) -> str:
        """Create a single entry pass"""
        try:
            if not vehicle_plate or not isinstance(vehicle_type, VehicleType):
                raise ValueError("Invalid vehicle plate or type")
            
            pass_id = f"SP_{len(self.passes) + 1}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            single_pass = SinglePass(pass_id, vehicle_plate, vehicle_type)
            self.passes[pass_id] = single_pass
            
            return pass_id
        except Exception as e:
            raise ValueError(f"Failed to create single pass: {str(e)}")
    
    def create_monthly_pass(self, vehicle_plate: str, vehicle_type: VehicleType, 
                          start_date: datetime = None) -> str:
        """Create a monthly pass"""
        try:
            if not vehicle_plate or not isinstance(vehicle_type, VehicleType):
                raise ValueError("Invalid vehicle plate or type")
            
            pass_id = f"MP_{len(self.passes) + 1}_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            monthly_pass = MonthlyPass(pass_id, vehicle_plate, vehicle_type, start_date)
            self.passes[pass_id] = monthly_pass
            
            return pass_id
        except Exception as e:
            raise ValueError(f"Failed to create monthly pass: {str(e)}")
    
    def validate_pass(self, pass_id: str) -> bool:
        """Validate a parking pass"""
        try:
            if pass_id not in self.passes:
                return False
            return self.passes[pass_id].is_valid()
        except Exception:
            return False
    
    def vehicle_entry(self, vehicle_plate: str, vehicle_type: VehicleType, 
                     pass_id: str = None) -> Dict:
        """Process vehicle entry"""
        try:
            # Validate inputs
            if not vehicle_plate or not isinstance(vehicle_type, VehicleType):
                raise ValueError("Invalid vehicle plate or type")
            
            # Check if vehicle already parked
            for space in self.spaces.values():
                if space.is_occupied and space.vehicle_plate == vehicle_plate:
                    raise ValueError(f"Vehicle {vehicle_plate} is already parked")
            
            # Validate pass if provided
            if pass_id:
                if not self.validate_pass(pass_id):
                    raise ValueError("Invalid or expired pass")
                
                # Mark single pass as used
                if isinstance(self.passes[pass_id], SinglePass):
                    self.passes[pass_id].use_pass()
            
            # Find available space
            available_spaces = self.get_available_spaces()
            if not available_spaces:
                raise ValueError("No available parking spaces")
            
            space_id = available_spaces[0]
            space = self.spaces[space_id]
            
            if space.occupy(vehicle_plate, vehicle_type):
                return {
                    "success": True,
                    "space_id": space_id,
                    "entry_time": space.entry_time,
                    "message": f"Vehicle {vehicle_plate} parked in space {space_id}"
                }
            else:
                raise ValueError("Failed to occupy space")
                
        except Exception as e:
            return {
                "success": False,
                "message": str(e)
            }
    
    def vehicle_exit(self, vehicle_plate: str) -> Dict:
        """Process vehicle exit"""
        try:
            if not vehicle_plate:
                raise ValueError("Vehicle plate is required")
            
            # Find the vehicle
            space_id = None
            for sid, space in self.spaces.items():
                if space.is_occupied and space.vehicle_plate == vehicle_plate:
                    space_id = sid
                    break
            
            if space_id is None:
                raise ValueError(f"Vehicle {vehicle_plate} not found in parking")
            
            space = self.spaces[space_id]
            session_info = space.vacate()
            
            # Calculate fee
            fee = self._calculate_exit_fee(vehicle_plate, session_info)
            
            # Record session
            session_record = {
                **session_info,
                "space_id": space_id,
                "fee": fee
            }
            self.parking_sessions.append(session_record)
            
            return {
                "success": True,
                "space_id": space_id,
                "duration_hours": session_info["duration_hours"],
                "fee": fee,
                "message": f"Vehicle {vehicle_plate} exited. Fee: ${fee}"
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": str(e)
            }
    
    def _calculate_exit_fee(self, vehicle_plate: str, session_info: Dict) -> float:
        """Calculate exit fee based on pass type and duration"""
        try:
            # Check if vehicle has a valid pass
            for pass_obj in self.passes.values():
                if (pass_obj.vehicle_plate == vehicle_plate and 
                    pass_obj.is_valid()):
                    return pass_obj.get_fee(session_info["duration_hours"])
            
            # No valid pass, use pricing strategy
            is_peak = self._is_peak_hours(session_info["entry_time"])
            is_weekend = session_info["entry_time"].weekday() >= 5
            
            pricing = self.peak_pricing if is_peak else self.standard_pricing
            return pricing.calculate_fee(
                session_info["vehicle_type"], 
                session_info["duration_hours"], 
                is_weekend
            )
            
        except Exception as e:
            # Fallback to standard pricing
            pricing = StandardPricing()
            is_weekend = session_info["entry_time"].weekday() >= 5
            return pricing.calculate_fee(
                session_info["vehicle_type"], 
                session_info["duration_hours"], 
                is_weekend
            )
    
    def _is_peak_hours(self, entry_time: datetime) -> bool:
        """Check if entry time is during peak hours (7-9 AM, 5-7 PM)"""
        hour = entry_time.hour
        return (7 <= hour <= 9) or (17 <= hour <= 19)
    
    def get_system_status(self) -> Dict:
        """Get current system status"""
        available = len(self.get_available_spaces())
        occupied = len(self.get_occupied_spaces())
        
        return {
            "total_spaces": self.total_spaces,
            "available_spaces": available,
            "occupied_spaces": occupied,
            "occupancy_rate": round((occupied / self.total_spaces) * 100, 2),
            "active_passes": len([p for p in self.passes.values() if p.is_valid()]),
            "total_sessions": len(self.parking_sessions)
        }
    
    def get_parking_history(self, vehicle_plate: str = None) -> List[Dict]:
        """Get parking history for a specific vehicle or all vehicles"""
        if vehicle_plate:
            return [session for session in self.parking_sessions 
                   if session["vehicle_plate"] == vehicle_plate]
        return self.parking_sessions.copy()

# Example usage and testing
if __name__ == "__main__":
    # Initialize parking system
    parking = ParkingSystem()
    
    print("=== Urban City Parking Management System ===\n")
    
    # Create passes
    try:
        single_pass_id = parking.create_single_pass("ABC123", VehicleType.CAR)
        monthly_pass_id = parking.create_monthly_pass("XYZ789", VehicleType.MOTORCYCLE)
        
        print(f"Created single pass: {single_pass_id}")
        print(f"Created monthly pass: {monthly_pass_id}\n")
        
        # Vehicle entries
        entry1 = parking.vehicle_entry("ABC123", VehicleType.CAR, single_pass_id)
        entry2 = parking.vehicle_entry("XYZ789", VehicleType.MOTORCYCLE, monthly_pass_id)
        entry3 = parking.vehicle_entry("DEF456", VehicleType.TRUCK)  # No pass
        
        print("Entry Results:")
        print(f"Car with single pass: {entry1['message']}")
        print(f"Motorcycle with monthly pass: {entry2['message']}")
        print(f"Truck without pass: {entry3['message']}\n")
        
        # System status
        status = parking.get_system_status()
        print(f"System Status:")
        print(f"Available spaces: {status['available_spaces']}")
        print(f"Occupied spaces: {status['occupied_spaces']}")
        print(f"Occupancy rate: {status['occupancy_rate']}%\n")
        
        # Simulate some time passing and vehicle exits
        import time
        time.sleep(2)  # Simulate parking duration
        
        exit1 = parking.vehicle_exit("ABC123")
        exit2 = parking.vehicle_exit("DEF456")
        
        print("Exit Results:")
        print(f"Car exit: {exit1['message']}")
        print(f"Truck exit: {exit2['message']}\n")
        
        # Final status
        final_status = parking.get_system_status()
        print(f"Final Status:")
        print(f"Available spaces: {final_status['available_spaces']}")
        print(f"Total sessions completed: {final_status['total_sessions']}")
        
    except Exception as e:
        print(f"Error: {e}")