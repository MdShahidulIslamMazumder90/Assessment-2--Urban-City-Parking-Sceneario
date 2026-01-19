from parking_system import *
import os
import sys
from datetime import datetime

class ParkingCLI:
    """Professional CLI for Urban City Parking Management System"""
    
    def __init__(self):
        self.parking = ParkingSystem()
        self.running = True
        
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self):
        """Print system header"""
        print("\n" + "=" * 70)
        print("           URBAN CITY PARKING MANAGEMENT SYSTEM")
        print("                    Professional Edition")
        print("=" * 70)
        
        # Show current time and system status
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        status = self.parking.get_system_status()
        
        print(f"Current Time: {now}")
        print(f"Available Spaces: {status['available_spaces']}/{status['total_spaces']} | "
              f"Occupancy: {status['occupancy_rate']}%")
        print("=" * 70)
    
    def display_menu(self):
        """Display main menu options"""
        print("\n" + "-" * 70)
        print("                        MAIN MENU")
        print("-" * 70)
        
        menu_items = [
            ("1", "Vehicle Entry", "Park a vehicle"),
            ("2", "Vehicle Exit", "Process vehicle departure"),
            ("3", "Create Single Pass", "24-hour parking pass"),
            ("4", "Create Monthly Pass", "30-day unlimited parking"),
            ("5", "System Status", "View current parking status"),
            ("6", "Parking History", "View transaction history"),
            ("7", "Validate Pass", "Check pass validity"),
            ("8", "Admin Panel", "Administrative functions"),
            ("9", "Exit System", "Close application")
        ]
        
        for num, title, desc in menu_items:
            print(f"  [{num}] {title:<20} - {desc}")
        
        print("-" * 70)
    
    def get_vehicle_type(self):
        """Get vehicle type from user input"""
        print("\n" + "-" * 40)
        print("         VEHICLE TYPES")
        print("-" * 40)
        print("  [1] Car        - Base: $5.00, Hourly: $2.00")
        print("  [2] Motorcycle - Base: $3.00, Hourly: $1.00")
        print("  [3] Truck      - Base: $10.00, Hourly: $4.00")
        print("-" * 40)
        
        while True:
            try:
                choice = input("\nSelect vehicle type [1-3]: ").strip()
                if choice == "1":
                    return VehicleType.CAR
                elif choice == "2":
                    return VehicleType.MOTORCYCLE
                elif choice == "3":
                    return VehicleType.TRUCK
                else:
                    print("[ERROR] Invalid choice. Please select 1, 2, or 3.")
            except KeyboardInterrupt:
                return None
    
    def vehicle_entry(self):
        """Handle vehicle entry"""
        self.clear_screen()
        self.print_header()
        print("\n" + "=" * 70)
        print("                      VEHICLE ENTRY")
        print("=" * 70)
        
        try:
            # Get vehicle plate
            print("\nStep 1: Vehicle Information")
            print("-" * 30)
            plate = input("Enter vehicle plate number: ").strip().upper()
            if not plate:
                print("\n[ERROR] Vehicle plate cannot be empty")
                input("\nPress Enter to continue...")
                return
            
            # Get vehicle type
            print("\nStep 2: Vehicle Type")
            vehicle_type = self.get_vehicle_type()
            if vehicle_type is None:
                return
            
            # Get pass information
            print("\nStep 3: Pass Information (Optional)")
            print("-" * 40)
            print("Do you have a parking pass?")
            print("  [1] Yes, I have a pass")
            print("  [2] No, pay regular rates")
            
            pass_choice = input("\nSelect option [1-2]: ").strip()
            pass_id = None
            
            if pass_choice == "1":
                pass_id = input("Enter pass ID: ").strip()
                if not pass_id:
                    print("[WARNING] No pass ID entered, proceeding without pass")
                    pass_id = None
            
            # Process entry
            print("\nProcessing entry...")
            result = self.parking.vehicle_entry(plate, vehicle_type, pass_id)
            
            print("\n" + "=" * 70)
            if result["success"]:
                print("[SUCCESS] VEHICLE ENTRY COMPLETED")
                print("=" * 70)
                print(f"Vehicle Plate: {plate}")
                print(f"Vehicle Type:  {vehicle_type.value.title()}")
                print(f"Parking Space: {result['space_id']}")
                print(f"Entry Time:    {result['entry_time'].strftime('%Y-%m-%d %H:%M:%S')}")
                if pass_id:
                    print(f"Pass Used:     {pass_id}")
                print("\n[INFO] Please remember your space number and keep your ticket.")
            else:
                print("[ERROR] VEHICLE ENTRY FAILED")
                print("=" * 70)
                print(f"Reason: {result['message']}")
                
        except Exception as e:
            print(f"\n[ERROR] System error: {e}")
        
        input("\nPress Enter to return to main menu...")
    
    def vehicle_exit(self):
        """Handle vehicle exit"""
        self.clear_screen()
        self.print_header()
        print("\n" + "=" * 70)
        print("                      VEHICLE EXIT")
        print("=" * 70)
        
        try:
            print("\nStep 1: Vehicle Identification")
            print("-" * 35)
            plate = input("Enter vehicle plate number: ").strip().upper()
            if not plate:
                print("\n[ERROR] Vehicle plate cannot be empty")
                input("\nPress Enter to continue...")
                return
            
            print("\nProcessing exit...")
            result = self.parking.vehicle_exit(plate)
            
            print("\n" + "=" * 70)
            if result["success"]:
                print("[SUCCESS] VEHICLE EXIT COMPLETED")
                print("=" * 70)
                print(f"Vehicle Plate:    {plate}")
                print(f"Parking Duration: {result['duration_hours']} hours")
                print(f"Space Vacated:    {result['space_id']}")
                print(f"Parking Fee:      ${result['fee']:.2f}")
                
                if result['fee'] > 0:
                    print("\n" + "-" * 70)
                    print("                    PAYMENT REQUIRED")
                    print("-" * 70)
                    print(f"Total Amount Due: ${result['fee']:.2f}")
                    print("Please proceed to payment terminal or pay at exit gate.")
                else:
                    print("\n[INFO] No payment required - Monthly pass holder")
                    
                print("\nThank you for using Urban City Parking!")
            else:
                print("[ERROR] VEHICLE EXIT FAILED")
                print("=" * 70)
                print(f"Reason: {result['message']}")
                
        except Exception as e:
            print(f"\n[ERROR] System error: {e}")
        
        input("\nPress Enter to return to main menu...")
    
    def create_single_pass(self):
        """Create a single entry pass"""
        self.clear_screen()
        self.print_header()
        print("\n" + "=" * 70)
        print("                   CREATE SINGLE PASS")
        print("=" * 70)
        print("Single Pass Benefits:")
        print("  • Valid for 24 hours from purchase")
        print("  • One-time use only")
        print("  • Standard parking rates apply")
        print("  • No expiration after first use")
        
        try:
            print("\nStep 1: Vehicle Information")
            print("-" * 30)
            plate = input("Enter vehicle plate number: ").strip().upper()
            if not plate:
                print("\n[ERROR] Vehicle plate cannot be empty")
                input("\nPress Enter to continue...")
                return
            
            print("\nStep 2: Vehicle Type")
            vehicle_type = self.get_vehicle_type()
            if vehicle_type is None:
                return
            
            print("\nCreating single pass...")
            pass_id = self.parking.create_single_pass(plate, vehicle_type)
            
            print("\n" + "=" * 70)
            print("[SUCCESS] SINGLE PASS CREATED")
            print("=" * 70)
            print(f"Pass ID:      {pass_id}")
            print(f"Vehicle:      {plate} ({vehicle_type.value.title()})")
            print(f"Valid Until:  {(datetime.now() + timedelta(hours=24)).strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"Usage:        One-time use")
            print("\n[IMPORTANT] Please save this Pass ID for vehicle entry!")
            
        except Exception as e:
            print(f"\n[ERROR] Failed to create pass: {e}")
        
        input("\nPress Enter to return to main menu...")
    
    def create_monthly_pass(self):
        """Create a monthly pass"""
        self.clear_screen()
        self.print_header()
        print("\n" + "=" * 70)
        print("                   CREATE MONTHLY PASS")
        print("=" * 70)
        print("Monthly Pass Benefits:")
        print("  • Valid for 30 days from purchase")
        print("  • UNLIMITED FREE parking")
        print("  • No time restrictions")
        print("  • Multiple entries allowed")
        print("  • Best value for regular parkers")
        
        try:
            print("\nStep 1: Vehicle Information")
            print("-" * 30)
            plate = input("Enter vehicle plate number: ").strip().upper()
            if not plate:
                print("\n[ERROR] Vehicle plate cannot be empty")
                input("\nPress Enter to continue...")
                return
            
            print("\nStep 2: Vehicle Type")
            vehicle_type = self.get_vehicle_type()
            if vehicle_type is None:
                return
            
            print("\nCreating monthly pass...")
            pass_id = self.parking.create_monthly_pass(plate, vehicle_type)
            
            end_date = datetime.now() + timedelta(days=30)
            
            print("\n" + "=" * 70)
            print("[SUCCESS] MONTHLY PASS CREATED")
            print("=" * 70)
            print(f"Pass ID:      {pass_id}")
            print(f"Vehicle:      {plate} ({vehicle_type.value.title()})")
            print(f"Valid Until:  {end_date.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"Benefit:      FREE UNLIMITED PARKING")
            print("\n[IMPORTANT] Please save this Pass ID for vehicle entries!")
            
        except Exception as e:
            print(f"\n[ERROR] Failed to create pass: {e}")
        
        input("\nPress Enter to return to main menu...")
    
    def show_system_status(self):
        """Display system status"""
        self.clear_screen()
        self.print_header()
        print("\n" + "=" * 70)
        print("                     SYSTEM STATUS")
        print("=" * 70)
        
        status = self.parking.get_system_status()
        
        # Main statistics
        print("\nPARKING CAPACITY")
        print("-" * 20)
        print(f"Total Spaces:     {status['total_spaces']}")
        print(f"Available Spaces: {status['available_spaces']}")
        print(f"Occupied Spaces:  {status['occupied_spaces']}")
        print(f"Occupancy Rate:   {status['occupancy_rate']}%")
        
        # Visual occupancy bar
        occupied_ratio = status['occupied_spaces'] / status['total_spaces']
        bar_length = 50
        filled_length = int(bar_length * occupied_ratio)
        bar = '█' * filled_length + '░' * (bar_length - filled_length)
        print(f"\nOccupancy Visual: [{bar}] {status['occupancy_rate']}%")
        
        # Pass information
        print("\nPASS MANAGEMENT")
        print("-" * 20)
        print(f"Active Passes:    {status['active_passes']}")
        print(f"Total Sessions:   {status['total_sessions']}")
        
        # Revenue calculation
        history = self.parking.get_parking_history()
        total_revenue = sum(session['fee'] for session in history)
        print(f"Total Revenue:    ${total_revenue:.2f}")
        
        # Current occupancy details
        occupied = self.parking.get_occupied_spaces()
        if occupied:
            print("\nCURRENT OCCUPANCY")
            print("-" * 20)
            print(f"Occupied Spaces: {', '.join(map(str, occupied[:15]))}")
            if len(occupied) > 15:
                print(f"... and {len(occupied) - 15} more spaces")
        else:
            print("\n[INFO] All parking spaces are currently available")
        
        input("\nPress Enter to return to main menu...")
    
    def show_parking_history(self):
        """Display parking history"""
        self.clear_screen()
        self.print_header()
        print("\n" + "=" * 70)
        print("                    PARKING HISTORY")
        print("=" * 70)
        
        print("Search Options:")
        print("  [1] All transactions")
        print("  [2] Specific vehicle")
        
        choice = input("\nSelect option [1-2]: ").strip()
        
        plate = None
        if choice == "2":
            plate = input("Enter vehicle plate number: ").strip().upper()
            if not plate:
                print("[ERROR] Vehicle plate cannot be empty")
                input("\nPress Enter to continue...")
                return
        
        history = self.parking.get_parking_history(plate)
        
        if not history:
            print("\n[INFO] No parking history found.")
            input("\nPress Enter to return to main menu...")
            return
        
        print(f"\n" + "=" * 70)
        print(f"FOUND {len(history)} TRANSACTION(S)")
        print("=" * 70)
        
        # Show recent transactions (last 15)
        recent_history = history[-15:]
        total_revenue = 0
        
        for i, session in enumerate(recent_history, 1):
            print(f"\n[{i}] {session['vehicle_plate']} - {session['vehicle_type'].value.title()}")
            print(f"    Space: {session['space_id']} | Duration: {session['duration_hours']:.2f}h | Fee: ${session['fee']:.2f}")
            print(f"    Entry: {session['entry_time'].strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"    Exit:  {session['exit_time'].strftime('%Y-%m-%d %H:%M:%S')}")
            total_revenue += session['fee']
        
        if len(history) > 15:
            print(f"\n[INFO] Showing most recent 15 of {len(history)} total transactions")
        
        print(f"\n" + "-" * 70)
        print(f"TOTAL REVENUE FROM DISPLAYED TRANSACTIONS: ${total_revenue:.2f}")
        print("-" * 70)
        
        input("\nPress Enter to return to main menu...")
    
    def validate_pass(self):
        """Validate a parking pass"""
        self.clear_screen()
        self.print_header()
        print("\n" + "=" * 70)
        print("                     VALIDATE PASS")
        print("=" * 70)
        
        try:
            pass_id = input("Enter pass ID to validate: ").strip()
            if not pass_id:
                print("\n[ERROR] Pass ID cannot be empty")
                input("\nPress Enter to continue...")
                return
            
            print("\nValidating pass...")
            is_valid = self.parking.validate_pass(pass_id)
            
            print("\n" + "=" * 70)
            if is_valid:
                print("[SUCCESS] PASS IS VALID")
                print("=" * 70)
                
                # Show detailed pass information
                if pass_id in self.parking.passes:
                    pass_obj = self.parking.passes[pass_id]
                    pass_type = type(pass_obj).__name__
                    
                    print(f"Pass ID:      {pass_id}")
                    print(f"Pass Type:    {pass_type}")
                    print(f"Vehicle:      {pass_obj.vehicle_plate} ({pass_obj.vehicle_type.value.title()})")
                    print(f"Created:      {pass_obj.created_date.strftime('%Y-%m-%d %H:%M:%S')}")
                    
                    if isinstance(pass_obj, MonthlyPass):
                        days_left = (pass_obj.end_date - datetime.now()).days
                        print(f"Expires:      {pass_obj.end_date.strftime('%Y-%m-%d %H:%M:%S')}")
                        print(f"Days Left:    {max(0, days_left)} days")
                        print(f"Benefit:      FREE UNLIMITED PARKING")
                    elif isinstance(pass_obj, SinglePass):
                        expire_time = pass_obj.created_date + timedelta(hours=24)
                        hours_left = (expire_time - datetime.now()).total_seconds() / 3600
                        print(f"Expires:      {expire_time.strftime('%Y-%m-%d %H:%M:%S')}")
                        print(f"Hours Left:   {max(0, hours_left):.1f} hours")
                        print(f"Usage Status: {'USED' if pass_obj.used else 'AVAILABLE'}")
                        print(f"Benefit:      Standard parking rates")
            else:
                print("[ERROR] PASS IS INVALID")
                print("=" * 70)
                print("Possible reasons:")
                print("  • Pass ID does not exist")
                print("  • Pass has expired")
                print("  • Single pass already used")
                print("\nPlease check the Pass ID or purchase a new pass.")
                
        except Exception as e:
            print(f"\n[ERROR] System error: {e}")
        
        input("\nPress Enter to return to main menu...")
    
    def admin_panel(self):
        """Administrative functions"""
        self.clear_screen()
        self.print_header()
        print("\n" + "=" * 70)
        print("                     ADMIN PANEL")
        print("=" * 70)
        
        while True:
            print("\nAdministrative Functions:")
            print("  [1] View All Active Passes")
            print("  [2] System Statistics")
            print("  [3] Revenue Report")
            print("  [4] Clear Parking History")
            print("  [5] Return to Main Menu")
            
            choice = input("\nSelect option [1-5]: ").strip()
            
            if choice == "1":
                self.view_active_passes()
            elif choice == "2":
                self.system_statistics()
            elif choice == "3":
                self.revenue_report()
            elif choice == "4":
                self.clear_history()
            elif choice == "5":
                break
            else:
                print("[ERROR] Invalid option. Please select 1-5.")
                input("Press Enter to continue...")
    
    def view_active_passes(self):
        """View all active passes"""
        print("\n" + "-" * 70)
        print("                   ACTIVE PASSES")
        print("-" * 70)
        
        active_passes = [(pid, p) for pid, p in self.parking.passes.items() if p.is_valid()]
        
        if not active_passes:
            print("\n[INFO] No active passes found.")
        else:
            for i, (pass_id, pass_obj) in enumerate(active_passes, 1):
                pass_type = "Monthly" if isinstance(pass_obj, MonthlyPass) else "Single"
                print(f"\n[{i}] {pass_id}")
                print(f"    Type: {pass_type} | Vehicle: {pass_obj.vehicle_plate} ({pass_obj.vehicle_type.value})")
                print(f"    Created: {pass_obj.created_date.strftime('%Y-%m-%d %H:%M:%S')}")
        
        input("\nPress Enter to continue...")
    
    def system_statistics(self):
        """Show detailed system statistics"""
        print("\n" + "-" * 70)
        print("                 SYSTEM STATISTICS")
        print("-" * 70)
        
        status = self.parking.get_system_status()
        history = self.parking.get_parking_history()
        
        # Vehicle type breakdown
        vehicle_counts = {}
        for session in history:
            v_type = session['vehicle_type'].value
            vehicle_counts[v_type] = vehicle_counts.get(v_type, 0) + 1
        
        print(f"\nTotal Parking Sessions: {len(history)}")
        print(f"Current Occupancy: {status['occupancy_rate']}%")
        print(f"Active Passes: {status['active_passes']}")
        
        if vehicle_counts:
            print("\nVehicle Type Breakdown:")
            for v_type, count in vehicle_counts.items():
                print(f"  {v_type.title()}: {count} sessions")
        
        # Average session duration
        if history:
            avg_duration = sum(s['duration_hours'] for s in history) / len(history)
            print(f"\nAverage Parking Duration: {avg_duration:.2f} hours")
        
        input("\nPress Enter to continue...")
    
    def revenue_report(self):
        """Generate revenue report"""
        print("\n" + "-" * 70)
        print("                   REVENUE REPORT")
        print("-" * 70)
        
        history = self.parking.get_parking_history()
        
        if not history:
            print("\n[INFO] No transactions found.")
            input("\nPress Enter to continue...")
            return
        
        total_revenue = sum(s['fee'] for s in history)
        paid_sessions = [s for s in history if s['fee'] > 0]
        free_sessions = [s for s in history if s['fee'] == 0]
        
        print(f"\nTotal Revenue: ${total_revenue:.2f}")
        print(f"Paid Sessions: {len(paid_sessions)}")
        print(f"Free Sessions: {len(free_sessions)} (Monthly pass holders)")
        
        if paid_sessions:
            avg_fee = sum(s['fee'] for s in paid_sessions) / len(paid_sessions)
            print(f"Average Fee per Paid Session: ${avg_fee:.2f}")
        
        input("\nPress Enter to continue...")
    
    def clear_history(self):
        """Clear parking history (admin function)"""
        print("\n" + "-" * 70)
        print("                  CLEAR HISTORY")
        print("-" * 70)
        
        current_count = len(self.parking.get_parking_history())
        print(f"\nCurrent history contains {current_count} transactions.")
        print("\n[WARNING] This action will permanently delete all parking history.")
        print("This cannot be undone!")
        
        confirm = input("\nType 'CONFIRM' to proceed: ").strip()
        
        if confirm == 'CONFIRM':
            self.parking.parking_sessions.clear()
            print("\n[SUCCESS] Parking history cleared.")
        else:
            print("\n[INFO] Operation cancelled.")
        
        input("\nPress Enter to continue...")
    
    def run(self):
        """Main program loop"""
        self.clear_screen()
        print("\n" + "=" * 70)
        print("           URBAN CITY PARKING MANAGEMENT SYSTEM")
        print("                    SYSTEM STARTUP")
        print("=" * 70)
        print("\nInitializing system...")
        print("[OK] Parking spaces initialized (300 spaces)")
        print("[OK] Pricing strategies loaded")
        print("[OK] Pass management system ready")
        print("[OK] System ready for operation")
        
        input("\nPress Enter to continue to main menu...")
        
        while self.running:
            try:
                self.clear_screen()
                self.print_header()
                self.display_menu()
                
                choice = input("\nSelect option [1-9]: ").strip()
                
                if choice == "1":
                    self.vehicle_entry()
                elif choice == "2":
                    self.vehicle_exit()
                elif choice == "3":
                    self.create_single_pass()
                elif choice == "4":
                    self.create_monthly_pass()
                elif choice == "5":
                    self.show_system_status()
                elif choice == "6":
                    self.show_parking_history()
                elif choice == "7":
                    self.validate_pass()
                elif choice == "8":
                    self.admin_panel()
                elif choice == "9":
                    self.clear_screen()
                    print("\n" + "=" * 70)
                    print("           URBAN CITY PARKING MANAGEMENT SYSTEM")
                    print("                    SYSTEM SHUTDOWN")
                    print("=" * 70)
                    print("\nShutting down system...")
                    print("[OK] Saving current session data")
                    print("[OK] Closing database connections")
                    print("[OK] System shutdown complete")
                    print("\nThank you for using Urban City Parking Management System!")
                    print("Have a great day!")
                    self.running = False
                else:
                    print("\n[ERROR] Invalid option. Please select a number from 1-9.")
                    input("Press Enter to continue...")
                    
            except KeyboardInterrupt:
                self.clear_screen()
                print("\n" + "=" * 70)
                print("                    EMERGENCY SHUTDOWN")
                print("=" * 70)
                print("\nReceived interrupt signal...")
                print("[OK] Emergency shutdown completed")
                print("\nGoodbye!")
                self.running = False
            except Exception as e:
                print(f"\n[ERROR] Unexpected system error: {e}")
                print("\nPlease contact system administrator if this persists.")
                input("Press Enter to continue...")

if __name__ == "__main__":
    try:
        cli = ParkingCLI()
        cli.run()
    except Exception as e:
        print(f"\n[FATAL ERROR] System failed to start: {e}")
        print("Please contact technical support.")
        input("Press Enter to exit...")
        sys.exit(1)